"""Scopus Search API connector (https://dev.elsevier.com).

Needs an Elsevier API key (SCOPUS_API_KEY). Without one the source is switched off,
not shown as failing. The key's default (STANDARD) view has no abstract and only the
first author, so Scopus mainly adds papers by DOI and its own citation counts, which
are always shown as Scopus counts (CLAUDE.md rule 2). Records without a DOI are
skipped, so every Scopus paper we show can be cited (rule 1).
"""

import re
from datetime import datetime, timezone
from typing import Any

import httpx

from app.core.config import get_settings
from app.schemas import Author, Paper, PaperMetrics, Source
from app.sources import disciplines
from app.sources.base import RateLimiter, SearchHit, clean_text, normalize_doi, paper_id, source_error

BASE_URL = "https://api.elsevier.com/content/search/scopus"
MAX_COUNT = 25  # most results the STANDARD view returns per request
# Elsevier allows a few search calls a second and a weekly quota; stay well under both.
_limiter = RateLimiter(0.3)


def enabled() -> bool:
    return bool(get_settings().scopus_api_key)


def scopus_query(text: str) -> str:
    """A Scopus boolean query that matches every word in the title, abstract or keywords."""
    words = re.findall(r"[\w-]+", text)
    return f"TITLE-ABS-KEY({' AND '.join(words)})" if words else ""


def _year(entry: dict[str, Any]) -> int | None:
    raw = str(entry.get("prism:coverDate") or "")[:4]
    return int(raw) if raw.isdigit() else None


def _scopus_link(entry: dict[str, Any]) -> str | None:
    for link in entry.get("link") or []:
        if isinstance(link, dict) and link.get("@ref") == "scopus":
            return link.get("@href")
    return None


def parse_entry(entry: dict[str, Any], fetched_at: datetime) -> SearchHit | None:
    doi = normalize_doi(entry.get("prism:doi"))
    title = clean_text(entry.get("dc:title"))
    if not doi or not title or "error" in entry:
        return None
    pmid = str(entry.get("pubmed-id") or "").strip() or None
    pid = paper_id(doi=doi, fallback=f"doi:{doi}")
    creator = clean_text(entry.get("dc:creator"))
    abstract = clean_text(entry.get("dc:description"))  # only in the COMPLETE view
    flag = entry.get("openaccessFlag")
    open_access = flag if isinstance(flag, bool) else {"true": True, "false": False}.get(str(flag).lower())
    paper = Paper(
        id=pid,
        title=title,
        authors=[Author(name=creator)] if creator else [],
        year=_year(entry),
        venue=clean_text(entry.get("prism:publicationName")),
        abstract=abstract,
        url=_scopus_link(entry) or f"https://doi.org/{doi}",
        doi=doi,
        pubmed_id=pmid,
        disciplines=disciplines.tag(title, abstract),
        open_access=open_access,
        sources=[Source.SCOPUS],
    )
    raw = str(entry.get("citedby-count") or "")
    metrics = (
        PaperMetrics(paper_id=pid, source=Source.SCOPUS, fetched_at=fetched_at, citation_count=int(raw))
        if raw.isdigit()
        else None
    )
    return SearchHit(paper=paper, metrics=metrics)


class ScopusConnector:
    source = Source.SCOPUS

    async def search(self, client: httpx.AsyncClient, query: str, limit: int) -> list[SearchHit]:
        q = scopus_query(query)
        if not q:
            return []
        params: dict[str, str | int] = {"query": q, "count": min(limit, MAX_COUNT), "view": "STANDARD"}
        # The key goes in a header, so it never appears in a URL or a log line.
        headers = {"X-ELS-APIKey": get_settings().scopus_api_key or "", "Accept": "application/json"}
        await _limiter.wait()
        try:
            resp = await client.get(BASE_URL, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise source_error("Scopus", exc) from exc
        fetched_at = datetime.now(timezone.utc)
        entries = (data.get("search-results") or {}).get("entry") or []
        hits = (parse_entry(e, fetched_at) for e in entries if isinstance(e, dict))
        return [h for h in hits if h is not None]
