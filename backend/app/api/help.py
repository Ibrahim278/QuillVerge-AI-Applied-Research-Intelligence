"""`POST /help`: the site-wide chatbot."""

import asyncio

from fastapi import APIRouter, HTTPException

from app.agent.helpbot import help_reply
from app.api.ai_errors import llm_http_error
from app.llm import LLMError
from app.schemas import HelpReply, HelpRequest
from app.sources.lookup import get_paper

router = APIRouter(tags=["ai"])


@router.post("/help", response_model=HelpReply)
async def help_turn(req: HelpRequest) -> HelpReply:
    """Send the conversation, the current page and, optionally, the current search's top papers."""
    if req.messages[-1].role != "user":
        raise HTTPException(status_code=422, detail="The last message must be the user's.")
    found = await asyncio.gather(*(get_paper(pid) for pid in req.paper_ids), return_exceptions=True)
    papers = [r.paper for r in found if not isinstance(r, BaseException) and r is not None]
    try:
        return await help_reply(req.messages, papers, page=req.page, search=req.search)
    except LLMError as exc:
        raise llm_http_error(exc) from exc
