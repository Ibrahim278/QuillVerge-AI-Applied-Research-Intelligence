import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { createShare, type SearchParams } from '../api/client'
import { getAnswer } from '../api/history'
import { pagePath } from '../api/searchParams'

interface Props {
  search: SearchParams
  /** The papers the AI answer reads; the answer is shared too when this browser has it. */
  answerPaperIds: string[]
}

/** Make a link that opens this search, with its results and AI answer, exactly as shown here. */
export function ShareButton({ search, answerPaperIds }: Props) {
  const [copied, setCopied] = useState(false)
  const linkFor = (id: string) => `${window.location.origin}${pagePath('/results', search)}&s=${encodeURIComponent(id)}`
  const share = useMutation({
    mutationFn: () => createShare(search, getAnswer(search.q, answerPaperIds) ? answerPaperIds : []),
    onSuccess: async (shared) => {
      try {
        await navigator.clipboard.writeText(linkFor(shared.id))
        setCopied(true)
      } catch {
        setCopied(false) // the link is still shown to copy by hand
      }
    },
  })
  const url = share.data ? linkFor(share.data.id) : null

  return (
    <div className="flex flex-wrap items-center gap-2 text-sm">
      <button
        type="button"
        onClick={() => share.mutate()}
        disabled={share.isPending}
        className="rounded-md border border-gray-300 bg-white px-3 py-1 text-gray-700 hover:bg-gray-50 disabled:opacity-50"
      >
        {share.isPending ? 'Making link…' : 'Share'}
      </button>
      {url && (
        <>
          <input
            readOnly
            aria-label="Share link"
            value={url}
            onFocus={(e) => e.currentTarget.select()}
            className="w-64 max-w-full rounded-md border border-gray-300 bg-gray-50 px-2 py-1 text-xs text-gray-700"
          />
          <span className="text-xs text-gray-500">{copied ? 'Link copied.' : 'Copy this link.'}</span>
        </>
      )}
      {share.isError && <span className="text-xs text-red-700">{share.error.message}</span>}
    </div>
  )
}
