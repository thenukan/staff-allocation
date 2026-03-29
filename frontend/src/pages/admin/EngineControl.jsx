import { useState } from 'react'
import api from '../../api'

export default function EngineControl() {
  const [result, setResult]   = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]     = useState('')

  const runEngine = async () => {
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const { data } = await api.post('/assign/run')
      setResult(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Engine run failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <h1>Assignment Engine</h1>
      <p className="subtitle">Manually trigger the automatic staff assignment engine to process all unassigned tasks.</p>

      <div className="card">
        <h2>Run Engine Now</h2>
        <p>The engine applies 9 rules in priority order (Critical → High → Medium → Low).</p>
        <button className="btn-primary btn-large" onClick={runEngine} disabled={loading}>
          {loading ? '⚙️ Running...' : '▶ Run Assignment Engine'}
        </button>
        {error && <div className="alert alert-error" style={{ marginTop: 16 }}>{error}</div>}
      </div>

      {result && (
        <div className="card">
          <h2>Run Summary</h2>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-num">{result.total_tasks_processed}</div>
              <div className="stat-label">Tasks Processed</div>
            </div>
            <div className="stat-card success">
              <div className="stat-num">{result.assigned}</div>
              <div className="stat-label">Assigned</div>
            </div>
            <div className="stat-card danger">
              <div className="stat-num">{result.alerts_created}</div>
              <div className="stat-label">Alerts Created</div>
            </div>
          </div>

          <h3 style={{ marginTop: 24 }}>Details</h3>
          <table className="table">
            <thead>
              <tr><th>Task ID</th><th>Type</th><th>Priority</th><th>Mode</th><th>Status</th><th>Assigned To</th><th>Match</th><th>Time</th></tr>
            </thead>
            <tbody>
              {result.details.map((d, i) => (
                <tr key={i}>
                  <td>#{d.task_id}</td>
                  <td>{d.task_type}</td>
                  <td>{d.priority}</td>
                  <td>{d.task_mode}</td>
                  <td>
                    {d.status === 'assigned'
                      ? <span className="badge-success">✅ Assigned</span>
                      : <span className="badge-danger">⚠️ Alert: {d.reason}</span>}
                  </td>
                  <td>{d.staff_name || '—'}</td>
                  <td>
                    {d.match_score != null
                      ? <span title={d.match_reason || ''} style={{ cursor: 'help' }}>
                          {d.match_score >= 70 ? '🟢' : d.match_score >= 40 ? '🟡' : '🔴'} {d.match_score}%
                        </span>
                      : '—'}
                  </td>
                  <td>{d.scheduled_start ? `${d.scheduled_start} → ${d.scheduled_end}` : '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
