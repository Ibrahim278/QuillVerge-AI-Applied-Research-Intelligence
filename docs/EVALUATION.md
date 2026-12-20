# Evaluation

We ran 15 cross-field questions against the live app on 20 December 2026 (02:34 to 02:48 UTC) and scored the answers against the targets in [PRD section 11](../PRD.md#11-evaluation-and-success-metrics).

## Results

| Metric | Target | Result | Met? |
|---|---|---|---|
| **Search relevance** (precision@10) | ≥ 0.7 | **0.89** mean, 1.0 median (133 of 150 papers relevant) | Yes |
| **Summary accuracy** | ≥ 85% | **100%** (27 of 27 summaries match their abstract) | Yes |
| **Cross-field connections** | ≥ 70% | **93%** (14 of 15 questions) | Yes |
| **Citation correctness** | 100% | **100%** (248 of 248 citations resolve, and all are papers the search returned) | Yes |
| **Research time saved** | ≥ 50% | **About 99%** (median 33 s vs. an estimated 105 min by hand) | Yes, as an estimate |
| **Metric accuracy** | 100% | **100%** (20 of 20 citation counts match OpenAlex) | Yes |
| **Usability** (5 users) | Most finish | Not run yet | Open |

Raw data: [`eval/results/`](../eval/results/). Scripts: [`eval/scripts/`](../eval/scripts/). Questions: [`eval/questions/questions.json`](../eval/questions/questions.json).

## How we measured

**Setup.** [`run_eval.py`](../eval/scripts/run_eval.py) sent each question to the live backend at `quillverge-api.onrender.com`, the same API the website uses. For each question it saved the top 10 search results, the AI answer (top 8 papers, as on the Results page), the Insights page output (top 10 papers) and AI summaries of the top 2 papers. The questions cover all four fields; 6 of them span three fields. Three come from the PRD user stories.

**Search relevance.** Each question has a written "relevant if" rule. Claude Code labelled each of the 150 papers as relevant or not from its title and abstract, using that rule, and marked borderline papers as not relevant. The labels and the reason for every "not relevant" are in [`labels-2026-12-20.json`](../eval/results/labels-2026-12-20.json). These labels are a single labeller's judgment, not a panel's.

**Summary accuracy.** We read all 27 generated summaries next to their abstracts and checked that the objective, method, results and limitations say only what the abstract says. A script also checked that every number in a summary appears in its abstract: none were missing. Three of the 30 top papers had no abstract, and the API refused to summarise them (HTTP 422) instead of guessing.

**Cross-field connections.** A question counts when its top 10 results cover at least two fields and the Insights page finds at least one cross-field connection. 73% of all top-10 papers are tagged with two or more fields.

**Citation correctness.** [`check_citations.py`](../eval/scripts/check_citations.py) took every citation in the 15 AI answers and 15 Insights outputs (248 citations, 146 different papers) and checked that:

- the paper was one of that question's search results (248 of 248),
- its ID resolves at the official registry: Crossref for DOIs, arXiv, or OpenAlex (248 of 248),
- every `[n]` marker in the text matches a listed citation (no unmatched markers).

**Metric accuracy.** For 20 papers, the OpenAlex citation count QuillVerge showed was compared with a fresh request to OpenAlex's own API. All 20 matched. Semantic Scholar counts are shown separately in the app and were not part of this check.

**Time saved.** We used the same model the Results page shows (F25): 3 minutes to write and run each query in each database by hand, plus 35 seconds to screen each title and abstract ([Howard et al. 2020](https://doi.org/10.1016/j.envint.2020.105623)). Each search ran 4 queries (the question plus 3 AI expansions) across up to 4 databases and returned a median of 97 records, so the manual estimate is a median of 105 minutes. QuillVerge took a median of 20 seconds to search and 33 seconds including the cited answer. This is a modelled estimate, not a timed study with people.

## Per question

| ID | Question | P@10 | Fields in top 10 | Insight connections | Search time |
|---|---|---|---|---|---|
| Q01 | How can vibration sensors detect early bone fractures? | 1.0 | Civil, Electrical, Health Care, Mechanical | 4 | 50.2 s |
| Q02 | material degradation in bridges | 0.9 | Civil, Health Care, Mechanical | 3 | 29.9 s |
| Q03 | What methods from robotics could improve prosthetic grip control? | 1.0 | Electrical, Health Care, Mechanical | 3 | 20.8 s |
| Q04 | Fatigue failure prediction for orthopaedic implants | 0.9 | Health Care, Mechanical | 4 | 19.9 s |
| Q05 | Piezoelectric energy harvesting from human walking | 0.7 | Civil, Electrical, Health Care, Mechanical | 3 | 22.3 s |
| Q06 | Structural health monitoring of buildings with wireless sensor networks | 1.0 | Civil, Electrical, Mechanical | 4 | 17.5 s |
| Q07 | Machine learning for ECG arrhythmia detection on low-power wearable hardware | 0.9 | Electrical, Health Care | 4 | 19.2 s |
| Q08 | Finite element modelling of soft tissue for surgical simulation | 1.0 | Health Care, Mechanical | 3 | 17.8 s |
| Q09 | Concrete crack detection with deep learning and drones | 1.0 | Civil | 3 | 16.9 s |
| Q10 | Smart grid demand response for hospitals | 0.1 | Civil, Electrical, Health Care | 3 | 19.5 s |
| Q11 | Seismic base isolation methods applied to protect medical equipment | 0.8 | Civil, Health Care | 3 | 21.1 s |
| Q12 | Gait analysis with inertial sensors for fall risk in elderly people | 1.0 | Electrical, Health Care | 4 | 23.0 s |
| Q13 | Thermal management of lithium-ion batteries in electric vehicles | 1.0 | Electrical, Mechanical | 3 | 17.7 s |
| Q14 | Corrosion monitoring of steel reinforcement using electrochemical sensors | 1.0 | Civil, Electrical, Mechanical | 3 | 19.8 s |
| Q15 | Exoskeleton control using EMG signals for stroke rehabilitation | 1.0 | Electrical, Health Care, Mechanical | 4 | 21.5 s |

Q01 was the first search after a quiet period, which explains its longer time.

## What went wrong, and what to fix

1. **Narrow two-field questions can drift to one field.** Q10 ("smart grid demand response for hospitals") returned mostly general smart-grid papers; only 1 of 10 was about hospitals. The likely cause is that the rerank favours the larger topic. A fix is to require each part of the question in the expanded queries, or to rerank against each part separately.
2. **Field tags are sometimes wrong.** Bone vibration papers (Q01) were tagged Civil, and the drone crack-detection papers (Q09) were tagged only Civil even though they are computer vision work. Tags come from OpenAlex concepts plus keyword rules, and the keyword rules are too broad.
3. **Sources sometimes fail.** 57 of 60 source calls worked: PubMed failed once and Semantic Scholar failed twice (rate limits). The app still answered from the other sources and shows which ones failed.
4. **Papers with no abstract cannot be summarised.** 3 of the 30 top papers had none. The app says so instead of inventing a summary, which is the right behaviour, but these papers still rank highly.

## How to rerun

```bash
pip install httpx
python eval/scripts/run_eval.py --out eval/results/raw-run-DATE.json      # about 15 minutes
python eval/scripts/check_citations.py eval/results/raw-run-DATE.json eval/results/citation-checks-DATE.json
# label relevance by hand in eval/results/labels-DATE.json, then:
python eval/scripts/score_eval.py eval/results/raw-run-DATE.json eval/results/labels-DATE.json \
  eval/results/citation-checks-DATE.json eval/results/scores-DATE.json
```

Each run calls Claude about 75 times (15 query expansions, 15 answers, 15 Insights and up to 30 summaries), fewer when results are already cached.
