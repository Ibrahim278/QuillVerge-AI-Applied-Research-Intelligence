// Mirrors backend/app/schemas/search.py. Keep the two in sync.

import type { Answer } from './ai'
import type { Discipline, Paper, PaperMetrics, Source } from './paper'

export interface SearchResult {
  paper: Paper
  /** One entry per source that reported metrics. Never merge them. */
  metrics: PaperMetrics[]
  score: number
  /** Cosine similarity to the question, when semantic rerank ran. */
  similarity: number | null
}

export interface SourceStatus {
  source: Source
  ok: boolean
  count: number
  error: string | null
}

/** AI-generated search terms per field. Label as AI in the UI. */
export interface QueryExpansion {
  terms: Partial<Record<Discipline, string[]>>
  queries: string[]
  model: string
  ai_generated: true
}

export interface SearchResponse {
  query: string
  total: number
  results: SearchResult[]
  sources: SourceStatus[]
  took_ms: number
  expansion: QueryExpansion | null
  reranked: boolean
}

export type SortBy = 'relevance' | 'citations' | 'year'

/** A search saved on the server under a short id, so a link opens it as it was shared. */
export interface SharedSearch {
  id: string
  params: {
    q: string
    disciplines: Discipline[]
    sort: SortBy
    year_from: number | null
    year_to: number | null
    open_access: boolean | null
    min_citations: number | null
    limit: number
  }
  response: SearchResponse
  answer: Answer | null
  answer_paper_ids: string[]
  created_at: string
}
