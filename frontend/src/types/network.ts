// Mirrors backend/app/schemas/network.py. Keep the two in sync.

export interface NetworkLink {
  /** For `cites`, the citing paper. */
  source: string
  target: string
  kind: 'cites' | 'shared_refs'
  /** For `shared_refs`, how many references the two papers share. */
  weight: number
}

export interface Network {
  links: NetworkLink[]
  /** Paper ids OpenAlex knew, so their links could be checked. */
  resolved: string[]
  /** True if some OpenAlex lookups failed, so links may be missing. */
  incomplete: boolean
  /** Why the map is incomplete, in plain words. */
  note: string | null
  source: 'openalex'
  fetched_at: string
}
