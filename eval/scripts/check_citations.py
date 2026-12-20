"""Check citations and metrics in a raw run against the sources' own APIs.

Usage: python eval/scripts/check_citations.py RAW_RUN.json OUT.json

1. Citation correctness: every paper cited by an AI answer or insight must
   (a) be one of the papers that search returned for that question, and
   (b) resolve at its official registry: Crossref (DOI), arXiv, PubMed,
       OpenAlex or Semantic Scholar.
   Every [n] marker in the text must match a listed citation.
2. Metric accuracy: for up to 20 papers, the OpenAlex citation count shown by
   QuillVerge is compared with OpenAlex's own API (same source, re-fetched now).
"""

import json
import re
import sys
import time
from urllib.parse import quote

import httpx

client = httpx.Client(timeout=30, headers={"User-Agent": "QuillVerge-eval/0.1"}, follow_redirects=True)


def get(url: str, **params) -> httpx.Response:
    for attempt in range(4):
        resp = client.get(url, params=params)
        if resp.status_code != 429:
            return resp
        time.sleep(2 + attempt * 3)
    return resp


def resolves(pid: str) -> tuple[bool, str]:
    kind, _, value = pid.partition(":")
    if kind == "doi":
        r = get(f"https://api.crossref.org/works/{quote(value, safe='/')}")
        if r.status_code == 404:  # some DOIs are registered with DataCite, not Crossref
            r = get(f"https://api.openalex.org/works/doi:{value}")
        return r.status_code == 200, f"doi {r.status_code}"
    if kind == "arxiv":
        r = get("https://export.arxiv.org/api/query", id_list=value)
        return r.status_code == 200 and "<entry>" in r.text and "Error" not in r.text.split("<entry>")[1][:300], f"arxiv {r.status_code}"
    if kind == "pmid":
        r = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi", db="pubmed", id=value, retmode="json")
        ok = r.status_code == 200 and "error" not in r.json().get("result", {}).get(value, {"error": 1})
        return ok, f"pubmed {r.status_code}"
    if kind == "openalex":
        r = get(f"https://api.openalex.org/works/{value}")
        return r.status_code == 200, f"openalex {r.status_code}"
    if kind == "s2":
        r = get(f"https://api.semanticscholar.org/graph/v1/paper/{value}", fields="title")
        return r.status_code == 200, f"s2 {r.status_code}"
    return False, "unknown id type"


def main(raw_path: str, out_path: str) -> None:
    run = json.loads(open(raw_path).read())
    checks, metric_checks = [], []
    resolved_cache: dict[str, tuple[bool, str]] = {}

    for q in run["questions"]:
        retrieved = {r["paper"]["id"] for r in (q.get("search") or {}).get("results", [])}
        for kind in ("answer", "insights"):
            block = q.get(kind)
            if not block:
                continue
            text = block.get("text", "")
            if kind == "insights":
                text = " ".join(i["text"] for part in ("connections", "methods", "gaps") for i in block[part])
            numbers = {c["number"] for c in block["citations"]}
            markers = {int(n) for n in re.findall(r"\[(\d+)\]", text)}
            for c in block["citations"]:
                pid = c["paper_id"]
                if pid not in resolved_cache:
                    resolved_cache[pid] = resolves(pid)
                    time.sleep(0.4)
                ok, how = resolved_cache[pid]
                checks.append({"question": q["id"], "kind": kind, "paper_id": pid, "retrieved": pid in retrieved,
                               "resolves": ok, "how": how})
            checks.append({"question": q["id"], "kind": kind, "dangling_markers": sorted(markers - numbers)})

    # Metric accuracy: first OpenAlex-sourced metric of the top 2 papers per question.
    for q in run["questions"]:
        for r in (q.get("search") or {}).get("results", [])[:2]:
            m = next((m for m in r["metrics"] if m["source"] == "openalex" and m["citation_count"] is not None), None)
            if not m or len(metric_checks) >= 20:
                continue
            p = r["paper"]
            if p.get("doi"):
                live = get(f"https://api.openalex.org/works/doi:{p['doi']}")
            elif p["id"].startswith("openalex:"):
                live = get(f"https://api.openalex.org/works/{p['id'].split(':', 1)[1]}")
            else:
                continue
            now = live.json().get("cited_by_count") if live.status_code == 200 else None
            metric_checks.append({"question": q["id"], "paper_id": p["id"], "shown": m["citation_count"],
                                  "shown_fetched_at": m["fetched_at"], "openalex_now": now,
                                  "match": now == m["citation_count"]})

    cites = [c for c in checks if "paper_id" in c]
    summary = {
        "citations_checked": len(cites),
        "unique_papers_cited": len(resolved_cache),
        "cited_paper_was_retrieved": sum(c["retrieved"] for c in cites),
        "cited_paper_resolves": sum(c["resolves"] for c in cites),
        "dangling_markers": sum(len(c.get("dangling_markers", [])) for c in checks),
        "metric_papers_checked": len(metric_checks),
        "metric_exact_match": sum(m["match"] for m in metric_checks),
    }
    json.dump({"summary": summary, "citations": checks, "metrics": metric_checks}, open(out_path, "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
