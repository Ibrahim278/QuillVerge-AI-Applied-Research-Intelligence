import { useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router'
import { ApiStatus } from '../components/ApiStatus'
import { ChatWidget } from '../components/ChatWidget'
import { Logo } from '../components/Logo'
import { ThemeToggle } from '../components/ThemeToggle'

const NAV = [
  { to: '/search', label: 'Search' },
  { to: '/results', label: 'Results' },
  { to: '/assistant', label: 'Assistant' },
  { to: '/history', label: 'History' },
  { to: '/library', label: 'Library' },
  { to: '/compare', label: 'Compare' },
  { to: '/insights', label: 'Insights' },
  { to: '/analytics', label: 'Analytics' },
  { to: '/network', label: 'Network' },
  { to: '/about', label: 'About' },
]

const linkClass = ({ isActive }: { isActive: boolean }) =>
  isActive ? 'font-medium text-brand-300' : 'text-slate-300 hover:text-white'

export function AppLayout() {
  const { pathname } = useLocation()
  // The phone menu stays open only on the page where it was opened, so it closes after navigating.
  const [menuOpenAt, setMenuOpenAt] = useState<string | null>(null)
  const menuOpen = menuOpenAt === pathname

  return (
    <div className="flex min-h-screen flex-col bg-gray-50 text-gray-900 print:bg-white">
      <header className="border-b border-brand-accent/40 bg-brand-900 print:hidden">
        <nav className="mx-auto flex max-w-6xl items-center gap-4 px-4 py-3 sm:gap-6">
          <NavLink to="/" className="flex shrink-0 items-center gap-2 font-semibold whitespace-nowrap text-white">
            <Logo className="h-8 w-8" />
            <span>QuillVerge AI</span>
          </NavLink>
          <ul className="hidden min-w-0 gap-4 overflow-x-auto text-sm whitespace-nowrap md:flex">
            {NAV.map(({ to, label }) => (
              <li key={to}>
                <NavLink to={to} className={linkClass}>
                  {label}
                </NavLink>
              </li>
            ))}
          </ul>
          <div className="ml-auto flex shrink-0 items-center gap-3">
            <div className="hidden md:block">
              <ApiStatus />
            </div>
            <ThemeToggle />
            <button
              type="button"
              onClick={() => setMenuOpenAt(menuOpen ? null : pathname)}
              aria-expanded={menuOpen}
              aria-controls="phone-menu"
              aria-label={menuOpen ? 'Close menu' : 'Open menu'}
              className="rounded-md p-1.5 text-slate-200 hover:bg-white/10 hover:text-white md:hidden"
            >
              <svg viewBox="0 0 24 24" className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                {menuOpen ? (
                  <path d="M6 6l12 12M18 6L6 18" strokeLinecap="round" />
                ) : (
                  <path d="M4 7h16M4 12h16M4 17h16" strokeLinecap="round" />
                )}
              </svg>
            </button>
          </div>
        </nav>
        {menuOpen && (
          <ul id="phone-menu" className="grid grid-cols-2 gap-1 border-t border-white/10 px-4 py-3 text-base md:hidden">
            {NAV.map(({ to, label }) => (
              <li key={to}>
                <NavLink to={to} className={(s) => `block rounded-md px-2 py-2 ${linkClass(s)}`}>
                  {label}
                </NavLink>
              </li>
            ))}
          </ul>
        )}
      </header>
      <main className="w-full flex-1">
        <Outlet />
      </main>
      <footer className="border-t border-gray-200 px-4 pt-4 pb-20 text-center text-xs text-gray-500 sm:pb-4 print:hidden">
        QuillVerge AI: Applied Research Intelligence. Where research fields converge.
      </footer>
      <ChatWidget />
    </div>
  )
}
