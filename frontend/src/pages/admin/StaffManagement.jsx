import { useEffect, useState } from 'react'
import api from '../../api'

export default function StaffManagement() {
  const [staffList, setStaffList] = useState([])
  const [form, setForm] = useState({ staff_id: '', full_name: '', email: '', phone: '', latitude: '', longitude: '' })
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')

  const load = () => api.get('/staff/').then(r => setStaffList(r.data))
  useEffect(() => { load() }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const payload = { ...form, latitude: parseFloat(form.latitude) || null, longitude: parseFloat(form.longitude) || null }
      if (editing) {
        await api.put(`/staff/${editing}`, payload)
        setEditing(null)
      } else {
        await api.post('/staff/', payload)
      }
      setForm({ staff_id: '', full_name: '', email: '', phone: '', latitude: '', longitude: '' })
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Error saving staff')
    }
  }

  const startEdit = (s) => {
    setEditing(s.id)
    setForm({ staff_id: s.staff_id, full_name: s.full_name, email: s.email || '', phone: s.phone || '', latitude: s.latitude || '', longitude: s.longitude || '' })
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this staff member?')) return
    await api.delete(`/staff/${id}`)
    load()
  }

  return (
    <div className="page">
      <h1>Staff Management</h1>
      {error && <div className="alert alert-error">{error}</div>}

      <div className="card">
        <h2>{editing ? 'Edit Staff' : 'Add New Staff'}</h2>
        <form onSubmit={handleSubmit} className="form-grid">
          <input placeholder="Staff ID (e.g. STAFF-008)" value={form.staff_id} onChange={e => setForm({ ...form, staff_id: e.target.value })} required disabled={!!editing} />
          <input placeholder="Full Name" value={form.full_name} onChange={e => setForm({ ...form, full_name: e.target.value })} required />
          <input placeholder="Email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} />
          <input placeholder="Phone" value={form.phone} onChange={e => setForm({ ...form, phone: e.target.value })} />
          <input placeholder="Latitude" value={form.latitude} onChange={e => setForm({ ...form, latitude: e.target.value })} />
          <input placeholder="Longitude" value={form.longitude} onChange={e => setForm({ ...form, longitude: e.target.value })} />
          <div className="form-actions">
            <button type="submit" className="btn-primary">{editing ? 'Update' : 'Add Staff'}</button>
            {editing && <button type="button" className="btn-secondary" onClick={() => setEditing(null)}>Cancel</button>}
          </div>
        </form>
      </div>

      <div className="card">
        <h2>All Staff ({staffList.length})</h2>
        <table className="table">
          <thead>
            <tr><th>ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Status</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {staffList.map(s => (
              <tr key={s.id}>
                <td>{s.staff_id}</td>
                <td>{s.full_name}</td>
                <td>{s.email}</td>
                <td>{s.phone}</td>
                <td><span className={s.is_active ? 'badge-success' : 'badge-danger'}>{s.is_active ? 'Active' : 'Inactive'}</span></td>
                <td>
                  <button className="btn-sm" onClick={() => startEdit(s)}>Edit</button>
                  <button className="btn-sm btn-danger" onClick={() => handleDelete(s.id)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
