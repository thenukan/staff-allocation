import { useEffect, useState } from 'react'
import api from '../../api'

const PRIORITY_COLORS = { Critical: 'badge-danger', High: 'badge-warn', Medium: 'badge-info', Low: 'badge-success' }

export default function TaskManagement() {
  const [tasks, setTasks]           = useState([])
  const [patients, setPatients]     = useState([])
  const [quals, setQuals]           = useState([])
  const [filter, setFilter]         = useState('all')

  useEffect(() => {
    api.get('/tasks/').then(r => setTasks(r.data))
    api.get('/patients/').then(r => setPatients(r.data))
    api.get('/qualifications/').then(r => setQuals(r.data))
  }, [])

  const patientName = (id) => patients.find(p => p.id === id)?.full_name || id
  const qualName    = (id) => quals.find(q => q.id === id)?.name || id

  const filtered = filter === 'all' ? tasks
    : filter === 'unassigned' ? tasks.filter(t => !t.is_assigned)
    : tasks.filter(t => t.is_assigned)

  return (
    <div className="page">
      <h1>Task Management</h1>

      <div className="filter-bar">
        <button className={filter === 'all' ? 'btn-primary' : 'btn-secondary'} onClick={() => setFilter('all')}>All ({tasks.length})</button>
        <button className={filter === 'unassigned' ? 'btn-primary' : 'btn-secondary'} onClick={() => setFilter('unassigned')}>Unassigned ({tasks.filter(t => !t.is_assigned).length})</button>
        <button className={filter === 'assigned' ? 'btn-primary' : 'btn-secondary'} onClick={() => setFilter('assigned')}>Assigned ({tasks.filter(t => t.is_assigned).length})</button>
      </div>

      <div className="card">
        <table className="table">
          <thead>
            <tr><th>ID</th><th>Patient</th><th>Type</th><th>Qualification</th><th>Window</th><th>Priority</th><th>Mode</th><th>Status</th></tr>
          </thead>
          <tbody>
            {filtered.map(t => (
              <tr key={t.id}>
                <td>#{t.id}</td>
                <td>{patientName(t.patient_id)}</td>
                <td>{t.task_type}</td>
                <td>{qualName(t.required_qualification_id)}</td>
                <td>{t.window_start} → {t.window_end}</td>
                <td><span className={`badge ${PRIORITY_COLORS[t.priority]}`}>{t.priority}</span></td>
                <td>{t.task_mode}</td>
                <td><span className={t.is_assigned ? 'badge-success' : 'badge-warn'}>{t.is_assigned ? '✅ Assigned' : '⏳ Pending'}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
