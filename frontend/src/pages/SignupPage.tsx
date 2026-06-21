import { useNavigate, Link } from 'react-router-dom'
import BoltIcon from '../components/BoltIcon'

export default function SignupPage() {
  const navigate = useNavigate()

  return (
    <div className="auth-layout">
      <div className="auth-card" style={{ maxWidth: 480 }}>
        <div className="auth-brand">
          <div className="auth-brand-icon">
            <BoltIcon />
          </div>
          <span className="auth-brand-name">saasPlug</span>
        </div>

        <h1 className="auth-title">Create an account</h1>
        <p className="auth-subtitle">Choose the account type that fits your role.</p>

        <div className="signup-grid">
          <button
            className="role-card"
            onClick={() => navigate('/signup/consumer')}
          >
            <div className="role-card-icon consumer">
              <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#2f81f7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10" />
                <path d="M12 8v4l3 3" />
              </svg>
            </div>
            <div>
              <div className="role-card-title">Consumer</div>
              <div className="role-card-desc">Find and reserve EV charging stations near you.</div>
            </div>
          </button>

          <button
            className="role-card"
            onClick={() => navigate('/signup/provider')}
          >
            <div className="role-card-icon provider">
              <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#3fb950" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="3" width="18" height="18" rx="2" />
                <path d="M9 12h6M12 9v6" />
              </svg>
            </div>
            <div>
              <div className="role-card-title">Provider</div>
              <div className="role-card-desc">Manage your charging stations and track utilization.</div>
            </div>
          </button>
        </div>

        <p className="auth-footer" style={{ marginTop: 28 }}>
          Already have an account?{' '}
          <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  )
}
