import { useEffect, useState } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Navbar from '../../components/Navbar'
import DateInput from '../../components/DateInput'
import { gateway, type AnalyticsReservation, type HealthResponse } from '../../api/gateway'
import { useAuth } from '../../auth/AuthContext'

const NAV = [
  { to: '/operator', label: 'Dashboard' },
  { to: '/operator/analytics', label: 'Analytics' },
  { to: '/operator/health', label: 'System Health' },
]

function toLocalISO(d: Date) {
  const p = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`
}

function monthRange() {
  const now = new Date()
  const start = new Date(now.getFullYear(), now.getMonth(), 1)
  return { from: toLocalISO(start), to: toLocalISO(now) }
}

function statusClass(s: string) {
  if (s === 'ok' || s === 'UP') return 'ok'
  if (s === 'degraded') return 'degraded'
  if (s === 'down' || s === 'DOWN') return 'down'
  return 'unknown'
}

function statusColor(s: string) {
  if (s === 'confirmed') return 'var(--success)'
  if (s === 'failed' || s === 'cancelled') return 'var(--danger)'
  return 'var(--text-3)'
}

function DashboardPage() {
  const { token } = useAuth()
  const [stationCount, setStationCount] = useState<number | null>(null)
  const [availableCount, setAvailableCount] = useState<number | null>(null)
  const [resCount, setResCount] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    gateway.getPoints()
      .then((pts) => {
        setStationCount(pts.length)
        setAvailableCount(pts.filter((p) => p.status === 'available').length)
      })
      .catch(() => {})
    if (token) {
      const { from, to } = monthRange()
      gateway.getOperatorDashboard({ from, to }, token)
        .then((data) => setResCount(data.reservations.count))
        .catch(() => {})
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [token])

  const Val = ({ v, color }: { v: number | null; color?: string }) =>
    loading ? (
      <span className="spinner" style={{ width: 20, height: 20, borderWidth: 2, borderTopColor: 'var(--accent)' }} />
    ) : (
      <span style={color ? { color } : undefined}>{v ?? 0}</span>
    )

  const availPct = stationCount && stationCount > 0 && availableCount != null
    ? Math.round((availableCount / stationCount) * 100) : null

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '48px 24px 32px' }}>
      <div style={{ textAlign: 'center', marginBottom: 48 }}>
        <div style={{
          width: 72, height: 72, borderRadius: '50%',
          background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          margin: '0 auto 20px',
          boxShadow: '0 4px 24px rgba(99,102,241,0.3)',
        }}>
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="10" />
            <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" />
            <path d="M2 12h20" />
          </svg>
        </div>
        <h1 style={{ fontSize: 28, fontWeight: 700, color: 'var(--text)', margin: '0 0 8px' }}>saasPlug Admin</h1>
        <p style={{ fontSize: 16, color: 'var(--text-3)', margin: 0 }}>Global platform overview.</p>
      </div>

      <div style={{ display: 'flex', gap: 20, marginBottom: 48, flexWrap: 'wrap', justifyContent: 'center' }}>
        <div className="stat-card" style={{ minWidth: 160, textAlign: 'center' }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8" style={{ marginBottom: 10 }}>
            <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7Z" />
            <circle cx="12" cy="9" r="2.5" />
          </svg>
          <div className="stat-label">Total Stations</div>
          <div className="stat-value" style={{ fontSize: 32 }}><Val v={stationCount} /></div>
        </div>
        <div className="stat-card" style={{ minWidth: 160, textAlign: 'center' }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#16a34a" strokeWidth="1.8" style={{ marginBottom: 10 }}>
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" /><path d="M22 4 12 14.01l-3-3" />
          </svg>
          <div className="stat-label">Available Now</div>
          <div className="stat-value" style={{ fontSize: 32, color: '#16a34a' }}><Val v={availableCount} /></div>
          {availPct != null && <div className="stat-trend up">{availPct}% of network</div>}
        </div>
        <div className="stat-card" style={{ minWidth: 160, textAlign: 'center' }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#6366f1" strokeWidth="1.8" style={{ marginBottom: 10 }}>
            <rect x="3" y="4" width="18" height="18" rx="2" /><path d="M16 2v4M8 2v4M3 10h18" />
          </svg>
          <div className="stat-label">Reservations (MTD)</div>
          <div className="stat-value" style={{ fontSize: 32, color: '#6366f1' }}><Val v={resCount} /></div>
        </div>
      </div>

      <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', justifyContent: 'center', width: '100%', maxWidth: 520 }}>
        <a href="/operator/analytics" className="action-card" style={{ flex: '1 1 200px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, padding: '24px 20px' }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8">
            <path d="M3 3v18h18" /><path d="m19 9-5 5-4-4-3 3" />
          </svg>
          <div className="action-card-label">Global Analytics</div>
          <div className="action-card-desc">System-wide stats, filter by provider or period</div>
        </a>
        <a href="/operator/health" className="action-card" style={{ flex: '1 1 200px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, padding: '24px 20px' }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8">
            <path d="M22 12h-4l-3 9L9 3l-3 9H2" />
          </svg>
          <div className="action-card-label">System Health</div>
          <div className="action-card-desc">Live status of all platform services</div>
        </a>
      </div>
    </div>
  )
}

const PROVIDERS = [
  { id: 1, name: 'bluePlug' },
  { id: 2, name: 'redPlug' },
  { id: 3, name: 'greenPlug' },
]

function AnalyticsPage() {
  const { token } = useAuth()
  const [reservations, setReservations] = useState<AnalyticsReservation[]>([])
  const [count, setCount] = useState(0)
  const [clickCount, setClickCount] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [{ from, to }, setRange] = useState(monthRange)
  const [providerFilter, setProviderFilter] = useState<string>('')

  useEffect(() => {
    if (!token) return
    setLoading(true)
    setError(null)
    const params: { from: string; to: string; provider_id?: number } = { from, to }
    if (providerFilter) params.provider_id = Number(providerFilter)
    gateway.getOperatorDashboard(params, token)
      .then((data) => {
        setCount(data.reservations.count)
        setClickCount(data.clicks.count)
        setReservations(data.reservations.items ?? [])
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Failed to load analytics.'))
      .finally(() => setLoading(false))
  }, [token, from, to, providerFilter])

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Global Analytics</h1>
        <p className="page-subtitle">Platform-wide usage data. Filter by provider or period.</p>
      </div>

      <div className="analytics-date-row">
        <div className="form-group" style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
          <label className="form-label" style={{ whiteSpace: 'nowrap', marginBottom: 0 }}>Provider</label>
          <select className="form-input" style={{ width: 160 }} value={providerFilter} onChange={(e) => setProviderFilter(e.target.value)}>
            <option value="">All providers</option>
            {PROVIDERS.map((p) => (
              <option key={p.id} value={String(p.id)}>{p.name}</option>
            ))}
          </select>
        </div>
        <div className="form-group" style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
          <label className="form-label" style={{ whiteSpace: 'nowrap', marginBottom: 0 }}>From</label>
          <DateInput className="form-input" style={{ width: 140 }} value={from.slice(0, 10)} onChange={(iso) => setRange((r) => ({ ...r, from: iso }))} />
        </div>
        <div className="form-group" style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
          <label className="form-label" style={{ whiteSpace: 'nowrap', marginBottom: 0 }}>To</label>
          <DateInput className="form-input" style={{ width: 140 }} value={to.slice(0, 10)} onChange={(iso) => setRange((r) => ({ ...r, to: iso }))} />
        </div>
      </div>

      <div className="stats-grid" style={{ marginTop: 16, marginBottom: 24 }}>
        <div className="stat-card">
          <div className="stat-label">Reservations</div>
          <div className="stat-value">{loading ? <span className="spinner" style={{ width: 20, height: 20, borderTopColor: 'var(--accent)' }} /> : count}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Station Views</div>
          <div className="stat-value">{loading ? <span className="spinner" style={{ width: 20, height: 20, borderTopColor: 'var(--accent)' }} /> : clickCount}</div>
        </div>
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

      <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
        <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border)' }}>
          <div className="card-title">All Reservations</div>
        </div>
        {loading ? (
          <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}>
            <span className="spinner" style={{ width: 24, height: 24, borderTopColor: 'var(--accent)' }} />
          </div>
        ) : reservations.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-title">No reservations in this period</div>
          </div>
        ) : (
          <table className="points-table" style={{ margin: 0 }}>
            <thead>
              <tr>
                <th>ID</th>
                <th>Provider</th>
                <th>Station</th>
                <th>Start</th>
                <th>End</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {reservations.map((r) => (
                <tr key={r.reservation_id}>
                  <td style={{ color: 'var(--text-3)', fontFamily: 'monospace' }}>#{r.reservation_id}</td>
                  <td>{PROVIDERS.find((p) => p.id === r.provider_id)?.name ?? `#${r.provider_id}`}</td>
                  <td>Station #{r.point_id}</td>
                  <td>{new Date(r.reservation_start_time).toLocaleString('en-GB')}</td>
                  <td>{new Date(r.reservation_end_time).toLocaleString('en-GB')}</td>
                  <td><span style={{ color: statusColor(r.status), fontWeight: 500, textTransform: 'capitalize' }}>{r.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}

function HealthPage() {
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    gateway.getHealth()
      .then(setHealth)
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'Failed to load health.')
      })
      .finally(() => setLoading(false))
  }, [])

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">System Health</h1>
        <p className="page-subtitle">Live status of all platform services.</p>
      </div>

      {loading && (
        <div style={{ textAlign: 'center', padding: 32 }}>
          <span className="spinner" style={{ borderTopColor: 'var(--accent)' }} />
        </div>
      )}

      {error && <div className="alert alert-danger">{error}</div>}

      {health && (
        <div className="card">
          <div className="health-grid">
            {Object.entries(health).map(([service, status]) => (
              <div key={service} className="health-item">
                <div className="health-service">{service.replace(/_/g, ' ')}</div>
                <div className={`health-status ${statusClass(status as string)}`}>
                  {status as string}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default function OperatorDashboard() {
  return (
    <div className="app-layout">
      <Navbar items={NAV} />
      <main className="app-main">
        <Routes>
          <Route index element={<DashboardPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="health" element={<HealthPage />} />
          <Route path="*" element={<Navigate to="/operator" replace />} />
        </Routes>
      </main>
    </div>
  )
}
