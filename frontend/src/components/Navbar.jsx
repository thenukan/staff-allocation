import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  if (!user) return null

  return (
    <nav className="navbar">
      <div className="navbar-brand">🏥 Staff Allocation</div>

      <div className="navbar-links">
        {/* ── ADMIN links ── */}
        {user.role === 'admin' && (
          <>
            <Link to="/admin/dashboard">Dashboard</Link>
            <Link to="/admin/staff">Staff</Link>
            <Link to="/admin/patients">Patients</Link>
            <Link to="/admin/tasks">Tasks</Link>
            <Link to="/admin/assignments">Assignments</Link>
            <Link to="/admin/alerts">Alerts</Link>
            <Link to="/admin/engine">Engine</Link>
            <Link to="/admin/schedule-import">Schedule Import</Link>
          </>
        )}

        {/* ── STAFF links ── */}
        {user.role === 'staff' && (
          <>
            <Link to="/staff/schedule">My Schedule</Link>
            <Link to="/staff/profile">My Profile</Link>
            <Link to="/staff/leave">Leave</Link>
          </>
        )}

        {/* ── PATIENT links ── */}
        {user.role === 'patient' && (
          <>
            <Link to="/patient/tasks">My Tasks</Link>
            <Link to="/patient/caregiver">My Caregiver</Link>
          </>
        )}
      </div>

      <div className="navbar-user">
        <span className={`role-badge role-${user.role}`}>{user.role.toUpperCase()}</span>
        <span>{user.username}</span>
        <button onClick={handleLogout} className="btn-logout">Logout</button>
      </div>
    </nav>
  )
}
