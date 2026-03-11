import { useEffect, useState } from 'react'
import api from '../../api'

export default function AlertsManagement() {
  const [alerts, setAlerts] = useState([])
  const [filter, setFilter] = useState('open')

  const load = () => api.get('/alerts/').then(r => setAlerts(r.data))
  useEffect(() => { load() }, [])

  const resolve = async (id) => {
    await api.patch(`/alerts/${id}/resolve`)
    load()
  }

  const deleteAlert = async (id) => {
    if (!window.confirm('Delete this alert?')) return
    await api.delete(`/alerts/${id}`)
    load()
  }

  const filtered = filter === 'open'
    ? alerts.filter(a => !a.resolved)
    : alerts.filter(a => a.resolved)

  const reasonLabel = {
    no_qualified_staff  : '❌ No Qualified Staff',
    no_available_staff  : '🚫 No Available Staff',
    schedule_conflict   : '⚠️ Schedule Conflict',
    outside_working_hours: '🕐 Outside Working Hours',
    staff_on_leave      : '🏖️ Staff On Leave',
  }

  return (
    <div className="page">
      <h1>Admin Alerts</h1>

      <div className="filter-bar">
        <button className={filter === 'open' ? 'btn-primary' : 'btn-secondary'} onClick={() => setFilter('open')}>
          Open ({alerts.filter(a => !a.resolved).length})
        </button>
        <button className={filter === 'resolved' ? 'btn-primary' : 'btn-secondary'} onClick={() => setFilter('resolved')}>
          Resolved ({alerts.filter(a => a.resolved).length})
        </button>
      </div>

      <div className="card">
        {filtered.length === 0
          ? <p className="empty">No {filter} alerts.</p>
          : (
            <table className="table">
              <thead>
                <tr><th>Task ID</th><th>Reason</th><th>Details</th><th>Created</th><th>Actions</th></tr>
              </thead>
              <tbody>
                {filtered.map(a => (
                  <tr key={a.id}>
                    <td>Task #{a.task_id}</td>
                    <td><span className="badge-danger">{reasonLabel[a.reason] || a.reason}</span></td>
                    <td>{a.details}</td>
                    <td>{a.created_at}</td>
                    <td>
                      {!a.resolved && <button className="btn-sm btn-success" onClick={() => resolve(a.id)}>Resolve</button>}
                      <button className="btn-sm btn-danger" onClick={() => deleteAlert(a.id)}>Delete</button>
                    </td>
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
