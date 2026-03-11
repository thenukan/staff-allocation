import { useEffect, useState } from 'react'
import api from '../../api'
import { useAuth } from '../../context/AuthContext'

export default function PatientTasks() {
  const { user }    = useAuth()
  const [tasks, setTasks]   = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (user?.patient_id) {
      api.get(`/patients/${user.patient_id}/tasks`)
        .then(r => setTasks(r.data))
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [user])

  if (loading) return <div className="loading">Loading tasks...</div>

  const PRIORITY_COLORS = { Critical: 'badge-danger', High: 'badge-warn', Medium: 'badge-info', Low: 'badge-success' }

  return (
    <div className="page">
      <h1>My Care Tasks</h1>
      <p className="subtitle">Tasks scheduled for your care.</p>

      <div className="card">
        {tasks.length === 0
          ? <p className="empty">No tasks found.</p>
          : (
            <table className="table">
              <thead>
                <tr><th>Type</th><th>Details</th><th>Window</th><th>Priority</th><th>Mode</th><th>Status</th></tr>
              </thead>
              <tbody>
                {tasks.map(t => (
                  <tr key={t.id}>
                    <td>{t.task_type}</td>
                    <td>{t.task_details}</td>
                    <td>{t.window_start} → {t.window_end}</td>
                    <td><span className={`badge ${PRIORITY_COLORS[t.priority]}`}>{t.priority}</span></td>
                    <td>{t.task_mode}</td>
                    <td>{t.is_assigned ? <span className="badge-success">✅ Assigned</span> : <span className="badge-warn">⏳ Pending</span>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )
        }
      </div>
    </div>
  )
}
