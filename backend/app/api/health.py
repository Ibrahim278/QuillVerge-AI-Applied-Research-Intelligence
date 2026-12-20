from fastapi import APIRouter
from pydantic import BaseModel

from app import __version__
from app.core.config import get_settings
from app.schemas import Source
from app.sources.aggregate import active_sources

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: str
    version: str
    llm_model: str
    llm_configured: bool
    sources: list[Source] = []
    # Which optional API keys the server has (true/false only; values are never shown).
    keys: dict[str, bool] = {}


@router.get("/health", response_model=Health)
async def health() -> Health:
    settings = get_settings()
    return Health(
        status="ok",
        version=__version__,
        llm_model=settings.llm_model,
        llm_configured=settings.llm_configured,
        sources=active_sources(),
        keys={
            "semantic_scholar": bool((settings.semantic_scholar_api_key or "").strip()),
            "openalex": bool((settings.openalex_api_key or "").strip()),
            "ncbi": bool((settings.ncbi_api_key or "").strip()),
            "ieee_xplore": bool((settings.ieee_xplore_api_key or "").strip()),
        },
    )
