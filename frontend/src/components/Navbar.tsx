import { useEffect, useRef, useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import BoltIcon from './BoltIcon'

interface NavItem {
  to: string
  label: string
}

interface Props {
  items: NavItem[]
}

const ROLE_LABEL: Record<string, string> = {
  consumer: 'EV Driver',
  provider: 'Provider',
  operator: 'Operator',
}

export default function Navbar({ items }: Props) {
  const { role, signOut, full_name, email } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const dropRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (dropRef.current && !dropRef.current.contains(e.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  const handleSignOut = () => {
    // Navigate first, then clear state — avoids blank page flash
    // that occurs when ProtectedRoute re-renders with isAuthenticated=false
    // before the navigation settles (especially with Google auth).
    navigate('/login', { replace: true })
    // Defer state clear by one tick so the route transition initiates first
    setTimeout(() => signOut(), 0)
  }

  const displayName = full_name ?? email ?? (ROLE_LABEL[role ?? ''] ?? 'Account')
  const initials = full_name
    ? full_name
        .split(' ')
        .filter(Boolean)
        .map((p) => p[0])
        .join('')
        .slice(0, 2)
        .toUpperCase()
    : (email?.[0] ?? role?.[0] ?? 'U').toUpperCase()

  return (
    <nav className="navbar">
      <NavLink to={`/${role}`} className="navbar-brand">
        <div className="brand-bolt">
          <BoltIcon />
        </div>
        saasPlug
      </NavLink>

      <div className="navbar-nav">
        {items.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === `/${role}`}
            className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}
          >
            {item.label}
          </NavLink>
        ))}
      </div>

      <div className="navbar-end">
        <div className="profile-wrap" ref={dropRef}>
          <button className="profile-btn" onClick={() => setOpen((v) => !v)}>
            <div className="profile-avatar">{initials}</div>
            <span className="profile-btn-name">{displayName.split(' ')[0]}</span>
            <svg
              width="12"
              height="12"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.5"
              style={{ transform: open ? 'rotate(180deg)' : 'none', transition: 'transform 0.15s', flexShrink: 0 }}
            >
              <path d="m6 9 6 6 6-6" />
            </svg>
          </button>

          {open && (
            <div className="profile-dropdown">
              <div className="profile-dropdown-header">
                <div className="profile-dropdown-avatar">{initials}</div>
                <div style={{ minWidth: 0 }}>
                  <div className="profile-dropdown-name">{full_name ?? email ?? 'Account'}</div>
                  {email && <div className="profile-dropdown-email">{email}</div>}
                  <div className="profile-dropdown-role-chip">{ROLE_LABEL[role ?? ''] ?? role}</div>
                </div>
              </div>
              <div className="profile-dropdown-divider" />
              <button
                className="profile-dropdown-item profile-dropdown-item--danger"
                onClick={handleSignOut}
              >
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" />
                </svg>
                Sign out
              </button>
            </div>
          )}
        </div>
      </div>
    </nav>
  )
}
