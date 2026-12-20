"""The site-wide chatbot: helps people use QuillVerge and answers from the current search."""

from datetime import datetime, timezone

from app.agent.answer import clean_citations, format_papers
from app.agent.chat import format_history
from app.agent.json_reply import parse_json_object
from app.core.config import get_settings
from app.llm import LLMError, get_llm, prompts
from app.schemas import ChatMessage, Citation, HelpLink, HelpReply, Paper

# Every page the bot may link to, with what it is for. This is the bot's whole site guide.
PAGES: dict[str, tuple[str, str]] = {
    "/search": ("Search", "Ask a research question in plain words; filter by field, year, open access, citations."),
    "/results": ("Results", "Papers from all four fields with an AI answer, source badges, metrics and time saved."),
    "/assistant": ("Assistant", "Full-page chat with up to 12 papers from a search or a Library collection."),
    "/history": ("History", "Reopen past searches and AI answers, stored in this browser."),
    "/library": ("Library", "Save papers into collections with notes; export citations; pick papers to compare."),
    "/compare": ("Compare", "Compare 2 to 4 saved papers: metrics table, citation trends, AI comparison."),
    "/insights": ("Insights", "Cross-field connections, transferable methods and research gaps for a search."),
    "/analytics": ("Analytics", "Charts for a search: papers per year, per field, citations, open access."),
    "/network": ("Network", "Citation map: which papers of a search cite each other or share references."),
    "/report": ("Report", "A printable report of a search (answer, insights, top papers, references); Save as PDF."),
    "/about": ("About", "How QuillVerge works, its data sources and how each metric is calculated."),
}
EXTRA_GUIDE = """- A paper's page (open any result) has: an AI summary, metrics with their source and fetch time,
  citations per year, human and AI reviews, "Explain terms" for readers from another field,
  "Cite" (APA, IEEE, Vancouver, BibTeX) and "Save" to the Library.
- Data comes from OpenAlex, Semantic Scholar, arXiv, PubMed, and IEEE Xplore and Scopus (each when its key is set).
  Google Scholar and ResearchGate have no public API, so Results and paper pages link out to them
  instead. AI content is always labelled.
- Results has "Share" (a link that opens the same results and answer for anyone) and "PDF report".
- The sun/moon button in the header switches dark mode.
- Searches, history and the Library stay in this browser; there are no accounts."""
MAX_LINKS = 3


def site_guide() -> str:
    pages = "\n".join(f"- {path} ({label}): {what}" for path, (label, what) in PAGES.items())
    return f"{pages}\n{EXTRA_GUIDE}"


async def help_reply(
    messages: list[ChatMessage], papers: list[Paper], page: str | None = None, search: str | None = None
) -> HelpReply:
    if messages[-1].role != "user":
        raise ValueError("The last message must be the user's.")
    raw = await get_llm().complete(
        prompts.HELP_PROMPT.format(
            page=page or "unknown",
            search=search or "none yet",
            papers=format_papers(papers, max_chars=1200) if papers else "none",
            history=format_history(messages),
        ),
        system=prompts.HELP_SYSTEM.format(guide=site_guide()),
        effort="low",
    )
    data = parse_json_object(raw)
    text = data.get("text")
    if not isinstance(text, str) or not text.strip():
        raise LLMError("The chatbot reply had no text.")
    text, cited = clean_citations(text, len(papers))
    paths = data.get("links") if isinstance(data.get("links"), list) else []
    links = [
        HelpLink(path=p, label=PAGES[p][0]) for p in dict.fromkeys(x for x in paths if isinstance(x, str)) if p in PAGES
    ][:MAX_LINKS]
    suggested = data.get("search")
    return HelpReply(
        text=text,
        citations=[
            Citation(number=n, paper_id=papers[n - 1].id, title=papers[n - 1].title, year=papers[n - 1].year)
            for n in cited
        ],
        links=links,
        search=suggested.strip()[:200] if isinstance(suggested, str) and suggested.strip() else None,
        model=get_settings().llm_model,
        generated_at=datetime.now(timezone.utc),
    )
