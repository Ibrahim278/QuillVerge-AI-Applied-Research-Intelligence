"""Run the evaluation questions against a QuillVerge API and save every raw response.

Usage: python eval/scripts/run_eval.py [--api URL] [--out FILE]

For each question it calls GET /search (top 10), POST /answer (top 8, like the
Results page), POST /insights (top 10) and GET /papers/{id}/summary for the top 2
papers. Nothing is scored here: scoring is in score_eval.py, so the raw run can be
labelled and checked by hand.
"""

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import httpx

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_API = "https://quillverge-api.onrender.com"


def timed(fn):
    started = time.perf_counter()
    try:
        resp = fn()
        resp.raise_for_status()
        return resp.json(), round(time.perf_counter() - started, 2), None
    except httpx.HTTPError as exc:
        return None, round(time.perf_counter() - started, 2), str(exc)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default=DEFAULT_API)
    parser.add_argument("--out", default=str(ROOT / "results" / "raw-run.json"))
    args = parser.parse_args()

    questions = json.loads((ROOT / "questions" / "questions.json").read_text())
    client = httpx.Client(base_url=args.api, timeout=180)
    health = client.get("/health").json()
    run = {"api": args.api, "started_at": datetime.now(timezone.utc).isoformat(), "health": health, "questions": []}

    for item in questions:
        print(f"{item['id']}: {item['q']}", flush=True)
        search, search_s, search_err = timed(lambda: client.get("/search", params={"q": item["q"], "limit": 10}))
        entry = {**item, "search": search, "search_seconds": search_s, "search_error": search_err}
        ids = [r["paper"]["id"] for r in (search or {}).get("results", [])]
        if ids:
            entry["answer"], entry["answer_seconds"], entry["answer_error"] = timed(
                lambda: client.post("/answer", json={"q": item["q"], "paper_ids": ids[:8]})
            )
            if len(ids) >= 2:
                entry["insights"], entry["insights_seconds"], entry["insights_error"] = timed(
                    lambda: client.post("/insights", json={"q": item["q"], "paper_ids": ids[:10]})
                )
            entry["summaries"] = []
            for pid in ids[:2]:
                summary, secs, err = timed(lambda: client.get(f"/papers/{quote(pid, safe=':/')}/summary"))
                entry["summaries"].append({"paper_id": pid, "summary": summary, "seconds": secs, "error": err})
        run["questions"].append(entry)
        print(f"  search {search_s}s, {len(ids)} results, error={search_err}", flush=True)

    run["finished_at"] = datetime.now(timezone.utc).isoformat()
    Path(args.out).write_text(json.dumps(run, indent=1))
    print("saved", args.out)


if __name__ == "__main__":
    main()
