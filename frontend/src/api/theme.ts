// Light or dark theme, kept in this browser. index.html applies it before the first paint.

import { useEffect, useState } from 'react'

export type Theme = 'light' | 'dark'
const STORAGE_KEY = 'quillverge.theme'

function initialTheme(): Theme {
  try {
    const saved = globalThis.localStorage?.getItem(STORAGE_KEY)
    if (saved === 'light' || saved === 'dark') return saved
  } catch {
    // storage blocked
  }
  return globalThis.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

export function useTheme(): [Theme, (t: Theme) => void] {
  const [theme, setTheme] = useState<Theme>(initialTheme)
  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
  }, [theme])
  const choose = (t: Theme) => {
    setTheme(t)
    try {
      globalThis.localStorage?.setItem(STORAGE_KEY, t)
    } catch {
      // storage blocked: the choice lasts until the page closes
    }
  }
  return [theme, choose]
}
