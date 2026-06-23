import { Link } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import BoltIcon from '../components/BoltIcon'
import { PointsMapPage } from '../domains/consumer/ConsumerDashboard'

export default function MapPage() {
  const { isAuthenticated, role } = useAuth()

  return (
    <div className="app-layout app-layout--full">
      <nav className="navbar">
        <Link to="/map" className="navbar-brand">
          <div className="brand-bolt"><BoltIcon /></div>
          saasPlug
        </Link>
        <div className="navbar-nav" />
        <div className="navbar-end" style={{ display: 'flex', gap: 8 }}>
          {isAuthenticated ? (
            <Link to={`/${role}`} className="btn btn-primary btn-sm">
              Go to Dashboard
            </Link>
          ) : (
            <>
              <Link to="/login" className="btn btn-secondary btn-sm">Sign in</Link>
              <Link to="/signup" className="btn btn-primary btn-sm">Sign up</Link>
            </>
          )}
        </div>
      </nav>
      <PointsMapPage />
    </div>
  )
}
