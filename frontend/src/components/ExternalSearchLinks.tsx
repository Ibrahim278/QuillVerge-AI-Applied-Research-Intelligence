/**
 * Links that run a search on Google Scholar and ResearchGate. Neither has a public API
 * and their terms forbid automated searching, so QuillVerge never queries them itself:
 * the person clicks through and searches there (CLAUDE.md rule 4).
 */
function externalSearchUrls(query: string): { label: string; href: string }[] {
  const q = encodeURIComponent(query)
  return [
    { label: 'Google Scholar', href: `https://scholar.google.com/scholar?q=${q}` },
    { label: 'ResearchGate', href: `https://www.researchgate.net/search/publication?q=${q}` },
  ]
}

export function ExternalSearchLinks({ query, label = 'Also search on' }: { query: string; label?: string }) {
  return (
    <p className="text-xs text-gray-500">
      {label}{' '}
      {externalSearchUrls(query).map((l, i) => (
        <span key={l.label}>
          {i > 0 && ' · '}
          <a href={l.href} target="_blank" rel="noreferrer" className="text-brand-700 hover:underline">
            {l.label} ↗
          </a>
        </span>
      ))}
    </p>
  )
}
