import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { gateway, type TokenClaims } from '../api/gateway'

export interface AuthProfile {
  full_name: string | null
  email: string | null
}

interface AuthState {
  token: string | null
  claims: TokenClaims | null
  profile: AuthProfile | null
}

interface AuthContextValue extends AuthState {
  role: string | null
  full_name: string | null
  email: string | null
  signIn: (email: string, password: string) => Promise<string>
  signInWithToken: (token: string, claims: TokenClaims, profile?: AuthProfile) => void
  signOut: () => void
  isAuthenticated: boolean
}

const AuthContext = createContext<AuthContextValue | null>(null)

const TOKEN_KEY = 'ev_token'
const CLAIMS_KEY = 'ev_claims'
const PROFILE_KEY = 'ev_profile'

function loadStored(): AuthState {
  try {
    const token = localStorage.getItem(TOKEN_KEY)
    const claimsRaw = localStorage.getItem(CLAIMS_KEY)
    const profileRaw = localStorage.getItem(PROFILE_KEY)
    if (token && claimsRaw) {
      const claims = JSON.parse(claimsRaw) as TokenClaims
      if (claims.exp * 1000 > Date.now()) {
        const profile = profileRaw ? (JSON.parse(profileRaw) as AuthProfile) : null
        return { token, claims, profile }
      }
    }
  } catch {
    // corrupt storage
  }
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(CLAIMS_KEY)
  localStorage.removeItem(PROFILE_KEY)
  return { token: null, claims: null, profile: null }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>(loadStored)

  useEffect(() => {
    if (!state.claims) return
    const msLeft = state.claims.exp * 1000 - Date.now()
    if (msLeft <= 0) {
      setState({ token: null, claims: null, profile: null })
      return
    }
    const id = setTimeout(() => {
      setState({ token: null, claims: null, profile: null })
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(CLAIMS_KEY)
      localStorage.removeItem(PROFILE_KEY)
    }, msLeft)
    return () => clearTimeout(id)
  }, [state.claims])

  const signIn = useCallback(async (email: string, password: string): Promise<string> => {
    const res = await gateway.signin(email, password)
    localStorage.setItem(TOKEN_KEY, res.access_token)
    localStorage.setItem(CLAIMS_KEY, JSON.stringify(res.claims))
    const role = res.claims.roles[0] ?? ''
    let profile: AuthProfile | null = null
    try {
      const me = await gateway.getMe(res.access_token)
      profile = { full_name: me.full_name, email: me.email }
      localStorage.setItem(PROFILE_KEY, JSON.stringify(profile))
    } catch {
      // non-critical
    }
    setState({ token: res.access_token, claims: res.claims, profile })
    return role
  }, [])

  const signInWithToken = useCallback(
    (token: string, claims: TokenClaims, profile?: AuthProfile) => {
      localStorage.setItem(TOKEN_KEY, token)
      localStorage.setItem(CLAIMS_KEY, JSON.stringify(claims))
      const p = profile ?? null
      if (p) localStorage.setItem(PROFILE_KEY, JSON.stringify(p))
      setState({ token, claims, profile: p })
    },
    [],
  )

  const signOut = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(CLAIMS_KEY)
    localStorage.removeItem(PROFILE_KEY)
    setState({ token: null, claims: null, profile: null })
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      ...state,
      role: state.claims?.roles[0] ?? null,
      full_name: state.profile?.full_name ?? null,
      email: state.profile?.email ?? null,
      isAuthenticated: state.token !== null,
      signIn,
      signInWithToken,
      signOut,
    }),
    [state, signIn, signInWithToken, signOut],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
