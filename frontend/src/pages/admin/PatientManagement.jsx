import { useEffect, useState } from 'react'
import api from '../../api'

export default function PatientManagement() {
  const [patients, setPatients] = useState([])
  const [form, setForm] = useState({ sin_id: '', full_name: '', date_of_birth: '', address: '', phone: '', latitude: '', longitude: '', medical_notes: '' })
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')

  const load = () => api.get('/patients/').then(r => setPatients(r.data))
  useEffect(() => { load() }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const payload = { ...form, latitude: parseFloat(form.latitude) || null, longitude: parseFloat(form.longitude) || null }
      if (editing) {
        await api.put(`/patients/${editing}`, payload)
        setEditing(null)
      } else {
        await api.post('/patients/', payload)
      }
      setForm({ sin_id: '', full_name: '', date_of_birth: '', address: '', phone: '', latitude: '', longitude: '', medical_notes: '' })
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Error saving patient')
    }
  }

  const startEdit = (p) => {
    setEditing(p.id)
    setForm({ sin_id: p.sin_id, full_name: p.full_name, date_of_birth: p.date_of_birth || '', address: p.address || '', phone: p.phone || '', latitude: p.latitude || '', longitude: p.longitude || '', medical_notes: p.medical_notes || '' })
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this patient?')) return
    await api.delete(`/patients/${id}`)
    load()
  }

  return (
    <div className="page">
      <h1>Patient Management</h1>
      {error && <div className="alert alert-error">{error}</div>}

      <div className="card">
        <h2>{editing ? 'Edit Patient' : 'Add New Patient'}</h2>
        <form onSubmit={handleSubmit} className="form-grid">
          <input placeholder="SIN ID (e.g. P10099)" value={form.sin_id} onChange={e => setForm({ ...form, sin_id: e.target.value })} required disabled={!!editing} />
          <input placeholder="Full Name" value={form.full_name} onChange={e => setForm({ ...form, full_name: e.target.value })} required />
          <input placeholder="Date of Birth (YYYY-MM-DD)" value={form.date_of_birth} onChange={e => setForm({ ...form, date_of_birth: e.target.value })} />
          <input placeholder="Phone" value={form.phone} onChange={e => setForm({ ...form, phone: e.target.value })} />
          <input placeholder="Latitude" value={form.latitude} onChange={e => setForm({ ...form, latitude: e.target.value })} />
          <input placeholder="Longitude" value={form.longitude} onChange={e => setForm({ ...form, longitude: e.target.value })} />
          <input placeholder="Address" value={form.address} onChange={e => setForm({ ...form, address: e.target.value })} className="full-width" />
          <textarea placeholder="Medical Notes" value={form.medical_notes} onChange={e => setForm({ ...form, medical_notes: e.target.value })} className="full-width" rows={3} />
          <div className="form-actions">
            <button type="submit" className="btn-primary">{editing ? 'Update' : 'Add Patient'}</button>
            {editing && <button type="button" className="btn-secondary" onClick={() => setEditing(null)}>Cancel</button>}
          </div>
        </form>
      </div>

      <div className="card">
        <h2>All Patients ({patients.length})</h2>
        <table className="table">
          <thead>
            <tr><th>SIN ID</th><th>Name</th><th>DOB</th><th>Phone</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {patients.map(p => (
              <tr key={p.id}>
                <td>{p.sin_id}</td>
                <td>{p.full_name}</td>
                <td>{p.date_of_birth}</td>
                <td>{p.phone}</td>
                <td>
                  <button className="btn-sm" onClick={() => startEdit(p)}>Edit</button>
                  <button className="btn-sm btn-danger" onClick={() => handleDelete(p.id)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
