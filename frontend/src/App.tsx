import { Routes, Route } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Login from './pages/Login'
import Register from './pages/Register'
import Profile from './pages/Profile'
import Jobs from './pages/Jobs'
import Applications from './pages/Applications'
import Searches from './pages/Searches'
import Providers from './pages/Providers'
import Billing from './pages/Billing'
import Agent from './pages/Agent'
import Usage from './pages/Usage'
import Audit from './pages/Audit'
import Sessions from './pages/Sessions'
import ProtectedRoute from './components/ProtectedRoute'
import OAuthCallback from './pages/OAuthCallback'
import Landing from './pages/Landing'
import Privacy from './pages/Privacy'
import Terms from './pages/Terms'

function App() {
  return (
    <AuthProvider>
      <Routes>
        {/* Marketing landing */}
        <Route path="/" element={<Landing />} />

        {/* Auth */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/oauth/callback" element={<OAuthCallback />} />

  {/* Legal */}
  <Route path="/privacy" element={<Privacy />} />
  <Route path="/terms" element={<Terms />} />

        {/* App shell under /app to keep public landing at root */}
        <Route
          path="/app"
          element={
            <ProtectedRoute redirectTo="/">
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Dashboard />} />
          <Route path="profile" element={<Profile />} />
          <Route path="jobs" element={<Jobs />} />
          <Route path="applications" element={<Applications />} />
          <Route path="searches" element={<Searches />} />
          <Route path="providers" element={<Providers />} />
          <Route path="agent" element={<Agent />} />
          <Route path="billing" element={<Billing />} />
          <Route path="usage" element={<Usage />} />
          <Route path="audit" element={<Audit />} />
          <Route path="sessions" element={<Sessions />} />
        </Route>
      </Routes>
    </AuthProvider>
  )
}

export default App
