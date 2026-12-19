"""OpenAlex connector (https://docs.openalex.org).

Works without a key, but keyless calls share a small daily budget per IP address,
which is easy to use up on a shared host such as Render. Set OPENALEX_API_KEY (free)
for a 10x larger budget.
"""

import asyncio
from datetime import datetime, timezone
from typing import Any

import httpx

from app.core.config import get_settings
from app.schemas import Author, Paper, PaperMetrics, Source, YearCount
from app.sources import disciplines
from app.sources.base import RateLimiter, SearchHit, clean_text, log, normalize_doi, paper_id, source_error

BASE_URL = "https://api.openalex.org"
# OpenAlex allows 10 requests/s without a key. Space our calls so parallel searches,
# lookups and the citation network never burst past it.
_limiter = RateLimiter(0.15)
MAX_RETRIES = 3
MAX_RETRY_WAIT = 5.0  # seconds; longer Retry-After values are not worth the user's wait


def auth_params() -> dict[str, str]:
    """`api_key` and `mailto` from settings. Never put these in user-facing text."""
    settings = get_settings()
    params: dict[str, str] = {}
    if settings.openalex_api_key:
        params["api_key"] = settings.openalex_api_key
    if settings.openalex_email:
        params["mailto"] = settings.openalex_email
    return params


def _retry_wait(resp: httpx.Response, attempt: int) -> float | None:
    """Seconds to wait before retrying a 429/5xx, or None if a retry cannot help."""
    if resp.status_code == 429:
        try:
            reason = resp.json().get("reason")
        except ValueError:
            reason = None
        if reason == "daily_budget":  # resets at midnight UTC
            return None
        try:
            wait = float(resp.headers.get("Retry-After", ""))
        except ValueError:
            wait = 1.0 * 2**attempt
        return min(max(wait, 0.0), MAX_RETRY_WAIT)
    if resp.status_code >= 500:
        return min(1.0 * 2**attempt, MAX_RETRY_WAIT)
    return None


async def request(client: httpx.AsyncClient, path: str, params: dict[str, Any]) -> httpx.Response:
    """GET an OpenAlex path, rate limited, retrying 429 and 5xx answers with backoff.

    Returns the last response; the caller decides what a 404 or error status means.
    """
    params = {**params, **auth_params()}
    for attempt in range(MAX_RETRIES + 1):
        await _limiter.wait()
        resp = await client.get(f"{BASE_URL}{path}", params=params)
        if resp.status_code < 429 or attempt == MAX_RETRIES:
            return resp
        wait = _retry_wait(resp, attempt)
        if wait is None:
            return resp
        log.info("OpenAlex answered HTTP %s; retrying in %.1f s", resp.status_code, wait)
        await asyncio.sleep(wait)
    return resp
SELECT = ",".join(
    [
        "id", "doi", "display_name", "publication_year", "authorships", "primary_location",
        "abstract_inverted_index", "open_access", "ids", "topics", "cited_by_count",
        "counts_by_year", "referenced_works_count",
    ]
)


def rebuild_abstract(index: dict[str, list[int]] | None) -> str | None:
    """OpenAlex stores abstracts as {word: [positions]}; put the words back in order."""
    if not index:
        return None
    positions = [(pos, word) for word, poss in index.items() for pos in poss]
    return " ".join(word for _, word in sorted(positions)) or None


def _pmid(ids: dict[str, Any]) -> str | None:
    raw = ids.get("pmid")
    return raw.rstrip("/").rsplit("/", 1)[-1] if raw else None


def _field_labels(work: dict[str, Any]) -> list[str]:
    labels: list[str] = []
    for topic in work.get("topics") or []:
        for key in ("subfield", "field", "domain"):
            name = (topic.get(key) or {}).get("display_name")
            if name:
                labels.append(name)
    return labels


def parse_work(work: dict[str, Any], fetched_at: datetime) -> SearchHit:
    openalex_id = (work.get("id") or "").rsplit("/", 1)[-1]
    doi = normalize_doi(work.get("doi"))
    pmid = _pmid(work.get("ids") or {})
    title = clean_text(work.get("display_name")) or "(untitled)"
    abstract = clean_text(rebuild_abstract(work.get("abstract_inverted_index")))
    location = work.get("primary_location") or {}
    venue = (location.get("source") or {}).get("display_name")
    authors = [
        Author(
            name=a["author"]["display_name"],
            affiliation=(a.get("institutions") or [{}])[0].get("display_name")
            if a.get("institutions")
            else None,
        )
        for a in work.get("authorships") or []
        if (a.get("author") or {}).get("display_name")
    ]
    pid = paper_id(doi=doi, pubmed_id=pmid, fallback=f"openalex:{openalex_id}")
    paper = Paper(
        id=pid,
        title=title,
        authors=authors,
        year=work.get("publication_year"),
        venue=venue,
        abstract=abstract,
        url=location.get("landing_page_url") or (f"https://doi.org/{doi}" if doi else work.get("id")),
        doi=doi,
        pubmed_id=pmid,
        disciplines=disciplines.tag(title, abstract, _field_labels(work)),
        open_access=(work.get("open_access") or {}).get("is_oa"),
        sources=[Source.OPENALEX],
    )
    metrics = PaperMetrics(
        paper_id=pid,
        source=Source.OPENALEX,
        fetched_at=fetched_at,
        citation_count=work.get("cited_by_count"),
        reference_count=work.get("referenced_works_count"),
        citations_by_year=sorted(
            (YearCount(year=c["year"], count=c["cited_by_count"]) for c in work.get("counts_by_year") or []),
            key=lambda yc: yc.year,
        ),
    )
    return SearchHit(paper=paper, metrics=metrics)


class OpenAlexConnector:
    source = Source.OPENALEX

    async def search(self, client: httpx.AsyncClient, query: str, limit: int) -> list[SearchHit]:
        params: dict[str, str | int] = {"search": query, "per_page": min(limit, 200), "select": SELECT}
        try:
            resp = await request(client, "/works", params)
            resp.raise_for_status()
            data = resp.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise source_error("OpenAlex", exc) from exc
        fetched_at = datetime.now(timezone.utc)
        return [parse_work(w, fetched_at) for w in data.get("results") or [] if w.get("display_name")]

    async def get(self, client: httpx.AsyncClient, key: str) -> SearchHit | None:
        """One work by OpenAlex id ('W123'), 'doi:10.x/y' or 'pmid:123'. None if not found."""
        try:
            resp = await request(client, f"/works/{key}", {"select": SELECT})
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            work = resp.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise source_error("OpenAlex", exc) from exc
        return parse_work(work, datetime.now(timezone.utc))
