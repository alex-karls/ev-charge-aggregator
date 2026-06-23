import { type FormEvent, type MutableRefObject, useCallback, useEffect, useRef, useState } from 'react'
import { Routes, Route, Navigate, useLocation } from 'react-router-dom'
import { APIProvider, Map as GoogleMap, AdvancedMarker, useMap } from '@vis.gl/react-google-maps'
import type { MapCameraChangedEvent } from '@vis.gl/react-google-maps'
import Navbar from '../../components/Navbar'
import { ApiError, gateway, type ChargingPoint, type Reservation } from '../../api/gateway'
import { useAuth } from '../../auth/AuthContext'

const MAPS_KEY = import.meta.env.VITE_GOOGLE_MAPS_KEY ?? ''
const ATHENS = { lat: 37.9838, lng: 23.7275 }
const SIDEBAR_PAGE = 50
const BOOKINGS_KEY = 'ev_reservation_ids'
const BOOKINGS_CACHE_KEY = 'ev_reservations_cache'
const POINTS_CACHE_KEY = 'ev_points_cache'
const POINTS_CACHE_TTL_MS = 90_000 // 90 seconds

const NAV = [
  { to: '/consumer', label: 'Overview' },
  { to: '/consumer/points', label: 'Stations' },
  { to: '/consumer/reservations', label: 'My Bookings' },
]

const STATUS_RANK: Record<string, number> = { available: 0, occupied: 1, reserved: 1, offline: 2, unknown: 3 }
const STATUS_COLOR: Record<string, string> = {
  available: '#16a34a',
  occupied: '#d97706',
  reserved: '#d97706',
  offline: '#6b7280',
  unknown: '#6b7280',
}

// ── helpers ──────────────────────────────────────────────────────────────────

function haversineKm(lat1: number, lon1: number, lat2: number, lon2: number) {
  const R = 6371
  const dLat = ((lat2 - lat1) * Math.PI) / 180
  const dLon = ((lon2 - lon1) * Math.PI) / 180
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos((lat1 * Math.PI) / 180) * Math.cos((lat2 * Math.PI) / 180) * Math.sin(dLon / 2) ** 2
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))
}

function formatDist(km: number) {
  return km < 1 ? `${Math.round(km * 1000)} m` : `${km.toFixed(1)} km`
}

function formatEU(iso: string) {
  return new Date(iso).toLocaleString('en-GB', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

function bestStatus(points: ChargingPoint[]) {
  return points.reduce((best, p) => {
    const s = p.status?.toLowerCase() ?? 'unknown'
    return (STATUS_RANK[s] ?? 4) < (STATUS_RANK[best] ?? 4) ? s : best
  }, 'unknown')
}


// ── points cache ─────────────────────────────────────────────────────────────

function getCachedPoints(): ChargingPoint[] | null {
  try {
    const raw = sessionStorage.getItem(POINTS_CACHE_KEY)
    if (!raw) return null
    const { ts, data } = JSON.parse(raw) as { ts: number; data: ChargingPoint[] }
    if (Date.now() - ts > POINTS_CACHE_TTL_MS) { sessionStorage.removeItem(POINTS_CACHE_KEY); return null }
    return data
  } catch { return null }
}

function setCachedPoints(pts: ChargingPoint[]) {
  try { sessionStorage.setItem(POINTS_CACHE_KEY, JSON.stringify({ ts: Date.now(), data: pts })) } catch { /* quota */ }
}

async function getPointsCached(): Promise<ChargingPoint[]> {
  const cached = getCachedPoints()
  if (cached) return cached
  const pts = await gateway.getPoints()
  setCachedPoints(pts)
  return pts
}

// ── reservations cache ───────────────────────────────────────────────────────

interface CachedReservation {
  reservation: Reservation
  kwhprice: number | null
}

function loadReservationsCache(): Map<number, CachedReservation> {
  try {
    const raw = localStorage.getItem(BOOKINGS_CACHE_KEY)
    if (!raw) return new Map()
    const arr = JSON.parse(raw) as CachedReservation[]
    return new Map(arr.map((r) => [r.reservation.reservation_id, r]))
  } catch { return new Map() }
}

function saveReservationToCache(reservation: Reservation, kwhprice: number | null) {
  try {
    const cache = loadReservationsCache()
    cache.set(reservation.reservation_id, { reservation, kwhprice })
    const arr = [...cache.values()].slice(-50)
    localStorage.setItem(BOOKINGS_CACHE_KEY, JSON.stringify(arr))
  } catch { /* quota */ }
}

function saveBookingId(id: number) {
  try {
    const existing: number[] = JSON.parse(localStorage.getItem(BOOKINGS_KEY) ?? '[]')
    if (!existing.includes(id)) {
      localStorage.setItem(BOOKINGS_KEY, JSON.stringify([id, ...existing].slice(0, 50)))
    }
  } catch { /* ignore */ }
}

function loadBookingIds(): number[] {
  try {
    return JSON.parse(localStorage.getItem(BOOKINGS_KEY) ?? '[]')
  } catch { return [] }
}

function isActiveConfirmedReservation(reservation: Reservation): boolean {
  return reservation.status === 'confirmed' && new Date(reservation.reservation_end_time) > new Date()
}

function findActiveReservation(reservations: Reservation[]): Reservation | null {
  return reservations.find(isActiveConfirmedReservation) ?? null
}

async function loadUserReservations(token: string): Promise<Reservation[]> {
  const ids = loadBookingIds().slice(0, 20)
  if (ids.length === 0) return []

  const cache = loadReservationsCache()
  const known: Reservation[] = []
  const missing: number[] = []
  for (const id of ids) {
    const hit = cache.get(id)
    if (hit) known.push(hit.reservation)
    else missing.push(id)
  }

  const fetched = await Promise.allSettled(missing.map((id) => gateway.getReservation(id, token)))
  const fromApi = fetched.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : []))
  return [...known, ...fromApi]
}

function reservationErrorMessage(err: unknown): string {
  if (err instanceof ApiError) {
    if (err.status === 409) {
      return 'You already have an active booking. Wait for it to end or check My Bookings.'
    }
    if (err.status === 400 && err.message.toLowerCase().includes('overlapping')) {
      return 'This charging point is already booked for that time.'
    }
  }
  return err instanceof Error ? err.message : 'Reservation failed.'
}

// ── location grouping ─────────────────────────────────────────────────────────

interface LocationGroup {
  key: string
  location_name: string
  address: string
  lat: number
  lon: number
  points: ChargingPoint[]
}

function groupByLocation(points: ChargingPoint[]): LocationGroup[] {
  const map = new Map<string, LocationGroup>()
  for (const p of points) {
    const key = (p.location_name || `${p.lat.toFixed(3)},${p.lon.toFixed(3)}`).toLowerCase().trim()
    if (!map.has(key)) {
      map.set(key, {
        key,
        location_name: p.location_name || `Station #${p.point_id}`,
        address: p.address || '',
        lat: p.lat,
        lon: p.lon,
        points: [],
      })
    }
    map.get(key)!.points.push(p)
  }
  return Array.from(map.values())
}

// ── map bits ──────────────────────────────────────────────────────────────────

interface Bounds { n: number; s: number; e: number; w: number }

function inBounds(g: LocationGroup, b: Bounds | null) {
  if (!b) return true
  return g.lat >= b.s && g.lat <= b.n && g.lon >= b.w && g.lon <= b.e
}

function EVPin({ color, selected }: { color: string; selected: boolean }) {
  const size = selected ? 46 : 34
  const icon = selected ? 19 : 14
  return (
    <div style={{
      width: size, height: size, borderRadius: '50%',
      background: '#fff', border: `2.5px solid ${color}`,
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      boxShadow: selected ? `0 0 0 5px ${color}28, 0 4px 18px rgba(0,0,0,0.25)` : '0 2px 8px rgba(0,0,0,0.15)',
      cursor: 'pointer', transition: 'all 0.15s',
    }}>
      <svg width={icon} height={icon} viewBox="0 0 24 24" fill={color}>
        <path d="M13 2L4.5 13H11L10 22L19.5 11H13L14 2Z" />
      </svg>
    </div>
  )
}

function MapController({ target }: { target: { lat: number; lng: number; zoom?: number } | null }) {
  const map = useMap()
  useEffect(() => {
    if (target && map) { map.panTo(target); map.setZoom(target.zoom ?? 15) }
  }, [target, map])
  return null
}

// ── reserve modal ─────────────────────────────────────────────────────────────

interface ReserveModalProps {
  point: ChargingPoint
  accountId: string
  token: string
  onClose: () => void
  onSuccess: (r: Reservation) => void
}

function ReserveModal({ point, accountId, token, onClose, onSuccess }: ReserveModalProps) {
  const [startDateStr, setStartDateStr] = useState(() => {
    const d = new Date()
    d.setSeconds(0, 0)
    return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`
  })
  const [startTimeStr, setStartTimeStr] = useState(() => {
    const d = new Date()
    d.setSeconds(0, 0)
    return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
  })
  const [durationMins, setDurationMins] = useState(60)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  function parseStart(): Date | null {
    const parts = startDateStr.split('/')
    if (parts.length !== 3) return null
    const [dd, mm, yyyy] = parts
    if (!dd || !mm || !yyyy || yyyy.length < 4) return null
    const d = new Date(`${yyyy}-${mm.padStart(2, '0')}-${dd.padStart(2, '0')}T${startTimeStr}`)
    return isNaN(d.getTime()) ? null : d
  }

  const startDate = parseStart()
  const endDate = startDate ? new Date(startDate.getTime() + durationMins * 60000) : null

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    const start = parseStart()
    if (!start) { setError('Invalid date. Use DD/MM/YYYY format.'); return }
    setError(null); setLoading(true)
    try {
      const end = new Date(start.getTime() + durationMins * 60000)
      const res = await gateway.createReservation(
        { point_id: point.point_id, provider_id: String(point.provider_id), account_id: accountId, reservation_start_time: start.toISOString(), reservation_end_time: end.toISOString() },
        token,
      )
      onSuccess(res)
    } catch (err: unknown) {
      setError(reservationErrorMessage(err))
    } finally { setLoading(false) }
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3 className="modal-title">Reserve station</h3>
          <button className="modal-close" onClick={onClose}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M18 6 6 18M6 6l12 12" /></svg>
          </button>
        </div>

        <div className="modal-station">
          <div className="modal-station-name">{point.location_name || `Station #${point.point_id}`}</div>
          {point.address && <div className="modal-station-addr">{point.address}</div>}
          <div style={{ fontSize: 12, color: 'var(--accent)', marginTop: 4, fontWeight: 500 }}>
            {point.provider_name}{point.kwhprice != null ? ` · €${point.kwhprice.toFixed(2)}/kWh` : ''}
          </div>
        </div>

        {error && <div className="alert alert-danger" style={{ marginBottom: 16 }}>{error}</div>}

        <form onSubmit={handleSubmit} className="modal-form">
          <div className="form-group">
            <label className="form-label">Start date and time</label>
            <div style={{ display: 'flex', gap: 8 }}>
              <input
                type="text"
                className="form-input"
                placeholder="DD/MM/YYYY"
                value={startDateStr}
                onChange={(e) => setStartDateStr(e.target.value)}
                style={{ flex: 2 }}
              />
              <input
                type="time"
                className="form-input"
                value={startTimeStr}
                onChange={(e) => setStartTimeStr(e.target.value)}
                style={{ flex: 1 }}
              />
            </div>
            {startDate && <div style={{ fontSize: 12, color: 'var(--text-3)', marginTop: 4 }}>{formatEU(startDate.toISOString())}</div>}
          </div>
          <div className="form-group">
            <label className="form-label">Duration (minutes, min 1, max 90)</label>
            <input
              type="number"
              className="form-input"
              min={1}
              max={90}
              value={durationMins}
              onChange={(e) => setDurationMins(Math.min(90, Math.max(1, Number(e.target.value) || 1)))}
            />
            {endDate && <div style={{ fontSize: 12, color: 'var(--text-3)', marginTop: 4 }}>Until {formatEU(endDate.toISOString())}</div>}
          </div>
          <button type="submit" className="btn btn-primary btn-full" disabled={loading} style={{ marginTop: 4 }}>
            {loading ? <span className="spinner" /> : 'Confirm reservation'}
          </button>
        </form>
      </div>
    </div>
  )
}

// ── sidebar ───────────────────────────────────────────────────────────────────

interface SidebarProps {
  loading: boolean
  totalCount: number
  slice: LocationGroup[]
  hasMore: boolean
  onLoadMore: () => void
  query: string
  setQuery: (q: string) => void
  statusFilter: string
  setStatusFilter: (s: string) => void
  selectedKey: string | null
  onSelect: (g: LocationGroup) => void
  onReserve: (p: ChargingPoint) => void
  userPos: { lat: number; lng: number } | null
  cardRefs: MutableRefObject<Record<string, HTMLDivElement | null>>
  activeReservation: Reservation | null
}

function Sidebar({
  loading, totalCount, slice, hasMore, onLoadMore,
  query, setQuery, statusFilter, setStatusFilter,
  selectedKey, onSelect, onReserve, userPos, cardRefs, activeReservation,
}: SidebarProps) {
  return (
    <div className="map-sidebar">
      <div className="map-sidebar-header">
        <div className="map-search-wrap">
          <input className="map-search-input" placeholder="Search stations..." value={query} onChange={(e) => setQuery(e.target.value)} />
          {query ? (
            <button className="map-search-clear" onClick={() => setQuery('')}>
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M18 6 6 18M6 6l12 12" /></svg>
            </button>
          ) : (
            <span className="map-search-icon">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <circle cx="11" cy="11" r="8" /><path d="m21 21-4.35-4.35" />
              </svg>
            </span>
          )}
        </div>

        <div className="map-filters">
          {(['', 'available', 'occupied', 'offline'] as const).map((s) => (
            <button
              key={s}
              className={`filter-chip ${statusFilter === s ? 'filter-chip--active' : ''} ${s ? `filter-chip--${s}` : ''}`}
              onClick={() => setStatusFilter(statusFilter === s && s !== '' ? '' : s)}
            >
              {s === 'occupied' ? 'Occupied' : s || 'All'}
            </button>
          ))}
        </div>

        <div className="map-count">
          {loading ? 'Loading...' : `${totalCount} location${totalCount !== 1 ? 's' : ''}${userPos ? ' (nearest first)' : ''}`}
        </div>

        {activeReservation && (
          <div className="alert alert-warning" style={{ margin: '10px 12px 0', fontSize: 13 }}>
            You have an active booking until {formatEU(activeReservation.reservation_end_time)}.
            Only one reservation is allowed at a time.
          </div>
        )}
      </div>

      <div className="map-station-list">
        {loading && <div className="map-empty"><span className="spinner" style={{ width: 22, height: 22, borderWidth: 2 }} /></div>}

        {!loading && totalCount === 0 && (
          <div className="map-empty">
            <div className="map-empty-title">No results</div>
            <div className="map-empty-desc">Try a different search or filter.</div>
          </div>
        )}

        {slice.map((g) => {
          const dist = userPos ? haversineKm(userPos.lat, userPos.lng, g.lat, g.lon) : null
          const status = bestStatus(g.points)
          const color = STATUS_COLOR[status] ?? STATUS_COLOR.unknown
          const isSelected = selectedKey === g.key

          return (
            <div
              key={g.key}
              ref={(el) => { cardRefs.current[g.key] = el }}
              className={`station-card ${isSelected ? 'station-card--selected' : ''}`}
              onClick={() => onSelect(g)}
            >
              <div className="station-card-top">
                <div className="station-card-name">{g.location_name}</div>
                {dist != null && (
                  <div className="station-card-dist">
                    <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7Z" />
                      <circle cx="12" cy="9" r="2.5" />
                    </svg>
                    {formatDist(dist)}
                  </div>
                )}
              </div>

              {g.address && <div className="station-card-address">{g.address}</div>}

              {(() => {
                const uniqueProviders = new Set(g.points.map((p) => p.provider_id)).size
                return (
                  <div className="station-card-meta">
                    <span className="station-status-pip" style={{ background: color }} />
                    <span className="station-card-status" style={{ color }}>{status}</span>
                    <span className="station-sep" />
                    <span className="station-meta-val">
                      {g.points.length} plug{g.points.length !== 1 ? 's' : ''} · {uniqueProviders} provider{uniqueProviders !== 1 ? 's' : ''}
                    </span>
                  </div>
                )
              })()}

              {isSelected && (
                <div style={{ marginTop: 10, display: 'flex', flexDirection: 'column', gap: 6 }}>
                  {Array.from(
                    g.points.reduce((acc, p) => {
                      const key = p.provider_id
                      if (!acc.has(key)) acc.set(key, [])
                      acc.get(key)!.push(p)
                      return acc
                    }, new globalThis.Map<string, ChargingPoint[]>())
                  ).map(([, providerPoints]) => {
                    const name = providerPoints[0].provider_name || `Provider #${providerPoints[0].provider_id}`
                    const price = providerPoints[0].kwhprice
                    const pStatus = bestStatus(providerPoints)
                    const pColor = STATUS_COLOR[pStatus] ?? STATUS_COLOR.unknown
                    const availablePoint = providerPoints.find((p) => p.status?.toLowerCase() === 'available')
                    const canReserve = !!availablePoint && !activeReservation
                    const pointToReserve = availablePoint ?? providerPoints[0]
                    return (
                      <div
                        key={providerPoints[0].provider_id}
                        style={{
                          display: 'flex', alignItems: 'center', gap: 8,
                          padding: '7px 10px', borderRadius: 8,
                          background: 'var(--bg-2)', border: '1px solid var(--border)',
                        }}
                      >
                        <span className="station-status-pip" style={{ background: pColor, flexShrink: 0 }} />
                        <span style={{ flex: 1, fontSize: 13, fontWeight: 500 }}>{name}</span>
                        {price != null
                          ? <span style={{ fontSize: 12, color: 'var(--accent)', fontWeight: 600 }}>€{price.toFixed(2)}/kWh</span>
                          : <span style={{ fontSize: 12, color: 'var(--text-3)' }}>Price n/a</span>
                        }
                        <button
                          className="btn btn-primary btn-sm"
                          style={{ padding: '3px 10px', fontSize: 12 }}
                          disabled={!canReserve}
                          onClick={(e) => { e.stopPropagation(); onReserve(pointToReserve) }}
                        >
                          {activeReservation
                            ? 'Active booking'
                            : canReserve
                              ? 'Reserve'
                              : (pStatus === 'occupied' ? 'Occupied' : pStatus === 'offline' ? 'Offline' : 'Unavailable')}
                        </button>
                      </div>
                    )
                  })}
                </div>
              )}
            </div>
          )
        })}

        {hasMore && !loading && (
          <button
            className="btn btn-secondary"
            style={{ margin: '8px 12px 12px', width: 'calc(100% - 24px)' }}
            onClick={onLoadMore}
          >
            Show more ({totalCount - slice.length} remaining)
          </button>
        )}
      </div>
    </div>
  )
}

// ── stations page ─────────────────────────────────────────────────────────────

export function PointsMapPage() {
  const { token, claims, isAuthenticated } = useAuth()
  const [loginRedirect, setLoginRedirect] = useState(false)
  const [points, setPoints] = useState<ChargingPoint[]>([])
  const [loading, setLoading] = useState(true)
  const [query, setQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [selectedKey, setSelectedKey] = useState<string | null>(null)
  const [mapTarget, setMapTarget] = useState<{ lat: number; lng: number; zoom?: number } | null>(null)
  const [userPos, setUserPos] = useState<{ lat: number; lng: number } | null>(null)
  const [locating, setLocating] = useState(false)
  const [reserving, setReserving] = useState<ChargingPoint | null>(null)
  const [activeReservation, setActiveReservation] = useState<Reservation | null>(null)
  const [toast, setToast] = useState<string | null>(null)
  const [mapBounds, setMapBounds] = useState<Bounds | null>(null)
  const [sidebarLimit, setSidebarLimit] = useState(SIDEBAR_PAGE)
  const cardRefs = useRef<Record<string, HTMLDivElement | null>>({})
  const sortedGroupsRef = useRef<LocationGroup[]>([])

  useEffect(() => {
    navigator.geolocation?.getCurrentPosition(
      (p) => setUserPos({ lat: p.coords.latitude, lng: p.coords.longitude }),
      () => {},
    )
    // Use cached points to avoid re-fetching on every map visit (90s TTL)
    getPointsCached().then((pts) => {
      setPoints(pts)
    }).catch(() => {}).finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (!token) {
      setActiveReservation(null)
      return
    }
    loadUserReservations(token)
      .then((reservations) => setActiveReservation(findActiveReservation(reservations)))
      .catch(() => {})
  }, [token])

  const groups = groupByLocation(points)

  const filteredGroups = groups.filter((g) => {
    const q = query.toLowerCase()
    const matchQ = !q || g.location_name.toLowerCase().includes(q) || g.address.toLowerCase().includes(q) ||
      g.points.some((p) => (p.provider_name ?? '').toLowerCase().includes(q))
    const matchStatus = !statusFilter || g.points.some((p) => p.status?.toLowerCase() === statusFilter)
    return matchQ && matchStatus
  })

  const sortedGroups = userPos
    ? [...filteredGroups].sort((a, b) =>
        haversineKm(userPos.lat, userPos.lng, a.lat, a.lon) - haversineKm(userPos.lat, userPos.lng, b.lat, b.lon)
      )
    : filteredGroups

  const markersToRender = filteredGroups.filter((g) => inBounds(g, mapBounds))
  sortedGroupsRef.current = sortedGroups

  const handleSelect = useCallback((g: LocationGroup) => {
    setSelectedKey(g.key)
    setMapTarget({ lat: g.lat, lng: g.lon })
    const idx = sortedGroupsRef.current.findIndex((sg) => sg.key === g.key)
    if (idx >= 0) setSidebarLimit((prev) => Math.max(prev, idx + 1))
    setTimeout(() => {
      cardRefs.current[g.key]?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
    }, 80)
    const seen = new Set<string>()
    g.points.forEach((p) => {
      if (!seen.has(p.provider_id)) {
        seen.add(p.provider_id)
        gateway.recordClick(p.point_id, String(p.provider_id)).catch(() => {})
      }
    })
  }, [])

  function handleReserve(point: ChargingPoint) {
    if (!isAuthenticated) {
      setLoginRedirect(true)
      return
    }
    if (activeReservation) {
      setToast(`You already have an active booking until ${formatEU(activeReservation.reservation_end_time)}`)
      setTimeout(() => setToast(null), 6000)
      return
    }
    setReserving(point)
  }

  function handleLocateMe() {
    setLocating(true)
    navigator.geolocation?.getCurrentPosition(
      (p) => { const pos = { lat: p.coords.latitude, lng: p.coords.longitude }; setUserPos(pos); setMapTarget(pos); setLocating(false) },
      () => setLocating(false),
    )
  }

  function handleReservationSuccess(r: Reservation) {
    // Per UC02: once reservation is confirmed, station becomes occupied
    setPoints((prev) => {
      const updated = prev.map((p) => p.point_id === r.point_id ? { ...p, status: 'occupied' } : p)
      setCachedPoints(updated)
      const price = prev.find((p) => p.point_id === r.point_id)?.kwhprice ?? null
      saveReservationToCache(r, price)
      return updated
    })
    saveBookingId(r.reservation_id)
    if (r.status === 'confirmed') setActiveReservation(r)
    setReserving(null)
    const end = new Date(r.reservation_end_time)
    setToast(`Reservation confirmed · until ${end.toLocaleString('en-GB', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })}`)
    setTimeout(() => setToast(null), 6000)
  }

  function handleCameraChanged(ev: MapCameraChangedEvent) {
    const b = ev.detail.bounds
    if (b) setMapBounds({ n: b.north, s: b.south, e: b.east, w: b.west })
  }

  const mapCenter = userPos ?? ATHENS
  const sidebarSlice = sortedGroups.slice(0, sidebarLimit)
  const hasMore = sortedGroups.length > sidebarLimit

  const sidebar = (
    <Sidebar
      loading={loading}
      totalCount={filteredGroups.length}
      slice={sidebarSlice}
      hasMore={hasMore}
      onLoadMore={() => setSidebarLimit((n) => n + SIDEBAR_PAGE)}
      query={query}
      setQuery={(q) => { setQuery(q); setSidebarLimit(SIDEBAR_PAGE) }}
      statusFilter={statusFilter}
      setStatusFilter={(s) => { setStatusFilter(s); setSidebarLimit(SIDEBAR_PAGE) }}
      selectedKey={selectedKey}
      onSelect={handleSelect}
      onReserve={handleReserve}
      userPos={userPos}
      cardRefs={cardRefs}
      activeReservation={activeReservation}
    />
  )

  if (loginRedirect) {
    return <Navigate to="/login" state={{ from: '/consumer/points' }} replace />
  }

  if (!MAPS_KEY) {
    return <div className="map-page"><div className="map-view" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#f1f5f9' }}><p style={{ color: '#475569' }}>Google Maps API key not configured.</p></div>{sidebar}</div>
  }

  return (
    <div className="map-page">
      <div className="map-view">
        <APIProvider apiKey={MAPS_KEY}>
          <GoogleMap
            mapId="DEMO_MAP_ID"
            defaultCenter={mapCenter}
            defaultZoom={12}
            gestureHandling="greedy"
            style={{ width: '100%', height: '100%' }}
            mapTypeControl={false}
            streetViewControl={false}
            fullscreenControl={false}
            onCameraChanged={handleCameraChanged}
          >
            <MapController target={mapTarget} />
            {userPos && (
              <AdvancedMarker position={userPos} zIndex={100} title="Your location">
                <div style={{
                  width: 16, height: 16, borderRadius: '50%',
                  background: '#2563eb', border: '3px solid #fff',
                  boxShadow: '0 0 0 4px rgba(37,99,235,0.25), 0 2px 6px rgba(0,0,0,0.2)',
                }} />
              </AdvancedMarker>
            )}
            {markersToRender.map((g) => {
              const status = bestStatus(g.points)
              const color = STATUS_COLOR[status] ?? STATUS_COLOR.unknown
              return (
                <AdvancedMarker
                  key={g.key}
                  position={{ lat: g.lat, lng: g.lon }}
                  onClick={() => handleSelect(g)}
                  zIndex={selectedKey === g.key ? 10 : 1}
                >
                  <EVPin color={color} selected={selectedKey === g.key} />
                </AdvancedMarker>
              )
            })}
          </GoogleMap>
        </APIProvider>

        {toast && <div className="map-toast">{toast}</div>}

        <button
          onClick={() => { setMapBounds(null); setMapTarget({ ...ATHENS, zoom: 12 }) }}
          title="Reset view to Athens"
          style={{
            position: 'absolute', top: 12, right: 12, zIndex: 10,
            background: 'var(--bg)', border: '1px solid var(--border)',
            borderRadius: 8, padding: '6px 12px', fontSize: 13, fontWeight: 500,
            color: 'var(--text)', cursor: 'pointer', boxShadow: '0 2px 8px rgba(0,0,0,0.12)',
          }}
        >
          Athens
        </button>

        <button className="map-locate-btn" onClick={handleLocateMe} title="Show my location" disabled={locating}>
          {locating ? <span className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} /> : (
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="3" />
              <path d="M12 2v3M12 19v3M2 12h3M19 12h3" />
              <circle cx="12" cy="12" r="8" />
            </svg>
          )}
        </button>
      </div>

      {sidebar}

      {reserving && claims && token && (
        <ReserveModal
          point={reserving}
          accountId={claims.sub}
          token={token}
          onClose={() => setReserving(null)}
          onSuccess={handleReservationSuccess}
        />
      )}
    </div>
  )
}

// ── overview ──────────────────────────────────────────────────────────────────

function OverviewPage() {
  const { full_name } = useAuth()
  const [stationCount, setStationCount] = useState<number | null>(null)
  const [availableCount, setAvailableCount] = useState<number | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    gateway.getPoints()
      .then((pts) => {
        setStationCount(pts.length)
        setAvailableCount(pts.filter((p) => p.status === 'available').length)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  const greeting = full_name ? `Welcome, ${full_name.split(' ')[0]}` : 'Welcome back'
  const availPct = !loading && stationCount ? Math.round(((availableCount ?? 0) / stationCount) * 100) : null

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
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M13 2L4.5 13H11L10 22L19.5 11H13L14 2Z" fill="#fff" stroke="none" />
          </svg>
        </div>
        <h1 style={{ fontSize: 28, fontWeight: 700, color: 'var(--text)', margin: '0 0 8px' }}>{greeting}</h1>
        <p style={{ fontSize: 16, color: 'var(--text-3)', margin: 0 }}>Find and reserve EV charging stations near you.</p>
      </div>

      <div style={{ display: 'flex', gap: 20, marginBottom: 48, flexWrap: 'wrap', justifyContent: 'center' }}>
        <div className="stat-card" style={{ minWidth: 160, textAlign: 'center' }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8" style={{ marginBottom: 10 }}>
            <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7Z" />
            <circle cx="12" cy="9" r="2.5" />
          </svg>
          <div className="stat-label">Network Stations</div>
          <div className="stat-value" style={{ fontSize: 32 }}>
            {loading ? <span className="spinner" style={{ width: 18, height: 18, borderTopColor: 'var(--accent)' }} /> : stationCount ?? 0}
          </div>
        </div>
        <div className="stat-card" style={{ minWidth: 160, textAlign: 'center' }}>
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#16a34a" strokeWidth="1.8" style={{ marginBottom: 10 }}>
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
            <path d="M22 4 12 14.01l-3-3" />
          </svg>
          <div className="stat-label">Available Now</div>
          <div className="stat-value" style={{ fontSize: 32, color: '#16a34a' }}>
            {loading ? <span className="spinner" style={{ width: 18, height: 18, borderTopColor: '#16a34a' }} /> : availableCount ?? 0}
          </div>
          {availPct != null && (
            <div className="stat-trend up">{availPct}% of network</div>
          )}
        </div>
      </div>

      <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', justifyContent: 'center', width: '100%', maxWidth: 520 }}>
        <a href="/consumer/points" className="action-card" style={{ flex: '1 1 200px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, padding: '24px 20px' }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8">
            <circle cx="11" cy="11" r="8" /><path d="m21 21-4.35-4.35" />
          </svg>
          <div className="action-card-label">Browse Stations</div>
          <div className="action-card-desc">Find and reserve charging points near you</div>
        </a>
        <a href="/consumer/reservations" className="action-card" style={{ flex: '1 1 200px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', gap: 10, padding: '24px 20px' }}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="var(--accent)" strokeWidth="1.8">
            <rect x="3" y="4" width="18" height="18" rx="2" /><path d="M16 2v4M8 2v4M3 10h18" />
            <path d="M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01" strokeWidth="2.5" strokeLinecap="round" />
          </svg>
          <div className="action-card-label">My Bookings</div>
          <div className="action-card-desc">View and manage your reservations</div>
        </a>
      </div>
    </div>
  )
}

// ── bookings ──────────────────────────────────────────────────────────────────

function buildNameMap(pts: ChargingPoint[]): Map<number, string> {
  return new Map(pts.map((p) => [p.point_id, p.location_name || `Station #${p.point_id}`]))
}

function ReservationsPage() {
  const { token } = useAuth()
  const [reservations, setReservations] = useState<Reservation[]>([])
  const [priceMap, setPriceMap] = useState<Map<number, number | null>>(new Map())
  const [nameMap, setNameMap] = useState<Map<number, string>>(() => {
    const pts = getCachedPoints()
    return pts ? buildNameMap(pts) : new Map()
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!token) { setLoading(false); return }
    const ids = loadBookingIds()
    if (ids.length === 0) { setLoading(false); return }

    const recentIds = ids.slice(0, 20)
    const cache = loadReservationsCache()

    const cachedEntries = recentIds.flatMap((id) => {
      const hit = cache.get(id)
      return hit ? [hit] : []
    })
    if (cachedEntries.length > 0) {
      const m = new Map<number, number | null>(cachedEntries.map(({ reservation, kwhprice }) => [reservation.point_id, kwhprice]))
      setReservations(cachedEntries.map((e) => e.reservation).sort((a, b) => new Date(b.reservation_start_time).getTime() - new Date(a.reservation_start_time).getTime()))
      setPriceMap(m)
      setLoading(false)
    }

    const unknownIds = recentIds.filter((id) => !cache.has(id))

    Promise.allSettled([
      unknownIds.length > 0
        ? Promise.allSettled(unknownIds.map((id) => gateway.getReservation(id, token)))
        : Promise.resolve([] as PromiseFulfilledResult<never>[]),
      getPointsCached(),
    ]).then(([resResults, pointsResult]) => {
      if (pointsResult.status === 'fulfilled') {
        setNameMap(buildNameMap(pointsResult.value))
      }

      if (unknownIds.length === 0) return

      const fetched: Reservation[] = resResults.status === 'fulfilled'
        ? (resResults.value as PromiseSettledResult<Reservation>[]).flatMap((r) => r.status === 'fulfilled' ? [r.value] : [])
        : []

      const priceTable = pointsResult.status === 'fulfilled'
        ? new Map<number, number | null>(pointsResult.value.map((p) => [p.point_id, p.kwhprice]))
        : new Map<number, number | null>()

      fetched.forEach((r) => saveReservationToCache(r, priceTable.get(r.point_id) ?? null))

      const allById = new Map<number, { reservation: Reservation; kwhprice: number | null }>()
      cachedEntries.forEach(({ reservation, kwhprice }) => allById.set(reservation.reservation_id, { reservation, kwhprice }))
      fetched.forEach((r) => allById.set(r.reservation_id, { reservation: r, kwhprice: priceTable.get(r.point_id) ?? null }))

      const all = [...allById.values()]
      setReservations(all.map((e) => e.reservation).sort((a, b) => new Date(b.reservation_start_time).getTime() - new Date(a.reservation_start_time).getTime()))
      const m = new Map<number, number | null>(all.map(({ reservation, kwhprice }) => [reservation.point_id, kwhprice]))
      setPriceMap(m)
    }).finally(() => setLoading(false))
  }, [token])

  const statusColor = (s: string) => {
    if (s === 'confirmed') return 'var(--success)'
    if (s === 'failed') return 'var(--danger)'
    return 'var(--text-3)'
  }

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">My Bookings</h1>
        <p className="page-subtitle">Your active and past charging session reservations.</p>
      </div>

      {loading ? (
        <div style={{ display: 'flex', justifyContent: 'center', padding: 48 }}>
          <span className="spinner" style={{ width: 24, height: 24, borderTopColor: 'var(--accent)' }} />
        </div>
      ) : reservations.length === 0 ? (
        <div className="card">
          <div className="empty-state">
            <div className="empty-state-title">No bookings yet</div>
            <div className="empty-state-desc">Browse charging stations and book a session to get started.</div>
          </div>
        </div>
      ) : (
        <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
          <table className="points-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Station</th>
                <th>Start</th>
                <th>End</th>
                <th>Rate</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {reservations.map((r) => {
                const price = priceMap.get(r.point_id)
                return (
                  <tr key={r.reservation_id}>
                    <td style={{ fontFamily: 'monospace', color: 'var(--text-3)' }}>#{r.reservation_id}</td>
                    <td>{nameMap.get(r.point_id) ?? `Station #${r.point_id}`}</td>
                    <td>{formatEU(r.reservation_start_time)}</td>
                    <td>{formatEU(r.reservation_end_time)}</td>
                    <td style={{ color: 'var(--accent)', fontWeight: 600 }}>
                      {price != null ? `€${price.toFixed(2)}/kWh` : <span style={{ color: 'var(--text-3)' }}>n/a</span>}
                    </td>
                    <td><span style={{ color: statusColor(r.status), fontWeight: 500, textTransform: 'capitalize' }}>{r.status}</span></td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

// ── root ──────────────────────────────────────────────────────────────────────

export default function ConsumerDashboard() {
  const location = useLocation()
  const isMap = location.pathname.includes('/points')

  return (
    <div className={`app-layout${isMap ? ' app-layout--full' : ''}`}>
      <Navbar items={NAV} />
      <Routes>
        <Route path="points" element={<PointsMapPage />} />
        <Route index element={<main className="app-main"><OverviewPage /></main>} />
        <Route path="reservations" element={<main className="app-main"><ReservationsPage /></main>} />
        <Route path="*" element={<Navigate to="/consumer" replace />} />
      </Routes>
    </div>
  )
}
