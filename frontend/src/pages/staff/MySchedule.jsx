import { useEffect, useState } from 'react'
import api from '../../api'
import { useAuth } from '../../context/AuthContext'

export default function MySchedule() {
  const { user }          = useAuth()
  const [assignments, setAssignments] = useState([])
  const [loading, setLoading]         = useState(true)

  useEffect(() => {
    if (user?.staff_id) {
      api.get(`/staff/${user.staff_id}/assignments`)
        .then(r => setAssignments(r.data))
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [user])

  if (loading) return <div className="loading">Loading schedule...</div>

  const today = new Date().toISOString().slice(0, 10)
  const todayTasks  = assignments.filter(a => a.scheduled_start?.startsWith(today))
  const upcomingTasks = assignments.filter(a => a.scheduled_start > today + ' 99')

  return (
    <div className="page">
      <h1>My Schedule</h1>
      <p className="subtitle">Welcome, {user.username}. Here are your assigned tasks.</p>

      <div className="card">
        <h2>📅 Today — {today}</h2>
        {todayTasks.length === 0
          ? <p className="empty">No tasks scheduled for today.</p>
          : (
            <table className="table">
              <thead><tr><th>Task ID</th><th>Start</th><th>End</th><th>Notes</th></tr></thead>
              <tbody>
                {todayTasks.map(a => (
                  <tr key={a.id}>
                    <td>#{a.task_id}</td>
                    <td>{a.scheduled_start}</td>
                    <td>{a.scheduled_end}</td>
                    <td>{a.notes || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )
        }
      </div>

      <div className="card">
        <h2>📆 Upcoming Assignments</h2>
        {upcomingTasks.length === 0
          ? <p className="empty">No upcoming assignments.</p>
          : (
            <table className="table">
              <thead><tr><th>Task ID</th><th>Start</th><th>End</th><th>Notes</th></tr></thead>
              <tbody>
                {upcomingTasks.map(a => (
                  <tr key={a.id}>
                    <td>#{a.task_id}</td>
                    <td>{a.scheduled_start}</td>
                    <td>{a.scheduled_end}</td>
                    <td>{a.notes || '—'}</td>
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
