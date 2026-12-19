"""Site-wide chatbot (POST /help), with a fake LLM."""

import json

import pytest

from app.agent import helpbot as help_mod
from app.llm import LLMError
from app.schemas import ChatMessage
from tests.test_ai import FakeLLM, _mock_sources, paper


@pytest.fixture
def llm(monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    get_settings.cache_clear()

    def install(*replies: str) -> FakeLLM:
        fake = FakeLLM(*replies)
        monkeypatch.setattr(help_mod, "get_llm", lambda: fake)
        return fake

    return install


def ask(text: str) -> list[ChatMessage]:
    return [ChatMessage(role="user", content=text)]


async def test_help_links_only_known_pages(llm):
    fake = llm(json.dumps({"text": "Open the Library to save papers.", "links": ["/library", "/admin", "/library"], "search": None}))
    reply = await help_mod.help_reply(ask("How do I save a paper?"), [], page="/results")
    assert reply.text == "Open the Library to save papers."
    assert [(l.path, l.label) for l in reply.links] == [("/library", "Library")]
    assert reply.citations == [] and reply.search is None and reply.ai_generated
    assert "/network (Network)" in fake.calls[0]["system"]
    assert "The user is on page: /results" in fake.calls[0]["prompt"]


async def test_help_answers_from_current_papers_with_real_citations(llm):
    llm('```json\n{"text": "Paper 2 uses accelerometers [2][7].", "links": [], "search": ""}\n```')
    reply = await help_mod.help_reply(ask("Which sensors?"), [paper(1), paper(2)], search="bridge sensors")
    assert reply.text == "Paper 2 uses accelerometers [2]."
    assert [c.paper_id for c in reply.citations] == ["doi:10.1/2"]
    assert reply.search is None


async def test_help_suggests_a_search_instead_of_answering_from_memory(llm):
    fake = llm(json.dumps({"text": "Search for it to see real papers.", "links": ["/search"], "search": "bridge corrosion sensors"}))
    reply = await help_mod.help_reply(ask("What causes bridge corrosion?"), [])
    assert reply.search == "bridge corrosion sensors"
    assert "Never answer research questions from your own knowledge" in fake.calls[0]["system"]
    assert "You are QuillVerge AI" in fake.calls[0]["system"]
    assert "Speak as the software itself" in fake.calls[0]["system"]


async def test_help_rejects_replies_without_text(llm):
    llm(json.dumps({"links": ["/search"]}))
    with pytest.raises(LLMError):
        await help_mod.help_reply(ask("Hi"), [])


def test_help_endpoint(client, monkeypatch, llm):
    _mock_sources(monkeypatch)
    results = client.get("/search", params={"q": "bridge", "expand": "false"}).json()["results"]
    ids = [r["paper"]["id"] for r in results][:2]
    llm(json.dumps({"text": "Fibre optics [1].", "links": ["/insights"], "search": None}))
    body = {"messages": [{"role": "user", "content": "How?"}], "page": "/results", "search": "bridge", "paper_ids": ids}
    resp = client.post("/help", json=body)
    assert resp.status_code == 200, resp.text
    assert resp.json()["citations"][0]["paper_id"] == ids[0]
    assert resp.json()["links"] == [{"path": "/insights", "label": "Insights"}]
    # No papers is fine: the bot can still help with the site.
    llm(json.dumps({"text": "Use the Search page.", "links": ["/search"], "search": None}))
    resp = client.post("/help", json={"messages": [{"role": "user", "content": "Where do I start?"}]})
    assert resp.status_code == 200, resp.text
    bad = client.post("/help", json={"messages": [{"role": "assistant", "content": "Hi"}]})
    assert bad.status_code == 422
