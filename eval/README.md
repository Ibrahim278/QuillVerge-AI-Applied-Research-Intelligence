# Evaluation

Scripts and data for the metrics in PRD section 11. The full write-up of the latest run is in [docs/EVALUATION.md](../docs/EVALUATION.md).

| Folder | Contents |
|---|---|
| `questions/` | `questions.json`: 15 cross-field questions, each with a "relevant if" rule for labelling |
| `scripts/` | `run_eval.py` (query the live API and save raw responses), `check_citations.py` (resolve every citation and re-check citation counts at the source), `score_eval.py` (compute the scores) |
| `results/` | One set of files per run: `raw-run-*.json`, `labels-*.json`, `citation-checks-*.json`, `scores-*.json` |

## Latest run (2026-12-20, live app)

| Metric | Target | Result |
|---|---|---|
| Search relevance (precision@10) | ≥ 0.7 | 0.89 |
| Summary accuracy | ≥ 85% | 100% (27/27) |
| Cross-field connections | ≥ 70% | 93% (14/15) |
| Citation correctness | 100% | 100% (248/248) |
| Research time saved (estimate) | ≥ 50% | ~99% (33 s vs. ~105 min) |
| Metric accuracy | 100% | 100% (20/20) |
