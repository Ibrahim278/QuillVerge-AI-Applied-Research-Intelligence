"""IEEE Xplore Metadata API connector (https://developer.ieee.org).

Needs a free API key (IEEE_XPLORE_API_KEY). Without one the source is switched off,
not shown as failing. Records without a DOI are skipped, so every IEEE paper we show
can be cited (CLAUDE.md rule 1).
"""

from datetime import datetime, timezone
from typing import Any

import httpx

from app.core.config import get_settings
from app.schemas import Author, Paper, PaperMetrics, Source
from app.sources import disciplines
from app.sources.base import RateLimiter, SearchHit, clean_text, normalize_doi, paper_id, source_error

BASE_URL = "https://ieeexploreapi.ieee.org/api/v1/search/articles"
# Free keys allow about 10 calls a second and a daily quota; stay well under both.
_limiter = RateLimiter(0.5)


def enabled() -> bool:
    return bool(get_settings().ieee_xplore_api_key)


def _year(article: dict[str, Any]) -> int | None:
    raw = str(article.get("publication_year") or "")[:4]
    return int(raw) if raw.isdigit() else None


def _terms(article: dict[str, Any]) -> list[str]:
    index = article.get("index_terms") or {}
    out: list[str] = []
    for group in ("ieee_terms", "author_terms"):
        block = index.get(group) or article.get(group) or {}
        terms = block.get("terms") if isinstance(block, dict) else block
        out += [t for t in terms or [] if isinstance(t, str)]
    return out


def parse_article(article: dict[str, Any], fetched_at: datetime) -> SearchHit | None:
    doi = normalize_doi(article.get("doi"))
    title = clean_text(article.get("title"))
    if not doi or not title:
        return None
    abstract = clean_text(article.get("abstract"))
    authors_block = article.get("authors") or {}
    authors = authors_block.get("authors") if isinstance(authors_block, dict) else authors_block
    pid = paper_id(doi=doi, fallback=f"doi:{doi}")
    open_access = article.get("is_open_access")
    if open_access is None and article.get("access_type"):
        open_access = str(article["access_type"]).upper() == "OPEN_ACCESS"
    # IEEE publishes mostly electrical and electronic engineering; its terms help tag the rest.
    labels = ["electrical and electronic engineering"]
    tags = disciplines.tag(title, abstract, labels)
    extra = disciplines.from_text(title + " " + " ".join(_terms(article)), abstract)
    paper = Paper(
        id=pid,
        title=title,
        authors=[
            Author(name=a["full_name"].strip(), affiliation=a.get("affiliation"))
            for a in sorted(authors or [], key=lambda a: a.get("author_order") or 0)
            if isinstance(a, dict) and (a.get("full_name") or "").strip()
        ],
        year=_year(article),
        venue=clean_text(article.get("publication_title")),
        abstract=abstract,
        url=article.get("html_url") or f"https://doi.org/{doi}",
        doi=doi,
        disciplines=[d for d in disciplines.ORDER if d in set(tags) | extra] or tags,
        open_access=open_access if isinstance(open_access, bool) else None,
        sources=[Source.IEEE_XPLORE],
    )
    count = article.get("citing_paper_count")
    metrics = (
        PaperMetrics(paper_id=pid, source=Source.IEEE_XPLORE, fetched_at=fetched_at, citation_count=count)
        if isinstance(count, int)
        else None
    )
    return SearchHit(paper=paper, metrics=metrics)


class IeeeXploreConnector:
    source = Source.IEEE_XPLORE

    async def search(self, client: httpx.AsyncClient, query: str, limit: int) -> list[SearchHit]:
        params: dict[str, str | int] = {
            "querytext": query,
            "max_records": min(limit, 200),
            "format": "json",
            "apikey": get_settings().ieee_xplore_api_key or "",
        }
        await _limiter.wait()
        try:
            resp = await client.get(BASE_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise source_error("IEEE Xplore", exc) from exc
        fetched_at = datetime.now(timezone.utc)
        hits = (parse_article(a, fetched_at) for a in data.get("articles") or [] if isinstance(a, dict))
        return [h for h in hits if h is not None]
