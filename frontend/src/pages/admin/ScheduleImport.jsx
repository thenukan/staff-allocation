import { useEffect, useState } from 'react'
import api from '../../api'

export default function ScheduleImport() {
  const [carePlanPdf, setCarePlanPdf] = useState(null)
  const [workOrderPdf, setWorkOrderPdf] = useState(null)
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [autoAssign, setAutoAssign] = useState(true)
  const [loading, setLoading] = useState(false)
  const [step, setStep] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [savedRecords, setSavedRecords] = useState([])
  const [viewingRecord, setViewingRecord] = useState(null)

  useEffect(() => {
    loadRecords()
  }, [])

  const loadRecords = () => {
    api.get('/schedule/records').then(r => setSavedRecords(r.data)).catch(() => {})
  }

  const viewRecord = async (id) => {
    try {
      const { data } = await api.get(`/schedule/records/${id}`)
      setViewingRecord({ ...data, parsed: JSON.parse(data.schedule_json) })
    } catch {
      setError('Failed to load schedule record')
    }
  }

  const canExtract = carePlanPdf && workOrderPdf && startDate && endDate

  const handleImport = async () => {
    if (!canExtract) return
    setLoading(true)
    setError('')
    setResult(null)
    setStep('Uploading PDFs and extracting data...')

    try {
      const formData = new FormData()
      formData.append('care_plan_pdf', carePlanPdf)
      formData.append('work_order_pdf', workOrderPdf)

      const params = new URLSearchParams()
      params.set('start_date', startDate)
      params.set('end_date', endDate)
      params.set('auto_assign', autoAssign)

      const { data } = await api.post(
        `/schedule/upload-pdfs?${params.toString()}`,
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
          timeout: 600000, // 10 min — LLM extraction can be slow
        }
      )
      setResult(data)
      setStep('')
      loadRecords()
    } catch (err) {
      setError(err.response?.data?.detail || 'Import failed. Check server logs for details.')
      setStep('')
    } finally {
      setLoading(false)
    }
  }

  const reset = () => {
    setCarePlanPdf(null)
    setWorkOrderPdf(null)
    setStartDate('')
    setEndDate('')
    setResult(null)
    setError('')
    setStep('')
    setViewingRecord(null)
    // Reset file inputs
    document.querySelectorAll('input[type="file"]').forEach(el => { el.value = '' })
  }

  return (
    <div className="page">
      <h1>Schedule Import</h1>
      <p className="subtitle">
        Upload a Care Plan PDF and a Work Order PDF. The system will extract data, generate a schedule, create tasks, and optionally assign staff.
      </p>

      {error && <div className="alert alert-error">{error}</div>}

      {!result && (
        <>
          {/* ── Step 1: Upload PDFs ── */}
          <div className="card">
            <h2>1. Upload Documents</h2>
            <div className="form-grid">
              <div>
                <label style={{ display: 'block', marginBottom: 4, fontWeight: 600 }}>Care Plan PDF *</label>
                <input
                  type="file"
                  accept=".pdf"
                  onChange={e => setCarePlanPdf(e.target.files[0] || null)}
                />
                {carePlanPdf && <span style={{ color: '#059669', fontSize: 13, marginLeft: 8 }}>✓ {carePlanPdf.name}</span>}
              </div>
              <div>
                <label style={{ display: 'block', marginBottom: 4, fontWeight: 600 }}>Work Order PDF *</label>
                <input
                  type="file"
                  accept=".pdf"
                  onChange={e => setWorkOrderPdf(e.target.files[0] || null)}
                />
                {workOrderPdf && <span style={{ color: '#059669', fontSize: 13, marginLeft: 8 }}>✓ {workOrderPdf.name}</span>}
              </div>
            </div>
          </div>

          {/* ── Step 2: Date Range ── */}
          <div className="card">
            <h2>2. Schedule Period</h2>
            <div className="form-grid">
              <div>
                <label style={{ display: 'block', marginBottom: 4, fontWeight: 600 }}>Start Date *</label>
                <input
                  type="date"
                  value={startDate}
                  onChange={e => setStartDate(e.target.value)}
                  required
                  style={{ width: '100%', padding: '8px 12px' }}
                />
              </div>
              <div>
                <label style={{ display: 'block', marginBottom: 4, fontWeight: 600 }}>End Date *</label>
                <input
                  type="date"
                  value={endDate}
                  onChange={e => setEndDate(e.target.value)}
                  required
                  style={{ width: '100%', padding: '8px 12px' }}
                />
              </div>
            </div>
          </div>

          {/* ── Step 3: Config ── */}
          <div className="card">
            <h2>3. Import Settings</h2>
            <div className="form-grid">
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <input
                  type="checkbox"
                  id="autoAssign"
                  checked={autoAssign}
                  onChange={e => setAutoAssign(e.target.checked)}
                />
                <label htmlFor="autoAssign" style={{ fontWeight: 600 }}>Auto-assign staff after import</label>
              </div>
              <p style={{ color: '#666', fontSize: 13, margin: 0 }}>
                Qualifications are automatically selected by the AI based on each task's description.
              </p>
            </div>
          </div>

          {/* ── Submit ── */}
          <div style={{ marginTop: 20 }}>
            <button className="btn-primary btn-large" onClick={handleImport} disabled={loading || !canExtract}>
              {loading ? `⚙️ ${step || 'Processing...'}` : '📥 Extract & Import Schedule'}
            </button>
            {!canExtract && !loading && (
              <p style={{ color: '#888', marginTop: 8, fontSize: 13 }}>
                Please upload both PDFs and set the date range.
              </p>
            )}
          </div>
        </>
      )}

      {/* ── Results ── */}
      {result && (
        <>
          <div className="card">
            <h2>Import Result</h2>
            <div className="stats-grid">
              <div className="stat-card success">
                <div className="stat-num">{result.tasks_created}</div>
                <div className="stat-label">Tasks Created</div>
              </div>
              <div className="stat-card">
                <div className="stat-num" style={{ fontSize: '1rem' }}>{result.patient_name}</div>
                <div className="stat-label">Patient (ID: {result.patient_id})</div>
              </div>
              <div className="stat-card">
                <div className="stat-num" style={{ fontSize: '1rem' }}>{result.customer_ssn}</div>
                <div className="stat-label">SSN</div>
              </div>
            </div>

            {result.tasks?.length > 0 && (
              <>
                <h3 style={{ marginTop: 24 }}>Created Tasks</h3>
                <table className="table">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Task</th>
                      <th>Mode</th>
                      <th>Priority</th>
                      <th>Window</th>
                      <th>Double Staff</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.tasks.map((t, i) => (
                      <tr key={i}>
                        <td>{t.date}</td>
                        <td>{t.task_name}</td>
                        <td>{t.task_mode}</td>
                        <td>{t.priority}</td>
                        <td>{t.window_start?.split(' ')[1]} → {t.window_end?.split(' ')[1]}</td>
                        <td>{t.double_staffing ? '✅ Yes' : '—'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </>
            )}
          </div>

          {result.assignment_result && (
            <div className="card">
              <h2>Assignment Result</h2>
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-num">{result.assignment_result.total_tasks_processed}</div>
                  <div className="stat-label">Tasks Processed</div>
                </div>
                <div className="stat-card success">
                  <div className="stat-num">{result.assignment_result.assigned}</div>
                  <div className="stat-label">Assigned</div>
                </div>
                <div className="stat-card danger">
                  <div className="stat-num">{result.assignment_result.alerts_created}</div>
                  <div className="stat-label">Alerts Created</div>
                </div>
              </div>

              {result.assignment_result.details?.length > 0 && (
                <>
                  <h3 style={{ marginTop: 24 }}>Assignment Details</h3>
                  <table className="table">
                    <thead>
                      <tr>
                        <th>Task ID</th>
                        <th>Type</th>
                        <th>Priority</th>
                        <th>Mode</th>
                        <th>Status</th>
                        <th>Assigned To</th>
                        <th>Match</th>
                        <th>Time</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.assignment_result.details.map((d, i) => (
                        <tr key={i}>
                          <td>#{d.task_id}</td>
                          <td>{d.task_type}</td>
                          <td>{d.priority}</td>
                          <td>{d.task_mode}</td>
                          <td>
                            {d.status === 'assigned'
                              ? <span className="badge-success">✅ Assigned</span>
                              : <span className="badge-danger">⚠️ {d.reason}</span>}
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
                </>
              )}
            </div>
          )}

          <div style={{ marginTop: 20, textAlign: 'center' }}>
            <button className="btn-primary" onClick={reset}>
              Import Another Schedule
            </button>
          </div>
        </>
      )}

      {/* ── Viewing a saved schedule record ── */}
      {viewingRecord && (
        <div className="card" style={{ marginTop: 24 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2>Schedule Record #{viewingRecord.id}</h2>
            <button className="btn-secondary" onClick={() => setViewingRecord(null)}>Close</button>
          </div>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-num" style={{ fontSize: '1.1rem' }}>{viewingRecord.customer_name}</div>
              <div className="stat-label">Patient</div>
            </div>
            <div className="stat-card">
              <div className="stat-num" style={{ fontSize: '1.1rem' }}>{viewingRecord.customer_ssn}</div>
              <div className="stat-label">SSN</div>
            </div>
            <div className="stat-card">
              <div className="stat-num">{viewingRecord.total_tasks}</div>
              <div className="stat-label">Tasks</div>
            </div>
          </div>
          <p style={{ marginTop: 8, color: '#666' }}>
            Period: <strong>{viewingRecord.start_date}</strong> → <strong>{viewingRecord.end_date}</strong>
          </p>

          {viewingRecord.parsed?.schedule_by_day && (
            <table className="table" style={{ marginTop: 16 }}>
              <thead>
                <tr><th>Date</th><th>Tasks</th><th>Total Minutes</th><th>Double Staffing</th></tr>
              </thead>
              <tbody>
                {Object.entries(viewingRecord.parsed.schedule_by_day).map(([date, tasks]) => (
                  <tr key={date}>
                    <td>{date}</td>
                    <td>{tasks.length}</td>
                    <td>{tasks.reduce((s, t) => s + (t.duration_minutes || 0), 0)}</td>
                    <td>{tasks.filter(t => t.requires_double_staffing).length || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}

          {viewingRecord.parsed?.scheduling_summary && (
            <div style={{ marginTop: 16, padding: 12, background: '#f0f9ff', borderRadius: 8, fontSize: 14, lineHeight: 1.6 }}>
              <strong>Summary:</strong> {viewingRecord.parsed.scheduling_summary}
            </div>
          )}
        </div>
      )}

      {/* ── Saved Schedule Records ── */}
      {savedRecords.length > 0 && (
        <div className="card" style={{ marginTop: 24 }}>
          <h2>Saved Schedule Records ({savedRecords.length})</h2>
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Patient</th>
                <th>SSN</th>
                <th>Period</th>
                <th>Tasks</th>
                <th>Imported</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {savedRecords.map(r => (
                <tr key={r.id}>
                  <td>#{r.id}</td>
                  <td>{r.customer_name}</td>
                  <td>{r.customer_ssn}</td>
                  <td>{r.start_date} → {r.end_date}</td>
                  <td>{r.total_tasks}</td>
                  <td>{r.imported_at?.split(' ')[0] || '—'}</td>
                  <td>
                    <button className="btn-sm" onClick={() => viewRecord(r.id)}>View</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
