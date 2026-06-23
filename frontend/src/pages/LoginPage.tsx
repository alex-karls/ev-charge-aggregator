import { type FormEvent, useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { gateway } from '../api/gateway'
import { useGoogleSignIn } from '../hooks/useGoogleSignIn'
import BoltIcon from '../components/BoltIcon'

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID ?? ''

function GoogleIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" xmlns="http://www.w3.org/2000/svg">
      <path d="M17.64 9.205c0-.639-.057-1.252-.164-1.841H9v3.481h4.844a4.14 4.14 0 0 1-1.796 2.716v2.259h2.908c1.702-1.567 2.684-3.875 2.684-6.615Z" fill="#4285F4"/>
      <path d="M9 18c2.43 0 4.467-.806 5.956-2.18l-2.908-2.259c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332A8.997 8.997 0 0 0 9 18Z" fill="#34A853"/>
      <path d="M3.964 10.71A5.41 5.41 0 0 1 3.682 9c0-.593.102-1.17.282-1.71V4.958H.957A8.996 8.996 0 0 0 0 9c0 1.452.348 2.827.957 4.042l3.007-2.332Z" fill="#FBBC05"/>
      <path d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0A8.997 8.997 0 0 0 .957 4.958L3.964 7.29C4.672 5.163 6.656 3.58 9 3.58Z" fill="#EA4335"/>
    </svg>
  )
}

export default function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const { signIn, signInWithToken, isAuthenticated, role } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const successMessage = (location.state as { message?: string; from?: string } | null)?.message
  const from = (location.state as { from?: string } | null)?.from

  const googleContainerRef = useRef<HTMLDivElement>(null)

  const handleGoogleCredential = async (credential: string) => {
    setError(null)
    setLoading(true)
    try {
      const result = await gateway.consumerGoogleAuth(credential)
      signInWithToken(result.access_token, result.claims, {
        full_name: result.user.full_name,
        email: result.user.email,
      })
      navigate('/consumer', { replace: true })
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Google sign-in failed.')
    } finally {
      setLoading(false)
    }
  }

  useGoogleSignIn(GOOGLE_CLIENT_ID, googleContainerRef, handleGoogleCredential)

  useEffect(() => {
    if (isAuthenticated && role) {
      navigate(`/${role}`, { replace: true })
    }
  }, [isAuthenticated, role, navigate])

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    setLoading(true)
    try {
      const userRole = await signIn(email, password)
      navigate(userRole === 'consumer' && from ? from : `/${userRole}`, { replace: true })
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Sign in failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-layout">
      <div className="auth-card">
        <div className="auth-brand">
          <div className="auth-brand-icon">
            <BoltIcon />
          </div>
          <span className="auth-brand-name">saasPlug</span>
        </div>

        <h1 className="auth-title">Sign in</h1>
        <p className="auth-subtitle">Access your charging account</p>

        {successMessage && (
          <div className="alert alert-success" style={{ marginBottom: 20 }}>
            {successMessage}
          </div>
        )}

        {error && (
          <div className="alert alert-danger" style={{ marginBottom: 20 }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label htmlFor="email" className="form-label">
              Email address
            </label>
            <input
              id="email"
              type="email"
              className="form-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              autoComplete="email"
              autoFocus
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password" className="form-label">
              Password
            </label>
            <div className="input-with-toggle">
              <input
                id="password"
                type={showPassword ? 'text' : 'password'}
                className="form-input"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Your password"
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                className="input-toggle"
                onClick={() => setShowPassword((v) => !v)}
                tabIndex={-1}
              >
                {showPassword ? 'Hide' : 'Show'}
              </button>
            </div>
          </div>

          <button
            type="submit"
            className="btn btn-primary btn-full"
            disabled={loading}
            style={{ marginTop: 4 }}
          >
            {loading ? <span className="spinner" /> : 'Sign in'}
          </button>
        </form>

        <div className="divider" style={{ margin: '20px 0 16px' }}>or</div>

        {GOOGLE_CLIENT_ID ? (
          <div
            ref={googleContainerRef}
            style={{ display: 'flex', justifyContent: 'center', minHeight: 44 }}
          />
        ) : (
          <button
            className="btn-google"
            disabled={loading}
            onClick={() => handleGoogleCredential('dev-stub-token')}
          >
            <GoogleIcon />
            Sign in with Google
          </button>
        )}

        <p className="auth-footer" style={{ marginTop: 20 }}>
          No account?{' '}
          <Link to="/signup">Create one</Link>
        </p>
      </div>
    </div>
  )
}
