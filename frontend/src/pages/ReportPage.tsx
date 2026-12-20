import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router'
import { answerPaperIds, useSearch } from '../api/hooks'
import { getAnswer, getInsights } from '../api/history'
import { pagePath, useCurrentSearch } from '../api/searchParams'
import { insightPapers } from '../charts/topicStats'
import { formatCitation, STYLE_LABELS, type CitationStyle } from '../citations/formats'
import { AiLabel } from '../components/AiLabel'
import { CitationList, CitedText } from '../components/CitedText'
import { Logo } from '../components/Logo'
import { NoSearchYet, SearchPicker } from '../components/SearchPicker'
import {
  DISCIPLINE_LABELS,
  formatFetched,
  primaryMetrics,
  SOURCE_LABELS,
  type Citation,
  type InsightItem,
  type SearchResult,
} from '../types'

const REPORT_PAPERS = 20
const STYLES: CitationStyle[] = ['apa', 'ieee', 'vancouver']

/** Print in light colours even when the app is in dark mode. */
function usePrintInLight() {
  useEffect(() => {
    let wasDark = false
    const before = () => {
      wasDark = document.documentElement.classList.contains('dark')
      document.documentElement.classList.remove('dark')
    }
    const after = () => {
      if (wasDark) document.documentElement.classList.add('dark')
    }
    window.addEventListener('beforeprint', before)
    window.addEventListener('afterprint', after)
    return () => {
      window.removeEventListener('beforeprint', before)
      window.removeEventListener('afterprint', after)
    }
  }, [])
}

function InsightList({ title, items, citations }: { title: string; items: InsightItem[]; citations: Citation[] }) {
  if (!items.length) return null
  return (
    <div className="mt-3 break-inside-avoid">
      <h3 className="text-sm font-semibold text-gray-900">{title}</h3>
      <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-gray-800">
        {items.map((item) => (
          <li key={item.title}>
            <strong>{item.title}.</strong> <CitedText text={item.text} citations={citations} />
          </li>
        ))}
      </ul>
    </div>
  )
}

function PaperRow({ r, n }: { r: SearchResult; n: number }) {
  const m = primaryMetrics(r.metrics)
  const authors = r.paper.authors.map((a) => a.name)
  return (
    <tr className="break-inside-avoid border-t border-gray-200 align-top">
      <td className="py-2 pr-2 text-gray-500">{n}</td>
      <td className="py-2 pr-3">
        <Link to={`/papers/${encodeURIComponent(r.paper.id)}`} className="font-medium text-gray-900 hover:underline">
          {r.paper.title}
        </Link>
        <div className="text-xs text-gray-600">
          {authors.slice(0, 3).join(', ')}
          {authors.length > 3 && ' et al.'}
          {r.paper.venue && <> · {r.paper.venue}</>}
        </div>
      </td>
      <td className="py-2 pr-3 whitespace-nowrap">{r.paper.year ?? 'n.d.'}</td>
      <td className="hidden py-2 pr-3 text-xs sm:table-cell print:table-cell">
        {r.paper.disciplines.map((d) => DISCIPLINE_LABELS[d]).join(', ') || 'Other'}
      </td>
      <td className="py-2 text-xs sm:whitespace-nowrap">
        {m && m.citation_count !== null ? (
          <>
            <span className="font-semibold">{m.citation_count}</span>
            <div className="text-gray-500">
              {SOURCE_LABELS[m.source]}, {new Date(m.fetched_at).toLocaleDateString()}
            </div>
          </>
        ) : (
          <span className="text-gray-500">Not reported</span>
        )}
      </td>
    </tr>
  )
}

/** A printable report of one search: AI answer, insights, top papers and references. */
export default function ReportPage() {
  usePrintInLight()
  const { search, fromHistory } = useCurrentSearch()
  const results = useSearch(search ?? { q: '' })
  const [style, setStyle] = useState<CitationStyle>('apa')
  const data = results.data
  const top = useMemo(() => (data ? data.results.slice(0, REPORT_PAPERS) : []), [data])
  const answer = data && search ? getAnswer(search.q, answerPaperIds(data.results)) : undefined
  const insights = data && search ? getInsights(search.q, insightPapers(data.results)) : undefined

  if (!search) {
    return <NoSearchYet title="Search report" intro="Turn a search into a report you can save as a PDF." />
  }

  const filters = [
    search.disciplines?.length ? `Fields: ${search.disciplines.map((d) => DISCIPLINE_LABELS[d]).join(', ')}` : 'All fields',
    search.year_from || search.year_to ? `Years: ${search.year_from ?? '…'} to ${search.year_to ?? '…'}` : null,
    search.open_access ? 'Open access only' : null,
    search.min_citations ? `At least ${search.min_citations} citations` : null,
  ].filter(Boolean)

  return (
    <section className="mx-auto max-w-4xl px-4 py-8 print:max-w-none print:p-0">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3 print:hidden">
        <SearchPicker page="/report" search={search} fromHistory={fromHistory} />
        <div className="flex flex-wrap items-center gap-3 text-sm">
          <label className="text-gray-600">
            References in{' '}
            <select
              value={style}
              onChange={(e) => setStyle(e.target.value as CitationStyle)}
              className="rounded-md border border-gray-300 bg-white px-2 py-1"
            >
              {STYLES.map((s) => (
                <option key={s} value={s}>
                  {STYLE_LABELS[s]}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            onClick={() => window.print()}
            disabled={!data}
            className="rounded-md bg-brand-600 px-4 py-2 font-medium text-white hover:bg-brand-700 disabled:opacity-50"
          >
            Save as PDF
          </button>
        </div>
      </div>
      <p className="-mt-4 mb-6 text-right text-xs text-gray-500 print:hidden">
        In the print window, choose “Save as PDF” as the destination.
      </p>

      <article aria-label="Search report" className="rounded-xl border border-gray-200 bg-white p-4 sm:p-8 [print-color-adjust:exact] print:border-0 print:p-0">
        <header className="flex items-start gap-4 border-b border-gray-200 pb-4">
          <Logo className="h-12 w-12 shrink-0" />
          <div>
            <p className="text-xs font-medium tracking-widest text-gray-500 uppercase">QuillVerge AI research report</p>
            <h1 className="mt-1 text-2xl font-semibold text-brand-900">{search.q}</h1>
            <p className="mt-1 text-xs text-gray-600">
              {filters.join(' · ')}
              {data && (
                <>
                  {' '}
                  · {data.total} papers found, top {top.length} listed · results saved{' '}
                  {formatFetched(new Date(results.dataUpdatedAt).toISOString())}
                </>
              )}
            </p>
            {data && (
              <p className="mt-1 text-xs text-gray-600">
                Sources:{' '}
                {data.sources
                  .map((s) => `${SOURCE_LABELS[s.source]} (${s.ok ? `${s.count} papers` : 'unavailable'})`)
                  .join(', ')}
              </p>
            )}
          </div>
        </header>

        {results.isPending && <p className="mt-6 text-gray-500">Loading the search…</p>}
        {results.isError && <p className="mt-6 text-red-700">The search failed: {results.error.message}</p>}

        {data && (
          <>
            <section className={`mt-6 break-inside-avoid ${answer ? '' : 'print:hidden'}`}>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-lg font-semibold text-gray-900">Answer</h2>
                {answer && <AiLabel model={answer.model} generatedAt={answer.generated_at} />}
              </div>
              {answer ? (
                <>
                  <div className="mt-2 space-y-2 text-sm leading-relaxed text-gray-800">
                    <CitedText text={answer.text} citations={answer.citations} />
                  </div>
                  <div className="mt-2">
                    <CitationList citations={answer.citations} />
                  </div>
                </>
              ) : (
                <p className="mt-2 text-sm text-gray-500">
                  No AI answer saved for this search yet.{' '}
                  <Link to={pagePath('/results', search)} className="text-brand-700 underline print:hidden">
                    Open the results
                  </Link>{' '}
                  to make one, then come back.
                </p>
              )}
            </section>

            <section className={`mt-6 ${insights ? '' : 'print:hidden'}`}>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-lg font-semibold text-gray-900">Cross-field insights</h2>
                {insights && <AiLabel model={insights.model} generatedAt={insights.generated_at} />}
              </div>
              {insights ? (
                <>
                  <InsightList title="Connections" items={insights.connections} citations={insights.citations} />
                  <InsightList title="Transferable methods" items={insights.methods} citations={insights.citations} />
                  <InsightList title="Research gaps" items={insights.gaps} citations={insights.citations} />
                  <div className="mt-2">
                    <CitationList citations={insights.citations} />
                  </div>
                </>
              ) : (
                <p className="mt-2 text-sm text-gray-500">
                  No insights saved for this search yet.{' '}
                  <Link to={pagePath('/insights', search)} className="text-brand-700 underline print:hidden">
                    Open Insights
                  </Link>{' '}
                  to make them, then come back.
                </p>
              )}
            </section>

            <section className="mt-6">
              <h2 className="text-lg font-semibold text-gray-900">Top {top.length} papers</h2>
              <p className="text-xs text-gray-500">
                Ranked by relevance. Citation counts as reported by the named source on the date shown.
              </p>
              <div className="overflow-x-auto print:overflow-visible">
              <table className="mt-2 w-full text-left text-sm">
                <thead className="text-xs text-gray-500">
                  <tr>
                    <th className="py-1 pr-2 font-medium">#</th>
                    <th className="py-1 pr-3 font-medium">Paper</th>
                    <th className="py-1 pr-3 font-medium">Year</th>
                    <th className="hidden py-1 pr-3 font-medium sm:table-cell print:table-cell">Fields</th>
                    <th className="py-1 font-medium">Citations</th>
                  </tr>
                </thead>
                <tbody>
                  {top.map((r, i) => (
                    <PaperRow key={r.paper.id} r={r} n={i + 1} />
                  ))}
                </tbody>
              </table>
              </div>
            </section>

            <section className="mt-6">
              <h2 className="text-lg font-semibold text-gray-900">References ({STYLE_LABELS[style]})</h2>
              <ol className="mt-2 list-decimal space-y-1 pl-6 text-xs [overflow-wrap:anywhere] text-gray-800">
                {top.map((r) => (
                  <li key={r.paper.id} className="break-inside-avoid">
                    {formatCitation(r.paper, style).replace(/^\[\d+\]\s*/, '')}
                  </li>
                ))}
              </ol>
            </section>

            <footer className="mt-8 border-t border-gray-200 pt-3 text-xs text-gray-500">
              Made with QuillVerge AI on {new Date(results.dataUpdatedAt).toLocaleDateString()}. Sections marked
              AI-generated were written by AI from the papers' abstracts only; check the papers before relying on them.
            </footer>
          </>
        )}
      </article>
    </section>
  )
}
