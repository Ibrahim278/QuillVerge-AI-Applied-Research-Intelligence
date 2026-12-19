import { NavLink, Outlet } from 'react-router'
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

export function AppLayout() {
  return (
    <div className="flex min-h-screen flex-col bg-gray-50 text-gray-900 print:bg-white">
      <header className="border-b border-brand-accent/40 bg-brand-900 print:hidden">
        <nav className="mx-auto flex max-w-6xl items-center gap-4 px-4 py-3 sm:gap-6">
          <NavLink to="/" className="flex shrink-0 items-center gap-2 font-semibold whitespace-nowrap text-white">
            <Logo className="h-8 w-8" />
            <span className="hidden sm:inline">QuillVerge AI</span>
          </NavLink>
          <ul className="flex min-w-0 gap-4 overflow-x-auto text-sm whitespace-nowrap">
            {NAV.map(({ to, label }) => (
              <li key={to}>
                <NavLink
                  to={to}
                  className={({ isActive }) =>
                    isActive ? 'font-medium text-brand-300' : 'text-slate-300 hover:text-white'
                  }
                >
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
          </div>
        </nav>
      </header>
      <main className="w-full flex-1">
        <Outlet />
      </main>
      <footer className="border-t border-gray-200 py-4 text-center text-xs text-gray-500 print:hidden">
        QuillVerge AI: Applied Research Intelligence. Where research fields converge.
      </footer>
      <ChatWidget />
    </div>
  )
}
