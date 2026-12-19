"""IEEE Xplore connector, with a mocked API."""

from datetime import datetime, timezone

import httpx

from app.core.config import get_settings
from app.schemas import Discipline, Source
from app.sources import aggregate, ieee_xplore

ARTICLE = {
    "article_number": "9000001",
    "doi": "10.1109/TIM.2020.1234567",
    "title": "Fibre optic <i>strain</i> sensing for bridge health monitoring",
    "abstract": "We monitor bridge girders with fibre Bragg grating strain sensors.",
    "publication_title": "IEEE Transactions on Instrumentation and Measurement",
    "publication_year": "2020",
    "authors": {"authors": [
        {"full_name": "B. Second", "author_order": 2},
        {"full_name": "A. First", "author_order": 1, "affiliation": "Some University"},
    ]},
    "citing_paper_count": 17,
    "access_type": "OPEN_ACCESS",
    "html_url": "https://ieeexplore.ieee.org/document/9000001/",
    "index_terms": {"author_terms": {"terms": ["structural health monitoring", "bridges"]}},
}
NO_DOI = {"article_number": "9000002", "title": "A conference front matter page"}


def test_parse_article_keeps_source_metrics_and_skips_records_without_doi():
    now = datetime.now(timezone.utc)
    hit = ieee_xplore.parse_article(ARTICLE, now)
    assert hit is not None
    p = hit.paper
    assert p.id == "doi:10.1109/tim.2020.1234567" and p.title.startswith("Fibre optic strain")
    assert [a.name for a in p.authors] == ["A. First", "B. Second"]
    assert p.year == 2020 and p.open_access is True and p.sources == [Source.IEEE_XPLORE]
    assert Discipline.ELECTRICAL in p.disciplines and Discipline.CIVIL in p.disciplines
    assert hit.metrics and hit.metrics.citation_count == 17 and hit.metrics.source is Source.IEEE_XPLORE
    assert ieee_xplore.parse_article(NO_DOI, now) is None


async def test_search_sends_key_and_is_off_without_one(monkeypatch):
    assert Source.IEEE_XPLORE not in aggregate.active_sources()
    monkeypatch.setenv("IEEE_XPLORE_API_KEY", "k-123")
    get_settings.cache_clear()
    assert Source.IEEE_XPLORE in aggregate.active_sources()
    seen: list[httpx.URL] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url)
        return httpx.Response(200, json={"total_records": 2, "articles": [ARTICLE, NO_DOI]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        hits = await ieee_xplore.IeeeXploreConnector().search(client, "bridge strain sensors", 25)
    assert len(hits) == 1
    assert seen[0].params["apikey"] == "k-123" and seen[0].params["querytext"] == "bridge strain sensors"


async def test_rate_limit_error_hides_the_key(monkeypatch):
    monkeypatch.setenv("IEEE_XPLORE_API_KEY", "secret-key")
    get_settings.cache_clear()

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, request=request)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        try:
            await ieee_xplore.IeeeXploreConnector().search(client, "x y", 5)
        except Exception as exc:  # noqa: BLE001
            assert "secret-key" not in str(exc) and "IEEE Xplore is busy" in str(exc)
        else:
            raise AssertionError("expected an error")
