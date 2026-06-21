import { useEffect, useRef, useState } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Navbar from '../../components/Navbar'
import DateInput from '../../components/DateInput'
import { gateway, type AnalyticsReservation, type AnalyticsBilling } from '../../api/gateway'
import { useAuth } from '../../auth/AuthContext'

const NAV = [
  { to: '/provider', label: 'Dashboard' },
  { to: '/provider/analytics', label: 'Analytics' },
  { to: '/provider/invoices', label: 'Invoices' },
  { to: '/provider/integrations', label: 'Integrations' },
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

const PROVIDER_ID_MAP: Record<string, number> = { bluePlug: 1, redPlug: 2, greenPlug: 3 }

function DashboardPage() {
  const { token, full_name } = useAuth()
  const [resCount, setResCount] = useState<number | null>(null)
  const [clickCount, setClickCount] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!token) return
    const { from, to } = monthRange()
    const autoId = full_name ? PROVIDER_ID_MAP[full_name] : undefined
    const storedId = localStorage.getItem('ev_provider_id')
    const pid = autoId ?? (storedId ? Number(storedId) : undefined)
    const params: { from: string; to: string; provider_id?: number } = { from, to }
    if (pid) params.provider_id = pid
    gateway.getProviderAnalytics(params, token)
      .then((data) => {
        setResCount(data.reservations.count)
        setClickCount(data.clicks.count)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [token])

  const Val = ({ v }: { v: number | null }) =>
    loading ? (
      <span className="spinner" style={{ width: 20, height: 20, borderWidth: 2, borderTopColor: 'var(--accent)' }} />
    ) : (
      <>{v ?? 0}</>
    )

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '48px 24px 32px' }}>
      <div style={{ textAlign: 'center', marginBottom: 48 }}>
        <div style={{
          width: 72, height: 72, borderRadius: '50%',
          background: 'linear-gradient(135deg, var(--accent) 0%, #0ea5e9 100%)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          margin: '0 auto 20px',
          boxShadow: '0 4px 24px rgba(20,184,166,0.3)',
        }}>
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="3" width="18" height="18" rx="2" />
            <path d="M3 9h18M9 21V9" />
          </svg>
        </div>
        <h1 style={{ fontSize: 28, fontWeight: 700, color: 'var(--text)', margin: '0 0 8px' }}>
          {full_name ? `Welcome, ${full_name}` : 'Provider Dashboard'}
        </h1>
        <p style={{ fontSize: 16, color: 'var(--text-3)', margin: 0 }}>Your charging network performance this month.</p>
      </div>

      <div style={{ display: 'flex', gap: 20, marginBottom: 48, flexWrap: 'wrap', justifyContent: 'center' }}>
        <div className="stat-card" style={{ minWidth: 160, textAlign: 'center' }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8" style={{ marginBottom: 10 }}>
            <rect x="3" y="4" width="18" height="18" rx="2" /><path d="M16 2v4M8 2v4M3 10h18" />
            <path d="M8 14h.01M12 14h.01M16 14h.01" strokeWidth="2.5" strokeLinecap="round" />
          </svg>
          <div className="stat-label">Reservations (MTD)</div>
          <div className="stat-value" style={{ fontSize: 32 }}><Val v={resCount} /></div>
        </div>
        <div className="stat-card" style={{ minWidth: 160, textAlign: 'center' }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#0ea5e9" strokeWidth="1.8" style={{ marginBottom: 10 }}>
            <circle cx="11" cy="11" r="8" /><path d="m21 21-4.35-4.35" />
          </svg>
          <div className="stat-label">Station Views (MTD)</div>
          <div className="stat-value" style={{ fontSize: 32, color: '#0ea5e9' }}><Val v={clickCount} /></div>
        </div>
      </div>

      <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', justifyContent: 'center', width: '100%', maxWidth: 600 }}>
        <a href="/provider/analytics" className="action-card" style={{ flex: '1 1 160px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, padding: '24px 20px' }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8">
            <path d="M3 3v18h18" /><path d="m19 9-5 5-4-4-3 3" />
          </svg>
          <div className="action-card-label">Analytics</div>
          <div className="action-card-desc">Reservations and usage for your stations</div>
        </a>
        <a href="/provider/invoices" className="action-card" style={{ flex: '1 1 160px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, padding: '24px 20px' }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8" />
          </svg>
          <div className="action-card-label">Invoices</div>
          <div className="action-card-desc">Billing and invoice history</div>
        </a>
        <a href="/provider/integrations" className="action-card" style={{ flex: '1 1 160px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, padding: '24px 20px' }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8">
            <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71" />
            <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71" />
          </svg>
          <div className="action-card-label">Integrations</div>
          <div className="action-card-desc">Connect your charging station API</div>
        </a>
      </div>
    </div>
  )
}

function statusColor(s: string) {
  if (s === 'confirmed') return 'var(--success)'
  if (s === 'failed' || s === 'cancelled') return 'var(--danger)'
  return 'var(--text-3)'
}

function AnalyticsPage() {
  const { token, full_name } = useAuth()
  const [reservations, setReservations] = useState<AnalyticsReservation[]>([])
  const [count, setCount] = useState(0)
  const [clickCount, setClickCount] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [{ from, to }, setRange] = useState(monthRange)

  const autoId = full_name ? PROVIDER_ID_MAP[full_name] : undefined
  const storedId = localStorage.getItem('ev_provider_id')
  const pid = autoId ?? (storedId ? Number(storedId) : undefined)

  useEffect(() => {
    if (!token) return
    setLoading(true)
    setError(null)
    const params: { from: string; to: string; provider_id?: number } = { from, to }
    if (pid) params.provider_id = pid
    gateway.getProviderAnalytics(params, token)
      .then((data) => {
        setReservations(data.reservations.items ?? [])
        setCount(data.reservations.count)
        setClickCount(data.clicks.count)
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'Failed to load analytics.')
      })
      .finally(() => setLoading(false))
  }, [token, from, to, pid])

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Analytics</h1>
        <p className="page-subtitle">Reservations and usage data for your stations.</p>
      </div>

      <div className="analytics-date-row">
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
          <div className="card-title">Reservations</div>
        </div>
        {loading ? (
          <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}>
            <span className="spinner" style={{ width: 24, height: 24, borderTopColor: 'var(--accent)' }} />
          </div>
        ) : reservations.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-title">No reservations in this period</div>
            <div className="empty-state-desc">Reservations will appear here once consumers book your stations.</div>
          </div>
        ) : (
          <table className="points-table" style={{ margin: 0 }}>
            <thead>
              <tr>
                <th>ID</th>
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
                  <td>Station #{r.point_id}</td>
                  <td>{new Date(r.reservation_start_time).toLocaleString('en-GB')}</td>
                  <td>{new Date(r.reservation_end_time).toLocaleString('en-GB')}</td>
                  <td>
                    <span style={{ color: statusColor(r.status), fontWeight: 500, textTransform: 'capitalize' }}>
                      {r.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}

function InvoicesPage() {
  const { token, full_name } = useAuth()
  const pid = full_name ? PROVIDER_ID_MAP[full_name] : undefined
  const storedId = localStorage.getItem('ev_provider_id')
  const providerId = pid ?? (storedId ? Number(storedId) : undefined)

  const [invoices, setInvoices] = useState<AnalyticsBilling[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [genError, setGenError] = useState<string | null>(null)
  const [{ from, to }, setRange] = useState(monthRange)

  function loadInvoices() {
    if (!token) return
    setLoading(true)
    gateway.getProviderInvoices(token)
      .then((data) => {
        const filtered = providerId
          ? data.items.filter((inv) => inv.provider_id === providerId)
          : data.items
        setInvoices(filtered)
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Failed to load invoices.'))
      .finally(() => setLoading(false))
  }

  useEffect(() => { loadInvoices() }, [token])

  async function handleGenerate() {
    if (!token || !providerId) return
    setGenerating(true)
    setGenError(null)
    try {
      await gateway.generateInvoice({ provider_id: providerId, from, to }, token)
      loadInvoices()
    } catch (err: unknown) {
      setGenError(err instanceof Error ? err.message : 'Failed to generate invoice.')
    } finally {
      setGenerating(false)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Invoices</h1>
        <p className="page-subtitle">saasPlug usage billing history for your stations.</p>
      </div>

      <div className="card" style={{ marginBottom: 24 }}>
        <div className="card-title">Generate invoice</div>
        <div className="card-desc">Select a billing period and generate an invoice for your saasPlug usage fees.</div>
        {genError && <div className="alert alert-danger" style={{ margin: '12px 0' }}>{genError}</div>}
        <div style={{ display: 'flex', gap: 12, alignItems: 'flex-end', flexWrap: 'wrap', marginTop: 16 }}>
          <div className="form-group" style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 0 }}>
            <label className="form-label" style={{ whiteSpace: 'nowrap', marginBottom: 0 }}>From</label>
            <DateInput className="form-input" style={{ width: 140 }} value={from.slice(0, 10)} onChange={(iso) => setRange((r) => ({ ...r, from: iso }))} />
          </div>
          <div className="form-group" style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 0 }}>
            <label className="form-label" style={{ whiteSpace: 'nowrap', marginBottom: 0 }}>To</label>
            <DateInput className="form-input" style={{ width: 140 }} value={to.slice(0, 10)} onChange={(iso) => setRange((r) => ({ ...r, to: iso }))} />
          </div>
          <button className="btn btn-primary" onClick={handleGenerate} disabled={generating || !providerId}>
            {generating ? <span className="spinner" style={{ width: 14, height: 14, borderTopColor: '#fff' }} /> : 'Generate invoice'}
          </button>
        </div>
        {!providerId && <div style={{ fontSize: 12, color: 'var(--text-3)', marginTop: 8 }}>Connect your station API under Integrations first.</div>}
      </div>

      {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: 48 }}>
          <span className="spinner" style={{ width: 24, height: 24, borderTopColor: 'var(--accent)' }} />
        </div>
      ) : invoices.length === 0 ? (
        <div className="card">
          <div className="empty-state">
            <div className="empty-state-title">No invoices yet</div>
            <div className="empty-state-desc">Generate an invoice above to see it here.</div>
          </div>
        </div>
      ) : (
        <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
          <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border)' }}>
            <div className="card-title">Invoice history</div>
          </div>
          <table className="points-table">
            <thead>
              <tr>
                <th>Invoice ID</th>
                <th>Period</th>
                <th style={{ textAlign: 'right' }}>Amount owed to saasPlug</th>
              </tr>
            </thead>
            <tbody>
              {invoices.map((inv) => (
                <tr key={inv.invoice_id}>
                  <td style={{ fontFamily: 'monospace', color: 'var(--text-3)' }}>#{inv.invoice_id}</td>
                  <td>
                    {new Date(inv.start_time).toLocaleDateString('en-GB')} to {new Date(inv.end_time).toLocaleDateString('en-GB')}
                  </td>
                  <td style={{ textAlign: 'right', fontWeight: 700, fontSize: 16, color: 'var(--accent)' }}>
                    €{inv.price.toFixed(2)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

function IntegrationsPage() {
  const { token, full_name } = useAuth()
  const fileRef = useRef<HTMLInputElement>(null)
  const [apiKey, setApiKey] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const providerName = full_name ?? ''

  async function submit() {
    const name = providerName.trim()
    if (!token || !apiKey || !name) return
    setSubmitting(true)
    setSuccess(null)
    setError(null)
    try {
      const derivedId = PROVIDER_ID_MAP[name] ?? 1
      const form = new FormData()
      form.append('api_key', apiKey)
      form.append('provider_id', String(derivedId))
      form.append('endpoint_name', name)
      if (file) {
        form.append('yaml_file', file, file.name)
      } else {
        const minYaml = `openapi: "3.0.0"\ninfo:\n  title: ${name}\n  version: "1.0"\nservers:\n  - url: https://davinci.softlab.ntua.gr/saas26\npaths: {}`
        form.append('yaml_file', new Blob([minYaml], { type: 'application/yaml' }), `${name}.yaml`)
      }
      const res = await fetch('/integrations/openapi', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: form,
      })
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error((body as { detail?: string }).detail ?? `Failed (${res.status})`)
      }
      const data = await res.json() as { endpoint_id: number; endpoint_name: string; provider_id: number; api_base_url: string }
      localStorage.setItem('ev_provider_id', String(data.provider_id))
      setSuccess(`Connected as ${data.endpoint_name}.`)
      setApiKey('')
      setFile(null)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Connection failed.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">Integrations</h1>
        <p className="page-subtitle">Connect your charging station network to saasPlug.</p>
      </div>

      <div className="card">
        <div className="card-title">Connect your station API</div>
        <div className="card-desc">
          Connecting as <strong>{providerName || 'your account'}</strong>. Enter your API key and optionally upload an OpenAPI YAML spec.
        </div>

        {success && <div className="alert alert-success" style={{ marginBottom: 16 }}>{success}</div>}
        {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

        <div className="form-group" style={{ marginBottom: 16 }}>
          <label className="form-label">API key</label>
          <input
            type="text"
            className="form-input"
            placeholder="sk_saas_..."
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
          />
        </div>

        <div className="form-group" style={{ marginBottom: 16 }}>
          <label className="form-label">OpenAPI spec (optional)</label>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <button className="btn btn-secondary btn-sm" onClick={() => fileRef.current?.click()}>
              {file ? file.name : 'Choose YAML file'}
            </button>
            {file && <button className="btn btn-secondary btn-sm" onClick={() => setFile(null)}>Remove</button>}
            <span style={{ fontSize: 12, color: 'var(--text-3)' }}>If omitted, defaults to davinci.softlab.ntua.gr/saas26</span>
          </div>
          <input ref={fileRef} type="file" accept=".yaml,.yml" style={{ display: 'none' }} onChange={(e) => { const f = e.target.files?.[0]; if (f) setFile(f) }} />
        </div>

        <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
          <button className="btn btn-primary" onClick={submit} disabled={!apiKey || !providerName || submitting}>
            {submitting ? <span className="spinner" style={{ width: 16, height: 16, borderTopColor: '#fff' }} /> : 'Connect'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default function ProviderDashboard() {
  return (
    <div className="app-layout">
      <Navbar items={NAV} />
      <main className="app-main">
        <Routes>
          <Route index element={<DashboardPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="invoices" element={<InvoicesPage />} />
          <Route path="integrations" element={<IntegrationsPage />} />
          <Route path="*" element={<Navigate to="/provider" replace />} />
        </Routes>
      </main>
    </div>
  )
}
