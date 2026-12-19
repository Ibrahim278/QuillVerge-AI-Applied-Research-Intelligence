"""`POST /shares` and `GET /shares/{id}`: links that open a search exactly as it was shared."""

import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.agent.answer import answer
from app.api.search import search
from app.db.store import get_store
from app.llm import LLMError
from app.schemas.share import SharedSearch, ShareRequest
from app.sources.aggregate import SortBy

router = APIRouter(tags=["search"])
NAMESPACE = "shares"
MAX_AGE = 30 * 24 * 60 * 60  # 30 days (the free host's disk is wiped on redeploy, so often less)


@router.post("/shares", response_model=SharedSearch)
async def create_share(req: ShareRequest) -> SharedSearch:
    """Run (or reuse the cached) search on the server and keep a copy under a short id."""
    p = req.params
    response = await search(
        q=p.q,
        disciplines=p.disciplines or None,
        sources=None,
        sort=SortBy(p.sort),
        year_from=p.year_from,
        year_to=p.year_to,
        open_access=p.open_access,
        min_citations=p.min_citations,
        expand=True,
        semantic=True,
        limit=p.limit,
    )
    by_id = {r.paper.id: r.paper for r in response.results}
    ids = [pid for pid in req.answer_paper_ids if pid in by_id]
    shared_answer = None
    if ids:
        try:
            shared_answer = await answer(p.q, [by_id[pid] for pid in ids])
        except LLMError:
            ids = []  # share the results without the answer
    shared = SharedSearch(
        id=secrets.token_urlsafe(6),
        params=p,
        response=response,
        answer=shared_answer,
        answer_paper_ids=ids if shared_answer else [],
        created_at=datetime.now(timezone.utc),
    )
    get_store().cache_set(NAMESPACE, shared.id, shared.model_dump_json())
    return shared


@router.get("/shares/{share_id}", response_model=SharedSearch)
async def get_share(share_id: str) -> SharedSearch:
    raw = get_store().cache_get(NAMESPACE, share_id, MAX_AGE)
    if raw is None:
        raise HTTPException(status_code=404, detail="This shared link has expired. The search will run again.")
    return SharedSearch.model_validate_json(raw)
