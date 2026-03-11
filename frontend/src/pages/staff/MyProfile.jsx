import { useEffect, useState } from 'react'
import api from '../../api'
import { useAuth } from '../../context/AuthContext'

export default function MyProfile() {
  const { user } = useAuth()
  const [profile, setProfile] = useState(null)
  const [form, setForm]       = useState({ latitude: '', longitude: '', phone: '' })
  const [saved, setSaved]     = useState(false)

  useEffect(() => {
    if (user?.staff_id) {
      api.get(`/staff/${user.staff_id}`).then(r => {
        setProfile(r.data)
        setForm({ latitude: r.data.latitude || '', longitude: r.data.longitude || '', phone: r.data.phone || '' })
      })
    }
  }, [user])

  const handleSave = async (e) => {
    e.preventDefault()
    await api.put(`/staff/${user.staff_id}`, {
      latitude : parseFloat(form.latitude) || null,
      longitude: parseFloat(form.longitude) || null,
      phone    : form.phone,
    })
    setSaved(true)
    setTimeout(() => setSaved(false), 3000)
  }

  if (!profile) return <div className="loading">Loading profile...</div>

  return (
    <div className="page">
      <h1>My Profile</h1>

      <div className="card">
        <h2>{profile.full_name}</h2>
        <p><strong>Staff ID:</strong> {profile.staff_id}</p>
        <p><strong>Email:</strong> {profile.email}</p>
        <p><strong>Status:</strong> <span className={profile.is_active ? 'badge-success' : 'badge-danger'}>{profile.is_active ? 'Active' : 'Inactive'}</span></p>
      </div>

      <div className="card">
        <h2>Update Location & Contact</h2>
        {saved && <div className="alert alert-success">✅ Profile updated!</div>}
        <form onSubmit={handleSave} className="form-grid">
          <input placeholder="Phone" value={form.phone} onChange={e => setForm({ ...form, phone: e.target.value })} />
          <input placeholder="Latitude"  value={form.latitude}  onChange={e => setForm({ ...form, latitude: e.target.value })} />
          <input placeholder="Longitude" value={form.longitude} onChange={e => setForm({ ...form, longitude: e.target.value })} />
          <div className="form-actions">
            <button type="submit" className="btn-primary">Save Changes</button>
          </div>
        </form>
      </div>
    </div>
  )
}
