export interface TokenClaims {
  iss: string
  sub: string
  iat: number
  exp: number
  jti: string
  roles: string[]
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in: number
  claims: TokenClaims
}

export interface UserProfile {
  user_id: string
  email: string
  role: string
  full_name: string | null
  created_at: string
}

export interface AccountResponse {
  user: UserProfile
  is_new: boolean
}

export interface GoogleAuthResponse {
  user: UserProfile
  is_new: boolean
  access_token: string
  token_type: string
  expires_in: number
  claims: TokenClaims
}

export interface HealthResponse {
  gateway: string
  accounts: string
  catalog: string
  reservation: string
  integration: string
  analytics_billing: string
}

export interface ChargingPoint {
  point_id: number
  provider_id: number
  lon: number
  lat: number
  status: string
  location_name: string
  address: string
  connector_type: string | null
  capacity: number | null
  kwhprice: number | null
  provider_name: string
  last_update: string | null
  catalog_id: number | null
}

export interface Reservation {
  reservation_id: number
  point_id: number
  provider_id: number
  account_id: string
  reservation_start_time: string
  reservation_end_time: string
  status: string
}

export interface AnalyticsReservation {
  reservation_id: number
  point_id: number
  provider_id: number
  reservation_start_time: string
  reservation_end_time: string
  status: string
}

export interface AnalyticsReservationList {
  items?: AnalyticsReservation[]
  count: number
}

export interface AnalyticsClick {
  analytics_id: number
  point_id: number
  provider_id: number
  date: string
}

export interface AnalyticsClickList {
  items: AnalyticsClick[]
  count: number
}

export interface AnalyticsBilling {
  invoice_id: number
  provider_id: number
  price: number
  start_time: string
  end_time: string
}

class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string,
): Promise<T> {
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  }

  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const res = await fetch(path, { ...options, headers })

  if (!res.ok) {
    let detail = `Request failed with status ${res.status}`
    try {
      const body = await res.json() as Record<string, unknown>
      if (typeof body.detail === 'string') {
        detail = body.detail
      } else if (
        body.error !== null &&
        typeof body.error === 'object' &&
        'message' in body.error &&
        typeof (body.error as Record<string, unknown>).message === 'string'
      ) {
        detail = (body.error as Record<string, unknown>).message as string
      }
    } catch {
      // ignore parse error
    }
    throw new ApiError(res.status, detail)
  }

  const contentType = res.headers.get('content-type') ?? ''
  if (contentType.includes('application/json')) {
    return res.json() as Promise<T>
  }
  return undefined as T
}

export const gateway = {
  signin(email: string, password: string): Promise<TokenResponse> {
    const body = new URLSearchParams({ username: email, password })
    return request<TokenResponse>('/auth/signin', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: body.toString(),
    })
  },

  consumerSignup(payload: {
    email: string
    password: string
    full_name?: string
  }): Promise<AccountResponse> {
    return request<AccountResponse>('/consumers/signup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  consumerGoogleAuth(idToken: string): Promise<GoogleAuthResponse> {
    return request<GoogleAuthResponse>('/consumers/google', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id_token: idToken }),
    })
  },

  providerSignup(payload: {
    email: string
    password: string
    full_name?: string
  }): Promise<AccountResponse> {
    return request<AccountResponse>('/providers/signup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  },

  getMe(token: string): Promise<UserProfile> {
    return request<UserProfile>('/auth/me', {}, token)
  },

  getPoints(params?: {
    status?: string
    provider_id?: number
    lat?: number
    lon?: number
    radius_km?: number
  }): Promise<ChargingPoint[]> {
    const qs = params
      ? '?' + new URLSearchParams(
          Object.entries(params)
            .filter(([, v]) => v !== undefined)
            .map(([k, v]) => [k, String(v)]),
        ).toString()
      : ''
    return request<{ items: ChargingPoint[]; count: number }>(`/points${qs}`)
      .then((res) => res.items)
  },

  createReservation(
    payload: {
      point_id: number
      provider_id: number
      account_id: string
      reservation_start_time: string
      reservation_end_time: string
    },
    token: string,
  ): Promise<Reservation> {
    return request<Reservation>('/reservations', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }, token)
  },

  getReservation(id: number, token: string): Promise<Reservation> {
    return request<Reservation>(`/reservations/${id}`, {}, token)
  },

  cancelReservation(id: number, token: string): Promise<Reservation> {
    return request<Reservation>(`/reservations/${id}`, { method: 'DELETE' }, token)
  },

  recordClick(point_id: number, provider_id: number): Promise<void> {
    return request<void>('/usage/point-clicked', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ point_id, provider_id }),
    })
  },

  getHealth(): Promise<HealthResponse> {
    return request<HealthResponse>('/health')
  },

  getProviderAnalytics(
    params?: { from?: string; to?: string; provider_id?: number },
    token?: string,
  ): Promise<{ reservations: AnalyticsReservationList; clicks: AnalyticsClickList }> {
    const qs = params
      ? '?' + new URLSearchParams(
          Object.entries(params)
            .filter(([, v]) => v !== undefined)
            .map(([k, v]) => [k, String(v)]),
        ).toString()
      : ''
    return request<{ reservations: AnalyticsReservationList; clicks: AnalyticsClickList }>(
      `/provider/analytics${qs}`,
      {},
      token,
    )
  },

  getProviderInvoices(token?: string): Promise<{ items: AnalyticsBilling[]; count: number }> {
    return request<{ items: AnalyticsBilling[]; count: number }>('/provider/invoices', {}, token)
  },

  generateInvoice(params: { provider_id: number; from: string; to: string }, token: string): Promise<AnalyticsBilling> {
    const qs = '?' + new URLSearchParams(Object.entries(params).map(([k, v]) => [k, String(v)])).toString()
    return request<AnalyticsBilling>(`/provider/billing${qs}`, {}, token)
  },

  getOperatorDashboard(
    params?: { from?: string; to?: string; provider_id?: number },
    token?: string,
  ): Promise<{ reservations: AnalyticsReservationList; clicks: AnalyticsClickList }> {
    const qs = params
      ? '?' + new URLSearchParams(
          Object.entries(params)
            .filter(([, v]) => v !== undefined)
            .map(([k, v]) => [k, String(v)]),
        ).toString()
      : ''
    return request<{ reservations: AnalyticsReservationList; clicks: AnalyticsClickList }>(
      `/operator/dashboard${qs}`,
      {},
      token,
    )
  },
}
