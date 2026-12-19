"""Shareable search links: a saved copy of a search's results (and AI answer)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.ai import Answer
from app.schemas.paper import Discipline
from app.schemas.search import SearchResponse


class ShareParams(BaseModel):
    """The search, in the same terms as `GET /search`."""

    q: str = Field(min_length=2, max_length=500)
    disciplines: list[Discipline] = Field(default_factory=list)
    sort: Literal["relevance", "citations", "year"] = "relevance"
    year_from: int | None = None
    year_to: int | None = None
    open_access: bool | None = None
    min_citations: int | None = Field(default=None, ge=0)
    limit: int = Field(default=60, ge=1, le=100)


class ShareRequest(BaseModel):
    params: ShareParams
    answer_paper_ids: list[str] = Field(
        default_factory=list, max_length=12, description="Include the AI answer over these result ids."
    )


class SharedSearch(BaseModel):
    """Built by the server from its own search, never from data the browser sent."""

    id: str
    params: ShareParams
    response: SearchResponse
    answer: Answer | None = None
    answer_paper_ids: list[str] = Field(default_factory=list)
    created_at: datetime
