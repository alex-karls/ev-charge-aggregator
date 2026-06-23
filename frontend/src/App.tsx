import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './auth/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import LoginPage from './pages/LoginPage'
import MapPage from './pages/MapPage'
import SignupPage from './pages/SignupPage'
import ConsumerSignupPage from './pages/ConsumerSignupPage'
import ProviderSignupPage from './pages/ProviderSignupPage'
import ConsumerDashboard from './domains/consumer/ConsumerDashboard'
import ProviderDashboard from './domains/provider/ProviderDashboard'
import OperatorDashboard from './domains/operator/OperatorDashboard'

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/map" element={<MapPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/signup/consumer" element={<ConsumerSignupPage />} />
          <Route path="/signup/provider" element={<ProviderSignupPage />} />

          <Route
            path="/consumer/*"
            element={
              <ProtectedRoute requiredRole="consumer">
                <ConsumerDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/provider/*"
            element={
              <ProtectedRoute requiredRole="provider">
                <ProviderDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/operator/*"
            element={
              <ProtectedRoute requiredRole="operator">
                <OperatorDashboard />
              </ProtectedRoute>
            }
          />

          <Route path="/" element={<Navigate to="/map" replace />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}
