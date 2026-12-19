"""Shared pieces for source connectors."""

import asyncio
import logging
import re
import time
from dataclasses import dataclass
from typing import Protocol

import httpx

from app import __version__
from app.schemas import Paper, PaperMetrics, Source

USER_AGENT = f"QuillVerge/{__version__} (research assistant; official APIs only)"
DEFAULT_TIMEOUT = httpx.Timeout(20.0, connect=10.0)


@dataclass
class SearchHit:
    """A paper from one source, plus that source's metrics if it has any."""

    paper: Paper
    metrics: PaperMetrics | None = None


class SourceConnector(Protocol):
    source: Source

    async def search(self, client: httpx.AsyncClient, query: str, limit: int) -> list[SearchHit]: ...


class SourceError(Exception):
    """A source failed or returned something we could not read.

    The message is shown to users, so it never carries a URL (URLs can hold our
    contact e-mail or API keys). The full error goes to the server log instead.
    """


log = logging.getLogger(__name__)


def _limit_reason(resp: httpx.Response) -> str | None:
    try:
        body = resp.json()
    except ValueError:
        return None
    return body.get("reason") if isinstance(body, dict) else None


def source_error(source: str, exc: Exception) -> SourceError:
    """A user-safe SourceError for `exc`. Logs the full details server-side."""
    log.warning("%s request failed: %s", source, exc)
    if isinstance(exc, httpx.HTTPStatusError):
        code = exc.response.status_code
        if code == 429:
            if _limit_reason(exc.response) == "daily_budget":
                return SourceError(f"{source} has hit its daily request limit. It resets at midnight UTC.")
            return SourceError(f"{source} is busy right now (too many requests). Try again in a minute.")
        if code >= 500:
            return SourceError(f"{source} is having problems right now (HTTP {code}).")
        return SourceError(f"{source} refused the request (HTTP {code}).")
    if isinstance(exc, httpx.TimeoutException):
        return SourceError(f"{source} took too long to answer.")
    if isinstance(exc, httpx.HTTPError):
        return SourceError(f"Could not reach {source}.")
    return SourceError(f"{source} sent a reply we could not read.")


def make_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        timeout=DEFAULT_TIMEOUT,
        headers={"User-Agent": USER_AGENT},
        follow_redirects=True,
    )


class RateLimiter:
    """Allow at most one call per `interval` seconds (per process)."""

    def __init__(self, interval: float) -> None:
        self.interval = interval
        self._lock = asyncio.Lock()
        self._last = 0.0

    async def wait(self) -> None:
        async with self._lock:
            delay = self._last + self.interval - time.monotonic()
            if delay > 0:
                await asyncio.sleep(delay)
            self._last = time.monotonic()


_DOI_PREFIX = re.compile(r"^(https?://(dx\.)?doi\.org/|doi:)", re.IGNORECASE)


def normalize_doi(doi: str | None) -> str | None:
    if not doi:
        return None
    doi = _DOI_PREFIX.sub("", doi.strip()).strip()
    return doi.lower() or None


def normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def clean_text(text: str | None) -> str | None:
    if not text:
        return None
    text = re.sub(r"<[^>]+>", "", text)  # strip JATS/HTML tags in abstracts
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def paper_id(
    *,
    doi: str | None = None,
    arxiv_id: str | None = None,
    pubmed_id: str | None = None,
    fallback: str,
) -> str:
    """Stable QuillVerge id: prefer DOI, then arXiv, then PubMed, then the source id."""
    if doi:
        return f"doi:{doi}"
    if arxiv_id:
        return f"arxiv:{arxiv_id}"
    if pubmed_id:
        return f"pmid:{pubmed_id}"
    return fallback
