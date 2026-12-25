<p align="center"><img src="frontend/public/logo.png" alt="QuillVerge AI logo" width="160"></p>

# QuillVerge AI: Applied Research Intelligence

> **Where research fields converge.** One research assistant that breaks down the walls between engineering and health disciplines.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Status](https://img.shields.io/badge/status-hackathon%20MVP-orange)](#roadmap)
[![Built with Claude Code](https://img.shields.io/badge/built%20with-Claude%20Code-8A2BE2)](https://claude.com/claude-code)

Built for the **Pak Angels Hackathon**. See the full [Product Requirements Document](PRD.md).

**Try it live:** [quillverge-ai.vercel.app](https://quillverge-ai.vercel.app) (API: [quillverge-api.onrender.com/docs](https://quillverge-api.onrender.com/docs)). The backend runs on a free Render server; a scheduled GitHub Action pings it every 10 minutes so it does not fall asleep. See [Deployment](#deployment).

The use case for this project can be viewed on Ibrahim Irfan's Portfolio at: https://www.ibrahim-irfan.io/projects/quillverge-ai

---

## The problem

Many important breakthroughs happen where fields meet: biomedical devices (Health Care + Electrical), smart infrastructure (Civil + Electrical), or prosthetics and robotics (Mechanical + Health Care). But research is split up by discipline. Each field has its own journals, databases and vocabulary, so it is hard for researchers to find useful work outside their own area. The same idea can even have different names, such as "fatigue failure" in Mechanical and "material degradation" in Civil, so ordinary keyword search misses it. The result is duplicated work and slower innovation.

## Proposed solution

QuillVerge is an AI-powered, **multi-page research web app** that works across **Mechanical, Civil, Electrical and Health Care**. You ask a research question in plain language. QuillVerge searches several sources at once (such as IEEE Xplore, PubMed, arXiv, Semantic Scholar and OpenAlex), finds relevant studies from different disciplines, explains them in a common language, and shows how much impact each paper has had through citation metrics, reviews, graphs and visuals.

### What works today

| | |
|---|---|
| **Search across four fields** | One question searches OpenAlex, Semantic Scholar, arXiv, PubMed and IEEE Xplore at once (see [Data sources](#data-sources)), with one-click links to run it on Google Scholar and ResearchGate. Claude adds each field's own terms (for example "structural health monitoring" for Civil), duplicates are merged, and local embeddings rank papers by meaning. |
| **Results by field** | Papers grouped by Mechanical, Civil, Electrical and Health Care, or as one ranked list. Sort by relevance, citations or year; filter by field, year range, minimum citations and open access. |
| **Cited AI answer** | An answer at the top of Results, written only from the top 8 papers. Every claim links to a retrieved paper; citations that do not match one are removed. |
| **Paper details** | Authors, venue, DOI / arXiv / PubMed links, abstract, an AI summary (objective, method, results, limitations), citation metrics per source with fetch time, and a citations-per-year chart. |
| **Reviews** | Published peer reviews by others (from Crossref and Europe PMC, with links), reader reviews with 1 to 5 stars, and an AI review of strengths, weaknesses, limitations and evidence, shown apart and clearly labelled. |
| **Search history** | Every search is saved in your browser with its results and AI answer. Reopen it from **History** or **Recent searches** and it shows instantly, without searching again; **Search again** fetches fresh results. Remove one search or clear them all. Nothing is stored on the server. |
| **Term translation** | Ask for any key term in a paper to be explained for a reader from another field, using only terms that appear in the paper. |
| **Insights and Analytics** | Insights lists cross-field connections, transferable methods and research gaps, each citing the papers it comes from. Analytics charts papers per year by field, citation growth, field mix, top authors and venues; every chart downloads as a PNG. |
| **Library, Compare and Network** | Save papers into collections with notes, compare two to four side by side (metrics, trends and a cited AI summary), and explore an interactive citation network map. |
| **Assistant and chatbot** | The Assistant page chats over the papers of a search with [n] citations. The "Ask QuillVerge" chatbot on every page explains how to use the app and answers about the current results. |
| **Export and share** | Cite any paper in APA, IEEE, Vancouver or BibTeX, share a search with a short link, download a PDF report, and see an estimate of the time each search saved. Light and dark mode. |
| **Honest by design** | No invented papers or reviews. Every metric names its source and fetch time, citation counts from different sources are never mixed, and all AI content is labelled. If Claude is unavailable, search still works. |

Screenshots from the live site (December 19, 2026):

![Landing page with the QuillVerge AI logo](docs/screenshots/landing-page.jpg)

![Cited AI answer from the top 8 papers, with links to Google Scholar and ResearchGate](docs/screenshots/ai-answer.jpg)

![Results page: papers grouped by field, with citation counts and their source](docs/screenshots/results-page.jpg)

![Paper details: AI summary, DOI and "Find it on" links](docs/screenshots/paper-page.jpg)

![Citation metrics with source and fetch time, citations per year and Cite this paper](docs/screenshots/citation-metrics.jpg)

![The QuillVerge AI chatbot in dark mode](docs/screenshots/chatbot-dark-mode.jpg)

![Reviews: published reviews by others, reader reviews and the AI review](docs/screenshots/published-reviews.png)

### Key features (full plan)

**Search and understanding**

- **Cross-domain search**: finds related work across fields even when they use different terms for the same idea.
- **Terminology translation**: explains technical terms from one field so researchers from another field can understand them.
- **Automatic summaries**: gives each paper's objective, method, results and limitations.
- **Interdisciplinary insight discovery**: shows how methods or results from one field could solve problems in another, and points out unexplored research gaps.
- **Source-backed answers**: uses Retrieval-Augmented Generation (RAG), so every answer cites real sources.
- **Research assistant chat**: ask follow-up questions about a set of papers and get cited answers.

**Paper metrics and analytics**

- **Citation metrics**: total citations, influential citations, references, and citations per year for every paper.
- **Citation trend graphs**: line and bar charts of how many times each paper has been cited, year by year.
- **Field-normalised impact**: compares a paper's citations with others from the same field and year, where the data source provides it.
- **Interdisciplinary reach**: shows which disciplines cite a paper, so you can see how far an idea has travelled beyond its home field.
- **Human and AI reviews**: every paper page shows two kinds of review side by side.
  - **Human reviews**: 1 to 5 star ratings and written reviews from QuillVerge users, plus peer reviews that journals and preprint platforms have published (from Crossref and Europe PMC).
  - **AI reviews**: an AI-generated critical review of the paper's strengths, weaknesses, limitations and how well the evidence supports its claims, clearly labelled as AI-generated.
- **Topic analytics dashboard**: publications per year by discipline, most-cited papers, top authors and venues, and open-access share for any search.
- **Paper comparison**: put two to four papers side by side with their metrics and citation trends.
- **Citation network map**: an interactive graph of how papers and disciplines cite each other.

**Organise and export**

- **Library and collections**: save papers into collections and add your own notes.
- **Citation generation**: exports references in IEEE, APA, Vancouver, BibTeX and other formats, one at a time or for a whole collection.
- **Chart export**: download any chart as an image for slides or reports.

### App pages

| Page | What it shows |
|---|---|
| **Landing** | Tagline, search box with the demo questions, the four fields, how it works, features and data sources. |
| **Search** | Question box, discipline filters (Mechanical, Civil, Electrical, Health Care), example questions and recent searches. |
| **Results** | Papers grouped by discipline, each card with a short summary, year, venue and citation count. Sort by relevance, citations or year, and filter by year range, open access or minimum citations. |
| **Paper details** | Full AI summary, key metrics, citations-per-year chart, who cites it by discipline, human reviews and ratings alongside the AI review, term explanations, related papers and citation export. |
| **History** | Your last 25 searches, saved in this browser with their results and AI answers. Open one to see it again instantly. |
| **Insights** | Cross-field connections, transferable methods and research gaps for a search, written by AI from the top papers of each field. Every insight cites the papers it comes from. Also lists papers already tagged with more than one field. |
| **Analytics dashboard** | For a search: papers per year by field, citation growth (OpenAlex), field mix, top authors and venues, open-access share and the most-cited papers with their source. Each chart downloads as a PNG. |
| **Citation network** | Interactive map of papers (sized by citations, coloured by discipline) and the links between them. |
| **Compare** | Two to four papers from your Library side by side: metrics table with sources, overlaid citation trends and a cited AI summary of the differences. |
| **Research assistant** | Chat about a search's top papers or a Library collection. Every answer cites the papers it uses, and it says when they don't cover the question. |
| **Library** | Saved collections with personal notes, kept in this browser, and citation export for a whole collection. |
| **Search report** | A printable report of a search: the AI answer and insights (if made), the top 20 papers with citation counts and their source, and references in APA, IEEE or Vancouver. "Save as PDF" opens the print window. |
| **About** | How QuillVerge works, each data source, how each metric is calculated, how AI content is labelled and where your data goes. |

On every page: an **Ask QuillVerge** chatbot that explains the app and answers about the current search's papers, and a **dark mode** toggle. Results also has **Share**, a link that opens the same results and answer for anyone.

### Who it is for

Students, engineers, healthcare professionals and researchers who want to find new ideas, judge which papers matter most, avoid duplicate work and speed up innovation across fields.

## Data sources

Every search goes to these sources at the same time, through their official APIs only. Nothing is scraped. Responses are cached for an hour, and each source has its own rate limiter. Every metric shows which source it came from and when it was fetched, and citation counts from different sources are never mixed.

| Source | What QuillVerge uses it for | Access |
|---|---|---|
| [OpenAlex](https://openalex.org) | Papers in every field, citation counts, citations per year, reference lists (citation network), field tags, open-access status. Also runs the AI-expanded field queries. | Free. Optional `OPENALEX_API_KEY` raises the daily budget 10 times; `OPENALEX_EMAIL` is sent as the contact address. |
| [Semantic Scholar](https://www.semanticscholar.org/product/api) | Papers, citation counts, influential citation counts, reference counts. | Free. `SEMANTIC_SCHOLAR_API_KEY` recommended; the keyless pool is often busy. |
| [arXiv](https://info.arxiv.org/help/api/) | Preprints in engineering, physics and computing. No citation counts. | Free, no key. One call every 3 seconds. |
| [PubMed](https://www.ncbi.nlm.nih.gov/books/NBK25501/) (NCBI E-utilities) | Health and life-science papers. No citation counts. | Free. Optional `NCBI_API_KEY` for a higher rate. |
| [IEEE Xplore](https://developer.ieee.org) | IEEE journals and conferences, mostly electrical, electronic and computer engineering, with IEEE citation counts. Records without a DOI are skipped so every result can be cited. | Free key from [developer.ieee.org](https://developer.ieee.org) (register, create an app, wait for approval). Set `IEEE_XPLORE_API_KEY`; without it the source is simply left out. The About page shows whether it is on. |
| [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) and [Europe PMC](https://europepmc.org/RestfulWebService) | Published peer reviews, decision letters and preprint evaluations linked to a paper. | Free, no key. |
| [Google Scholar](https://scholar.google.com) and [ResearchGate](https://www.researchgate.net) | **Links only.** Results show "Also search on Google Scholar / ResearchGate", and each paper has "Find it on" links. | Neither offers a public search API, and both forbid automated searching in their terms, so QuillVerge never queries them itself. |

## How it works

```mermaid
flowchart LR
    Q([Plain-language question]) --> P[Claude query expansion<br/>terms per field]
    P --> S[Parallel search<br/>OpenAlex · Semantic Scholar · arXiv · PubMed]
    S --> D[Merge duplicates<br/>tag disciplines]
    D --> R[Local embeddings<br/>rerank by meaning]
    R --> L[Claude + RAG<br/>cited answer · summaries · AI review]
    D --> M[Metrics per source<br/>citations · trends]
    D --> PR[Published reviews<br/>Crossref · Europe PMC]
    L --> UI[React app<br/>results · paper details · reviews]
    M --> UI
    PR --> UI
    DB[(SQLite cache<br/>and reader reviews)] -.-> UI
```

## Tech stack

| Layer | Technology |
|---|---|
| Languages | **Python 3.10+** (backend), **TypeScript** (frontend) |
| AI model | **Claude Opus 5.5** through the official `anthropic` Python SDK, called only from `backend/app/llm/` so the provider can be swapped |
| Retrieval | Local `all-MiniLM-L6-v2` embeddings (fastembed, ONNX) that rerank results by meaning; vectors kept in memory, ChromaDB only if we outgrow that |
| Frontend | **React** (with Vite), React Router for pages, Tailwind CSS for styling |
| Charts and visuals | Recharts for line and bar charts, a force-directed graph library (such as react-force-graph or Cytoscape.js) for the citation network |
| Backend | **FastAPI** REST API |
| App database | SQLite (standard library `sqlite3`) for reader reviews and a cache of papers, metrics and AI output |
| Data sources | **Built:** OpenAlex (citations per year), Semantic Scholar, arXiv, PubMed, IEEE Xplore (with a key), Crossref and Europe PMC (published peer reviews); links out to Google Scholar and ResearchGate. See [Data sources](#data-sources). OpenReview is left out because its API asks guests to pass a browser challenge. |

### Frontend

A **React** multi-page app (built with Vite, routed with React Router) that users open in the browser. It talks to the backend over HTTP/JSON and covers every page in the [App pages](#app-pages) table above. Charts are interactive (hover for exact numbers, click a bar or node to open that paper) and can be downloaded as images.

We chose React for a polished, responsive interface that we can keep growing after the hackathon. Keeping it separate from the Python backend means the UI and the AI logic can be built in parallel.

### Backend

A **FastAPI** service, also in Python, that does all the heavy lifting. The frontend only calls its endpoints.

Citation metrics already come back with every paper from `/search` and `/papers/{id}`. Full details are in the interactive docs at `/docs`.

| Endpoint | Purpose |
|---|---|
| `GET /health` | **Built.** API version and whether the Claude key is set. |
| `GET /search` | **Built.** Search OpenAlex, Semantic Scholar, arXiv and PubMed in parallel, merge duplicates (DOI, arXiv ID, PubMed ID, then title), tag disciplines and rank. Filters: `disciplines`, `sources`, `year_from`, `year_to`, `open_access`, `min_citations`; `sort` = relevance, citations or year. Claude adds field-specific queries (`expand`) and local embeddings rerank by meaning (`semantic`). Citation counts stay per source. |
| `POST /answer` | **Built.** Source-backed answer with inline [n] citations, written only from the papers whose ids you pass (the top results). Markers that do not match a passed paper are removed. |
| `GET /papers/{id}` | **Built.** One paper by QuillVerge id (`doi:…`, `arxiv:…`, `pmid:…`), with per-source metrics. Papers seen in a recent search load instantly, and opened papers are cached in SQLite for a day. |
| `GET /papers/{id}/summary` | **Built.** AI summary (objective, method, results, limitations) from the abstract, labelled AI-generated. |
| `GET /papers/{id}/metrics` | *Planned.* Citation count, influential citations, references, citations per year, field-normalised impact |
| `GET /papers/{id}/citing` | *Planned.* Papers that cite this one, with their disciplines (for interdisciplinary reach) |
| `GET /papers/{id}/reviews` | **Built.** Human reviews: average stars, count and each review. Stored in SQLite. |
| `POST /papers/{id}/reviews` | **Built.** Add a 1 to 5 star rating, text and an optional name. Only papers a source can return can be reviewed. |
| `GET /papers/{id}/public-reviews` | **Built.** Reviews by others that are already published, with links: journal peer reviews, decision letters and author responses registered in Crossref, and preprint evaluations found through Europe PMC (Sciety). Most papers have none. |
| `GET /papers/{id}/ai-review` | **Built.** AI review from the abstract: strengths, weaknesses, limitations and an evidence rating (strong, moderate, weak, unclear). Labelled AI-generated and never mixed with human reviews. |
| `GET /papers/{id}/terms` | **Built.** Explain the paper's key terms (or one `term`) for a reader from another field (`to`). Terms must appear in the paper. Labelled AI-generated. |
| `POST /chat` | **Built.** Research assistant: the next reply in a conversation about up to 12 papers, answered only from their abstracts with [n] citations. Says so when the papers do not cover the question. |
| `POST /compare` | **Built.** AI summary of how 2 to 4 papers differ, from their abstracts, with [n] citations. Must cite at least two of them. |
| `POST /insights` | **Built.** Cross-field connections, transferable methods and research gaps from the papers whose ids you pass (2 to 12). Every item cites at least one of them; items that cite nothing are dropped. Labelled AI-generated. |
| `POST /analytics` | *Not needed.* The Analytics page works out its statistics in the browser from the search results. |
| `POST /network` | **Built.** Citation links (one paper cites another) and shared-reference links among up to 60 papers, from OpenAlex reference lists. |
| `POST /shares`, `GET /shares/{id}` | **Built.** Share links. The server reruns (or reuses its cached copy of) the search and the AI answer, never data the browser sent, and keeps the copy for up to 30 days under a short id. The free host wipes it on redeploy; an expired link just runs the search again. |
| `POST /help` | **Built.** The chatbot on every page: explains how to use QuillVerge (from a fixed site guide) and answers about up to 8 papers of the current search with [n] citations. It never answers research questions from memory; it suggests a search instead. Labelled AI-generated. |
| `GET/POST /library` | *Not needed.* The Library lives in the browser (localStorage). |
| `POST /citations` | *Not needed.* Citations are formatted in the browser. |

Inside the backend: source connectors, a metrics service that merges and caches citation data, an embedding layer that reranks results by meaning, the LLM agent that plans queries and reasons over results, the review store, and the citation formatter.

The exact choices are tracked in the [PRD](PRD.md#10-tech-stack) and may change as we build.

## Built with Claude Code

This project is being built for the **Pak Angels Hackathon**, which has a tight deadline. To move fast, we are using [Claude Code](https://claude.com/claude-code), Anthropic's agentic coding tool, to help with planning, writing code, documentation and testing. All AI-assisted work is reviewed by the team before it is merged. Project rules for Claude Code live in [CLAUDE.md](CLAUDE.md), and every work session is logged in [SESSIONS.md](SESSIONS.md).

## Evaluation

We ran 15 cross-field questions against the live app on 20 December 2026 and scored the results against the PRD targets. Full method, per-question results and known weaknesses: [docs/EVALUATION.md](docs/EVALUATION.md).

| Metric | How we measured it | Target | Result |
|---|---|---|---|
| **Search relevance** | Precision@10, each paper labelled from its title and abstract | ≥ 0.7 | **0.89** |
| **Summary accuracy** | 27 AI summaries read against their abstracts | ≥ 85% | **100%** |
| **Cross-field connections** | Top 10 covers 2+ fields and Insights finds a connection | ≥ 70% | **93%** (14 of 15) |
| **Citation correctness** | Every cited ID resolved at Crossref, arXiv or OpenAlex, and was a retrieved paper | 100% | **100%** (248 of 248) |
| **Research time saved** | The app's own estimate: manual search and screening vs. QuillVerge's time | ≥ 50% | **~99%** (33 s vs. ~105 min, estimated) |
| **Metric accuracy** | 20 OpenAlex citation counts re-fetched from OpenAlex | 100% | **100%** (20 of 20) |

The weakest question was "smart grid demand response for hospitals" (precision 0.1): it drifted to general smart-grid papers. A usability test with users has not been run yet. Scripts and raw data are in [`eval/`](eval/).

## Getting started

> Search, Results, Paper details, AI answers and summaries, all three kinds of review, and search history work today. The remaining features are scheduled in [ROADMAP.md](ROADMAP.md).

```bash
git clone https://github.com/Ibrahim278/QuillVerge-AI-Applied-Research-Intelligence.git
cd QuillVerge-AI-Applied-Research-Intelligence
```

Prerequisites: Python 3.10+ and Node.js 24 (22.22+ also works; the frontend tests need it, though the app itself runs on Node 20.19+).

**Backend** (terminal 1, API docs at http://localhost:8000/docs):

```bash
cp .env.example .env   # then add your API keys
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt   # about 200 MB; no torch needed
uvicorn app.main:app --reload        # first search downloads the 90 MB embedding model once
pytest                 # run the tests
```

**Frontend** (terminal 2, app at http://localhost:5173):

```bash
cd frontend
npm install
npm run dev
npm test               # also: npm run lint, npm run build
```

Environment variables (one `.env` at the repo root serves both apps):

```env
ANTHROPIC_API_KEY=your_anthropic_api_key   # Claude Opus 5.5 for query expansion, answers, summaries and AI reviews
SEMANTIC_SCHOLAR_API_KEY=recommended   # without it, Semantic Scholar rate-limits most searches
OPENALEX_EMAIL=optional  # contact address sent to OpenAlex and Crossref (polite pool)
OPENALEX_API_KEY=optional  # free OpenAlex key: 10x the keyless daily budget
IEEE_XPLORE_API_KEY=optional  # free key from developer.ieee.org; turns on the IEEE Xplore source
NCBI_API_KEY=optional   # PubMed
VITE_API_URL=http://localhost:8000   # where the frontend finds the backend
# Optional switches
QUERY_EXPANSION=true    # Claude adds field-specific search terms
SEMANTIC_RERANK=true    # local embeddings rerank results by meaning
DATABASE_URL=sqlite:///./quillverge.sqlite3   # reviews and cache
```

The Claude key needs API credit (Plans & Billing at platform.claude.com); a Claude chat subscription does not cover API use. Without a working key, search, metrics and reviews still work, and the AI panels say that AI is unavailable.

## Deployment

QuillVerge is live:

| Part | Host | URL |
|---|---|---|
| Frontend (React) | Vercel, free plan | https://quillverge-ai.vercel.app |
| Backend (FastAPI) | Render, free web service | https://quillverge-api.onrender.com ([API docs](https://quillverge-api.onrender.com/docs), [health](https://quillverge-api.onrender.com/health)) |

**How it deploys.** Both hosts watch `main` on GitHub. Merging a pull request redeploys both: Render rebuilds the backend from [`render.yaml`](render.yaml) (root `backend`, Python, free plan) and Vercel rebuilds the frontend from `frontend/` using [`frontend/vercel.json`](frontend/vercel.json). Nothing needs to be run by hand.

**Settings.** On Render: `ANTHROPIC_API_KEY`, `CORS_ORIGINS` (the Vercel URL), and optionally `SEMANTIC_SCHOLAR_API_KEY`, `OPENALEX_EMAIL`, `OPENALEX_API_KEY` (recommended: Render shares IP addresses, so the keyless OpenAlex budget runs out), `NCBI_API_KEY`, `IEEE_XPLORE_API_KEY` and `CORS_ORIGIN_REGEX` for Vercel preview builds. On Vercel: `VITE_API_URL` (the Render URL, no trailing slash).

**What to expect on the free tiers**

- Render's free tier sleeps after 15 minutes without traffic, which makes the next request take up to a minute. A GitHub Actions workflow (`keep-render-awake.yml`) pings `/health` every 10 minutes to prevent this. If it ever does sleep, the Results page says so when a search runs long.
- A new search takes about 20 seconds on the free CPU (four sources, query expansion and the embedding rerank), and the AI answer about 13 seconds more. Repeating a search takes under a second.
- Every deploy or restart wipes the server's SQLite file, so reader reviews and the server cache reset. Search history is kept in the browser, so it survives this.
- Before a demo, open the site a few minutes early and run each demo question once to warm the caches.

**Deploying your own copy.** Step-by-step instructions (Render Blueprint first, then Vercel, then connect the two with `CORS_ORIGINS`), every environment variable and the memory limits are in [docs/DEPLOY.md](docs/DEPLOY.md).

## Project structure

Starter folders exist for every component. Each one has a README that says what goes in it.

```text
QuillVerge/
├── frontend/                  # React + Vite + TypeScript multi-page app
│   ├── public/                # Static assets
│   └── src/
│       ├── pages/             # Search, Results, Paper, Insights, Analytics,
│       │                      # Network, Compare, Assistant, Library, About
│       ├── components/        # Paper cards, metric tiles, review widgets, filters
│       ├── charts/            # Citation trends, discipline breakdown, network graph
│       ├── api/               # Typed client for the backend endpoints
│       ├── types/             # Shared TypeScript types
│       └── styles/            # Tailwind and global styles
├── backend/
│   ├── app/
│   │   ├── api/               # FastAPI routers
│   │   ├── agent/             # Query planner and reasoning loop
│   │   ├── llm/               # Swappable LLM provider wrapper and prompts
│   │   ├── sources/           # OpenAlex, Semantic Scholar, arXiv, PubMed; merge and rank
│   │   ├── retrieval/         # Local embeddings and semantic rerank
│   │   ├── metrics/           # Citation metrics: merge, normalise, cache
│   │   ├── reviews/           # Published reviews (Crossref, Europe PMC) and AI reviews
│   │   ├── insights/          # Cross-field insights and term translation
│   │   ├── analytics/         # Topic dashboard and citation network data
│   │   ├── citations/         # IEEE / APA / Vancouver / BibTeX formatting
│   │   ├── db/                # SQLite store: reader reviews and cache
│   │   ├── schemas/           # Pydantic models
│   │   └── core/              # Settings and logging
│   ├── tests/
│   └── requirements.txt
├── eval/                      # Evaluation questions, scripts and results
├── docs/                      # Extra documentation and screenshots
├── .env.example               # Environment variable template
├── CLAUDE.md                  # Guidance for Claude Code and contributors
├── SESSIONS.md                # Log of work sessions and decisions
├── PRD.md
└── README.md
```

## Roadmap

The hour-by-hour plan to the deadline is in [ROADMAP.md](ROADMAP.md).

**MVP (hackathon)**

- [x] Project setup, PRD and README
- [x] Starter folders, CLAUDE.md and session log
- [x] FastAPI and React app scaffold (`/health`, settings, Claude wrapper, `Paper` schema, routed page shell, tests)
- [x] Search connectors (arXiv, Semantic Scholar, PubMed, OpenAlex) and `GET /search`
- [x] Cross-domain semantic search (AI query expansion and embedding rerank)
- [x] Summaries and RAG answers with citations
- [x] Multi-page React app: Search, Results and Paper details pages
- [x] Citation metrics and citations-per-year charts
- [x] Insight discovery (Insights page)
- [x] Terminology translation
- [x] Human and AI reviews, plus published peer reviews by others
- [x] Citation export (APA, IEEE, Vancouver, BibTeX)
- [x] Search history saved in the browser
- [x] Deployed: Vercel frontend and Render backend
- [x] Evaluation results ([docs/EVALUATION.md](docs/EVALUATION.md))
- [ ] Demo video

**Stretch goals**

- [x] Analytics dashboard with PNG chart export
- [x] Citation network map
- [x] Compare page
- [x] Library with collections and notes
- [x] Research assistant chat
- [x] IEEE Xplore connector (on when `IEEE_XPLORE_API_KEY` is set)

## Future work

Ideas for after the hackathon, grouped by theme.

**Accounts and collaboration**

- Sign-in so search history and the Library sync across devices.
- Shared team libraries with comments.

**Deeper research**

- Upload your own PDFs and ask questions across them.
- Full-text reading of open-access papers, beyond abstracts.
- Alerts when new papers match a saved search.

**More sources**

- IEEE Xplore turned on by default, plus Scopus through a university partnership (Elsevier needs an institutional token).
- Standards, patents and clinical trials, which matter for engineering and health care.

**Trust and quality**

- Warnings for retracted papers and predatory journals.
- A published evaluation benchmark that is rerun on every release.

**Scale**

- A paid server with no cold starts, and a persistent database, so reader reviews and share links survive redeploys.
- Domains beyond the current four.

## Acknowledgements

The initial idea builds on an open-source, MIT-licensed "AI Research Agent" prototype by Vaibhav Bhoyate ([vaibhavv-labs/AI-Research-Agent](https://github.com/vaibhavv-labs/AI-Research-Agent)), a small Python ReAct agent using Groq and web search.

## Team

**Team NeuralAI**

| Member | Role | Main contributions |
|---|---|---|
| **Ibrahim Irfan** ([@Ibrahim278](https://github.com/Ibrahim278)) | Team lead, AI and full stack | PRD, roadmap and architecture; the Claude layer (cited answers, summaries, AI reviews); deployment on Vercel and Render |
| **Ali Raza** ([@alirazakk0985](https://github.com/alirazakk0985)) | Backend and data sources | Source connectors (OpenAlex, Semantic Scholar, arXiv, PubMed, IEEE Xplore); duplicate merging, rate limits and caching; citation network, reviews and share-link APIs |
| **Fizza Fatima** ([@fizzafatima777](https://github.com/fizzafatima777)) | Frontend engineer | Search, Results, Paper, Library and Compare pages; search history, share links, citation export, dark mode and the PDF report |
| **Hania Batool** ([@RosiRoses](https://github.com/RosiRoses)) | AI and retrieval engineer | Per-field query expansion and embedding rerank; term translation, Insights, the Assistant chat and the "Ask QuillVerge" chatbot |
| **Noor Fatima** ([@noorfatima077](https://github.com/noorfatima077)) | UI/UX and visual design | Logo and logo-matched theme; Analytics charts; citation network map; landing page |
| **Dua Farooq** | QA, evaluation and docs | Backend and frontend tests; evaluation plan and live checks; README, session log, slides and demo script |

## License

To be decided by the team.
