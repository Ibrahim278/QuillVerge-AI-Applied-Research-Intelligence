"""Shareable search links (POST /shares, GET /shares/{id})."""

import json

from tests.test_ai import _mock_sources, llm_on  # noqa: F401  (fixture)


def test_share_saves_server_side_search_and_answer(client, monkeypatch, llm_on):  # noqa: F811
    _mock_sources(monkeypatch)
    fake = llm_on(json.dumps({"terms": {}, "queries": []}))
    ids = [r["paper"]["id"] for r in client.get("/search", params={"q": "bridge", "limit": 60}).json()["results"]]
    fake.replies = ["Fibre optics track strain [1]."]  # the expansion is cached by now
    body = {"params": {"q": "bridge"}, "answer_paper_ids": [ids[0], "doi:10.9/not-in-results"]}
    resp = client.post("/shares", json=body)
    assert resp.status_code == 200, resp.text
    shared = resp.json()
    assert shared["answer_paper_ids"] == [ids[0]]  # ids outside the results are ignored
    assert shared["answer"]["citations"][0]["paper_id"] == ids[0]
    assert [r["paper"]["id"] for r in shared["response"]["results"]] == ids

    again = client.get(f"/shares/{shared['id']}")
    assert again.status_code == 200
    assert again.json() == shared


def test_share_without_answer_and_missing_share(client, monkeypatch):
    _mock_sources(monkeypatch)
    resp = client.post("/shares", json={"params": {"q": "bridge", "sort": "citations"}})
    assert resp.status_code == 200, resp.text
    assert resp.json()["answer"] is None and resp.json()["response"]["results"]
    missing = client.get("/shares/nope")
    assert missing.status_code == 404
    assert "expired" in missing.json()["detail"]
    assert client.post("/shares", json={"params": {"q": "x"}}).status_code == 422
