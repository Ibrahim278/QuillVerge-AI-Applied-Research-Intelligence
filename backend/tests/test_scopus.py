"""Scopus connector, with a mocked API."""

from datetime import datetime, timezone

import httpx

from app.core.config import get_settings
from app.schemas import Discipline, Source
from app.sources import aggregate, scopus

ENTRY = {
    "dc:identifier": "SCOPUS_ID:85000000001",
    "eid": "2-s2.0-85000000001",
    "dc:title": "Vibration-based damage detection in concrete bridges",
    "dc:creator": "Smith J.",
    "prism:publicationName": "Engineering Structures",
    "prism:coverDate": "2021-05-01",
    "prism:doi": "10.1016/J.ENGSTRUCT.2021.111111",
    "pubmed-id": "34000001",
    "citedby-count": "42",
    "openaccessFlag": True,
    "link": [
        {"@ref": "self", "@href": "https://api.elsevier.com/content/abstract/scopus_id/85000000001"},
        {"@ref": "scopus", "@href": "https://www.scopus.com/inward/record.uri?eid=2-s2.0-85000000001"},
    ],
}
NO_DOI = {"dc:title": "An erratum", "citedby-count": "0"}


def test_query_matches_every_word():
    assert scopus.scopus_query("bridge (vibration) sensors!") == "TITLE-ABS-KEY(bridge AND vibration AND sensors)"
    assert scopus.scopus_query("  ?? ") == ""


def test_parse_entry_keeps_scopus_counts_and_skips_records_without_doi():
    now = datetime.now(timezone.utc)
    hit = scopus.parse_entry(ENTRY, now)
    assert hit is not None
    p = hit.paper
    assert p.id == "doi:10.1016/j.engstruct.2021.111111" and p.pubmed_id == "34000001"
    assert [a.name for a in p.authors] == ["Smith J."] and p.year == 2021 and p.open_access is True
    assert p.url.startswith("https://www.scopus.com/") and p.sources == [Source.SCOPUS]
    assert Discipline.CIVIL in p.disciplines
    assert hit.metrics and hit.metrics.citation_count == 42 and hit.metrics.source is Source.SCOPUS
    assert scopus.parse_entry(NO_DOI, now) is None
    assert scopus.parse_entry({"error": "Result set was empty"}, now) is None


async def test_search_sends_key_in_header_and_is_off_without_one(monkeypatch):
    assert Source.SCOPUS not in aggregate.active_sources()
    monkeypatch.setenv("SCOPUS_API_KEY", "k-456")
    get_settings.cache_clear()
    assert Source.SCOPUS in aggregate.active_sources()
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"search-results": {"entry": [ENTRY, NO_DOI]}})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        hits = await scopus.ScopusConnector().search(client, "bridge damage", 60)
    assert len(hits) == 1
    req = seen[0]
    assert req.headers["X-ELS-APIKey"] == "k-456" and "k-456" not in str(req.url)
    assert req.url.params["query"] == "TITLE-ABS-KEY(bridge AND damage)" and req.url.params["count"] == "25"


async def test_errors_hide_the_key(monkeypatch):
    monkeypatch.setenv("SCOPUS_API_KEY", "secret-key")
    get_settings.cache_clear()

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, request=request)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        try:
            await scopus.ScopusConnector().search(client, "x y", 5)
        except Exception as exc:  # noqa: BLE001
            assert "secret-key" not in str(exc) and "Scopus refused the request" in str(exc)
        else:
            raise AssertionError("expected an error")
