"""Turn a raw run, its relevance labels and its citation checks into the scores.

Usage: python eval/scripts/score_eval.py RAW.json LABELS.json CHECKS.json OUT.json

Time saved uses the same openly stated model as the Results page
(frontend/src/api/timeSaved.ts): 3 minutes per query per database, plus
35 seconds to screen each title and abstract (Howard et al. 2020).
"""

import json
import statistics
import sys

MINUTES_PER_QUERY = 3
SECONDS_PER_ABSTRACT = 35


def main(raw_path: str, labels_path: str, checks_path: str, out_path: str) -> None:
    run = json.load(open(raw_path))
    labels = json.load(open(labels_path))
    checks = json.load(open(checks_path))["summary"]

    per_q = []
    for q in run["questions"]:
        s = q["search"]
        res = s["results"]
        rel = labels["relevance"][q["id"]]
        fields = {d for r in res for d in r["paper"]["disciplines"] if d != "other"}
        multi = sum(1 for r in res if len([d for d in r["paper"]["disciplines"] if d != "other"]) > 1)
        ins = q.get("insights") or {}
        queries = 1 + len((s.get("expansion") or {}).get("queries", []))
        databases = sum(src["ok"] for src in s["sources"])
        manual_min = queries * databases * MINUTES_PER_QUERY + s["total"] * SECONDS_PER_ABSTRACT / 60
        quill_s = s["took_ms"] / 1000 + (q.get("answer_seconds") or 0)
        per_q.append({
            "id": q["id"], "q": q["q"],
            "precision_at_10": sum(rel) / 10,
            "fields_in_top10": sorted(fields),
            "multi_field_papers_in_top10": multi,
            "insight_connections": len(ins.get("connections", [])),
            "cross_field": len(fields) >= 2 and len(ins.get("connections", [])) > 0,
            "sources_ok": databases, "records": s["total"],
            "search_seconds": round(s["took_ms"] / 1000, 1),
            "answer_seconds": q.get("answer_seconds"),
            "manual_minutes_estimate": round(manual_min, 1),
            "quillverge_seconds": round(quill_s, 1),
        })

    n = len(per_q)
    manual = [p["manual_minutes_estimate"] for p in per_q]
    quill = [p["quillverge_seconds"] for p in per_q]
    scores = {
        "questions": n,
        "precision_at_10_mean": round(statistics.mean(p["precision_at_10"] for p in per_q), 3),
        "precision_at_10_median": statistics.median(p["precision_at_10"] for p in per_q),
        "queries_with_5_relevant_in_top10": sum(p["precision_at_10"] >= 0.5 for p in per_q),
        "summary_accuracy": f'{labels["summary_correct"]}/{labels["summary_checked"]}',
        "summaries_refused_no_abstract": labels["summary_refused_no_abstract"],
        "cross_field_queries": f'{sum(p["cross_field"] for p in per_q)}/{n}',
        "multi_field_papers_share": round(sum(p["multi_field_papers_in_top10"] for p in per_q) / (10 * n), 3),
        "citations_checked": checks["citations_checked"],
        "citations_resolve": checks["cited_paper_resolves"],
        "citations_from_retrieved_papers": checks["cited_paper_was_retrieved"],
        "dangling_citation_markers": checks["dangling_markers"],
        "metric_exact_match": f'{checks["metric_exact_match"]}/{checks["metric_papers_checked"]}',
        "source_calls_ok": f'{sum(p["sources_ok"] for p in per_q)}/{4 * n}',
        "search_seconds_median": statistics.median(p["search_seconds"] for p in per_q),
        "search_plus_answer_seconds_median": statistics.median(quill),
        "manual_minutes_estimate_median": statistics.median(manual),
        "time_saved_share_estimate": round(1 - statistics.median(quill) / 60 / statistics.median(manual), 3),
    }
    json.dump({"scores": scores, "per_question": per_q}, open(out_path, "w"), indent=1)
    print(json.dumps(scores, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:5])
