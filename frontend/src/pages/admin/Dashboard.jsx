import { useEffect, useState } from 'react'
import api from '../../api'

export default function AdminDashboard() {
  const [stats, setStats] = useState(null)

  useEffect(() => {
    Promise.all([
      api.get('/patients/'),
      api.get('/staff/'),
      api.get('/tasks/'),
      api.get('/tasks/unassigned'),
      api.get('/alerts/?resolved=false'),
    ]).then(([patients, staff, tasks, unassigned, alerts]) => {
      setStats({
        patients  : patients.data.length,
        staff     : staff.data.length,
        tasks     : tasks.data.length,
        unassigned: unassigned.data.length,
        alerts    : alerts.data.length,
      })
    })
  }, [])

  if (!stats) return <div className="loading">Loading dashboard...</div>

  return (
    <div className="page">
      <h1>Admin Dashboard</h1>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-num">{stats.patients}</div>
          <div className="stat-label">Patients</div>
        </div>
        <div className="stat-card">
          <div className="stat-num">{stats.staff}</div>
          <div className="stat-label">Staff Members</div>
        </div>
        <div className="stat-card">
          <div className="stat-num">{stats.tasks}</div>
          <div className="stat-label">Total Tasks</div>
        </div>
        <div className="stat-card warn">
          <div className="stat-num">{stats.unassigned}</div>
          <div className="stat-label">Unassigned Tasks</div>
        </div>
        <div className="stat-card danger">
          <div className="stat-num">{stats.alerts}</div>
          <div className="stat-label">Open Alerts</div>
        </div>
      </div>
    </div>
  )
}
