"""Citation network (F20) from mocked OpenAlex reference lists."""

import httpx

from app.citations import network as network_mod

WORKS = [
    {"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1/A", "ids": {},
     "referenced_works": ["https://openalex.org/W2", "https://openalex.org/W8", "https://openalex.org/W9"]},
    {"id": "https://openalex.org/W2", "doi": None, "ids": {"pmid": "https://pubmed.ncbi.nlm.nih.gov/55"},
     "referenced_works": ["https://openalex.org/W8", "https://openalex.org/W9"]},
    {"id": "https://openalex.org/W3", "doi": "https://doi.org/10.48550/arxiv.2101.00001", "ids": {},
     "referenced_works": ["https://openalex.org/W8", "https://openalex.org/W9", "https://openalex.org/W7"]},
]


def _install(monkeypatch, seen: list[str]):
    def handler(request: httpx.Request) -> httpx.Response:
        flt = request.url.params["filter"]
        seen.append(flt)
        field, values = flt.split(":", 1)
        wanted = set(values.split("|"))
        hits = []
        for w in WORKS:
            doi = (w["doi"] or "").removeprefix("https://doi.org/").lower()
            pmid = (w["ids"].get("pmid") or "").rsplit("/", 1)[-1]
            if (field == "doi" and doi in wanted) or (field == "pmid" and pmid in wanted):
                hits.append(w)
        return httpx.Response(200, json={"results": hits})

    monkeypatch.setattr(network_mod, "make_client", lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)))


async def test_network_links_citations_and_shared_references(monkeypatch):
    seen: list[str] = []
    _install(monkeypatch, seen)
    result = await network_mod.build_network(["doi:10.1/a", "pmid:55", "arxiv:2101.00001v2", "doi:10.9/unknown"])
    assert sorted(seen) == ["doi:10.48550/arxiv.2101.00001|10.1/a|10.9/unknown", "pmid:55"]
    links = {(l.source, l.target, l.kind, l.weight) for l in result.links}
    assert ("doi:10.1/a", "pmid:55", "cites", 1) in links
    # W1 and W2 share refs but already have a citation link, so no extra shared link.
    assert ("doi:10.1/a", "pmid:55", "shared_refs", 2) not in links
    assert ("arxiv:2101.00001v2", "doi:10.1/a", "shared_refs", 2) in links
    assert ("arxiv:2101.00001v2", "pmid:55", "shared_refs", 2) in links
    assert result.resolved == ["arxiv:2101.00001v2", "doi:10.1/a", "pmid:55"]
    assert result.source == "openalex"


def test_network_endpoint(client, monkeypatch):
    _install(monkeypatch, [])
    resp = client.post("/network", json={"paper_ids": ["doi:10.1/a", "pmid:55"]})
    assert resp.status_code == 200, resp.text
    assert resp.json()["links"][0]["kind"] == "cites"
    assert client.post("/network", json={"paper_ids": ["doi:10.1/a"]}).status_code == 422


def _install_handler(monkeypatch, handler):
    monkeypatch.setattr(network_mod, "make_client", lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)))


async def test_network_retries_after_rate_limit(monkeypatch):
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        if len(calls) == 1:
            return httpx.Response(429, headers={"Retry-After": "1"}, json={"reason": "requests_per_second"})
        return httpx.Response(200, json={"results": WORKS[:2]})

    _install_handler(monkeypatch, handler)
    result = await network_mod.build_network(["doi:10.1/a", "doi:10.9/b"])
    assert len(calls) == 2
    assert not result.incomplete
    assert result.resolved == ["doi:10.1/a"]


async def test_network_keeps_partial_results_when_one_batch_fails(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.params["filter"].startswith("pmid:"):
            return httpx.Response(429, json={"reason": "daily_budget"})
        return httpx.Response(200, json={"results": [WORKS[0], WORKS[2]]})

    _install_handler(monkeypatch, handler)
    ids = ["doi:10.1/a", "pmid:55", "arxiv:2101.00001v2"]
    result = await network_mod.build_network(ids)
    assert result.incomplete
    assert "daily request limit" in (result.note or "")
    assert result.resolved == ["arxiv:2101.00001v2", "doi:10.1/a"]
    # A partial map is not cached, so the next try asks OpenAlex again.
    assert network_mod._cache.get("|".join(sorted(ids))) is None


def test_network_error_hides_url_and_email(client, monkeypatch):
    monkeypatch.setenv("OPENALEX_EMAIL", "someone@example.org")
    monkeypatch.setenv("OPENALEX_API_KEY", "secret-key")
    from app.core.config import get_settings

    get_settings.cache_clear()
    sent: list[httpx.URL] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request.url)
        return httpx.Response(429, json={"reason": "requests_per_second"}, request=request)

    _install_handler(monkeypatch, handler)
    resp = client.post("/network", json={"paper_ids": ["doi:10.1/a", "pmid:55"]})
    assert resp.status_code == 503
    detail = resp.json()["detail"]
    assert "busy right now" in detail
    for leak in ("someone", "example.org", "secret-key", "http", "api.openalex.org"):
        assert leak not in detail
    # The key and contact address do go to OpenAlex itself, with retries.
    assert sent[0].params["api_key"] == "secret-key"
    assert sent[0].params["mailto"] == "someone@example.org"
    assert len(sent) == 2 * (network_mod.openalex.MAX_RETRIES + 1)
