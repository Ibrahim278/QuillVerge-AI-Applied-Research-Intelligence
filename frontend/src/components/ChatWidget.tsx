import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react'
import { Link, useLocation } from 'react-router'
import { useMutation } from '@tanstack/react-query'
import { postHelp } from '../api/client'
import { getEntry } from '../api/history'
import { pagePath, useCurrentSearch } from '../api/searchParams'
import { insightPapers } from '../charts/topicStats'
import type { HelpReply } from '../types'
import { AiLabel } from './AiLabel'
import { CitationList, CitedText } from './CitedText'

const MAX_PAPERS = 8
/** Pages that show a search, so a link keeps the current one. */
const SEARCH_PAGES = new Set(['/results', '/insights', '/analytics', '/network', '/report'])

interface Turn {
  role: 'user' | 'assistant'
  content: string
  reply?: HelpReply
}

/**
 * The chatbot on every page. It explains how to use QuillVerge and answers questions
 * about the top papers of the current search (only from those papers, with citations).
 * It reads the search from history, so opening it never starts a new search.
 */
export function ChatWidget() {
  const [open, setOpen] = useState(false)
  const [turns, setTurns] = useState<Turn[]>([])
  const [draft, setDraft] = useState('')
  const location = useLocation()
  const { search } = useCurrentSearch()
  const bottom = useRef<HTMLDivElement>(null)
  const input = useRef<HTMLInputElement>(null)

  const paperIds = useMemo(() => {
    const entry = search ? getEntry(search) : undefined
    return entry ? insightPapers(entry.response.results, MAX_PAPERS) : []
  }, [search])

  const send = useMutation({
    mutationFn: (history: Turn[]) =>
      postHelp(
        history.map(({ role, content }) => ({ role, content })),
        { page: location.pathname, search: search?.q, paperIds },
      ),
    onSuccess: (reply) => setTurns((t) => [...t, { role: 'assistant', content: reply.text, reply }]),
  })

  useEffect(() => {
    bottom.current?.scrollIntoView?.({ block: 'end' })
  }, [turns, send.isPending])
  useEffect(() => {
    if (open) input.current?.focus()
  }, [open])

  const ask = (text: string) => {
    const q = text.trim()
    if (!q || send.isPending) return
    const next = [...turns, { role: 'user' as const, content: q }]
    setTurns(next)
    setDraft('')
    send.mutate(next)
  }
  const submit = (e: FormEvent) => {
    e.preventDefault()
    ask(draft)
  }

  const starters = [
    'Who are you?',
    'What can you do?',
    'How do I compare papers?',
    ...(paperIds.length ? ['What do the top papers of my search find?'] : []),
  ]

  return (
    <div className="print:hidden">
      {open && (
        <section
          aria-label="QuillVerge chatbot"
          onKeyDown={(e) => e.key === 'Escape' && setOpen(false)}
          className="fixed right-4 bottom-20 z-40 flex h-[min(34rem,75vh)] w-[min(24rem,calc(100vw-2rem))] flex-col rounded-2xl border border-gray-200 bg-white shadow-2xl"
        >
          <header className="flex items-start justify-between gap-2 border-b border-gray-100 px-4 py-3">
            <div>
              <h2 className="font-semibold text-brand-900">QuillVerge AI</h2>
              <p className="mt-0.5 text-xs text-gray-500">
                {search ? (
                  <>
                    Ask how I work, or about “{search.q}” ({paperIds.length} papers)
                  </>
                ) : (
                  'Ask how I work. Run a search to ask about papers.'
                )}
              </p>
            </div>
            <div className="flex shrink-0 items-center gap-1">
              {turns.length > 0 && (
                <button
                  type="button"
                  onClick={() => {
                    setTurns([])
                    send.reset()
                  }}
                  disabled={send.isPending}
                  className="rounded px-2 py-1 text-xs text-gray-600 hover:bg-gray-100 hover:text-gray-900 disabled:opacity-50"
                >
                  Clear chat
                </button>
              )}
              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label="Close chatbot"
                className="rounded p-1 text-gray-500 hover:bg-gray-100 hover:text-gray-900"
              >
                ✕
              </button>
            </div>
          </header>
          <ol aria-label="Chatbot conversation" className="flex-1 space-y-3 overflow-y-auto p-4 text-sm">
            {turns.length === 0 && (
              <li className="text-gray-600">
                <p>
                  Hi, I am QuillVerge AI, your research assistant. Ask me how I work, or ask about the papers from your
                  current search. How can I help you?
                </p>
                <div className="mt-3 flex flex-col items-start gap-2">
                  {starters.map((s) => (
                    <button
                      key={s}
                      type="button"
                      onClick={() => ask(s)}
                      className="rounded-full border border-gray-300 px-3 py-1 text-left text-gray-700 hover:bg-gray-50"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </li>
            )}
            {turns.map((t, i) =>
              t.role === 'user' ? (
                <li key={i} className="ml-auto max-w-[85%] rounded-2xl bg-brand-600 px-3 py-2 text-white">
                  {t.content}
                </li>
              ) : (
                <li key={i} className="max-w-[95%] rounded-2xl border border-violet-200 bg-violet-50/40 px-3 py-2">
                  <div className="space-y-2 leading-relaxed text-gray-800">
                    <CitedText text={t.content} citations={t.reply?.citations ?? []} />
                  </div>
                  {t.reply && (t.reply.links.length > 0 || t.reply.search) && (
                    <div className="mt-2 flex flex-wrap gap-2">
                      {t.reply.links.map((l) => (
                        <Link
                          key={l.path}
                          to={search && SEARCH_PAGES.has(l.path) ? pagePath(l.path, search) : l.path}
                          className="rounded-full bg-brand-50 px-2.5 py-0.5 text-xs font-medium text-brand-700 hover:underline"
                        >
                          Open {l.label}
                        </Link>
                      ))}
                      {t.reply.search && (
                        <Link
                          to={pagePath('/results', { q: t.reply.search })}
                          className="rounded-full bg-brand-50 px-2.5 py-0.5 text-xs font-medium text-brand-700 hover:underline"
                        >
                          Search “{t.reply.search}”
                        </Link>
                      )}
                    </div>
                  )}
                  {t.reply && t.reply.citations.length > 0 && (
                    <div className="mt-2 border-t border-violet-200 pt-2">
                      <CitationList citations={t.reply.citations} />
                    </div>
                  )}
                  {t.reply && (
                    <div className="mt-2">
                      <AiLabel />
                    </div>
                  )}
                </li>
              ),
            )}
            {send.isPending && <li className="text-gray-500">Thinking…</li>}
            {send.isError && (
              <li className="text-red-700">
                {send.error.message}{' '}
                <button type="button" onClick={() => send.mutate(turns)} className="underline">
                  Try again
                </button>
              </li>
            )}
            <div ref={bottom} />
          </ol>
          <form onSubmit={submit} className="flex gap-2 border-t border-gray-100 p-3">
            <input
              ref={input}
              aria-label="Message the chatbot"
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              maxLength={1000}
              placeholder="Ask a question"
              className="min-w-0 flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm"
            />
            <button
              type="submit"
              disabled={send.isPending || !draft.trim()}
              className="rounded-md bg-brand-600 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
            >
              Send
            </button>
          </form>
        </section>
      )}
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
        aria-label={open ? 'Close chatbot' : 'Open chatbot'}
        className="fixed right-4 bottom-4 z-40 flex items-center gap-2 rounded-full bg-brand-600 px-4 py-3 text-sm font-medium text-white shadow-lg hover:bg-brand-700"
      >
        <svg
          viewBox="0 0 24 24"
          className="h-5 w-5"
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          aria-hidden="true"
        >
          <path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z" strokeLinejoin="round" />
        </svg>
        <span className="hidden sm:inline">{open ? 'Close' : 'Ask QuillVerge'}</span>
      </button>
    </div>
  )
}
