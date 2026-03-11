import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api from '../api'

const ROLES = ['staff', 'patient', 'admin']

export default function Register() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    username:   '',
    email:      '',
    password:   '',
    confirm:    '',
    role:       'staff',
    staff_id:   '',
    patient_id: '',
  })
  const [error,   setError]   = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(false)

  const set = (field) => (e) => setForm({ ...form, [field]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess('')

    if (form.password !== form.confirm) {
      setError('Passwords do not match')
      return
    }
    if (form.password.length < 6) {
      setError('Password must be at least 6 characters')
      return
    }

    setLoading(true)
    try {
      const payload = {
        username: form.username.trim(),
        email:    form.email.trim(),
        password: form.password,
        role:     form.role,
      }
      if (form.role === 'staff'   && form.staff_id)   payload.staff_id   = parseInt(form.staff_id)
      if (form.role === 'patient' && form.patient_id) payload.patient_id = parseInt(form.patient_id)

      await api.post('/auth/register', payload)
      setSuccess('Account created! Redirecting to login…')
      setTimeout(() => navigate('/login'), 1500)
    } catch (err) {
      if (!err.response) {
        setError('Cannot connect to server. Make sure the backend is running on port 8000.')
      } else {
        const detail = err.response?.data?.detail
        if (typeof detail === 'string') {
          setError(detail)
        } else if (Array.isArray(detail)) {
          setError(detail.map(d => d.msg || JSON.stringify(d)).join('; '))
        } else {
          setError(`Server error ${err.response.status}. Check the backend console for details.`)
        }
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-page">
      <div className="login-card" style={{ maxWidth: 460 }}>
        <h1>🏥 Healthcare Staff Allocation</h1>
        <h2>Create Account</h2>
        <p className="subtitle">Fill in the details below to register</p>

        {error   && <div className="alert alert-error">{error}</div>}
        {success && <div className="alert alert-success">{success}</div>}

        <form onSubmit={handleSubmit}>
          {/* Username */}
          <div className="form-group" style={{ marginBottom: 12 }}>
            <label>Username <span style={{ color: '#e53e3e' }}>*</span></label>
            <input
              type="text"
              value={form.username}
              onChange={set('username')}
              placeholder="e.g. john_doe"
              required
            />
          </div>

          {/* Email */}
          <div className="form-group" style={{ marginBottom: 12 }}>
            <label>Email <span style={{ color: '#e53e3e' }}>*</span></label>
            <input
              type="email"
              value={form.email}
              onChange={set('email')}
              placeholder="e.g. john@example.com"
              required
            />
          </div>

          {/* Role */}
          <div className="form-group" style={{ marginBottom: 12 }}>
            <label>Role <span style={{ color: '#e53e3e' }}>*</span></label>
            <select value={form.role} onChange={set('role')}>
              {ROLES.map(r => (
                <option key={r} value={r}>{r.charAt(0).toUpperCase() + r.slice(1)}</option>
              ))}
            </select>
          </div>

          {/* Conditional link IDs */}
          {form.role === 'staff' && (
            <div className="form-group" style={{ marginBottom: 12 }}>
              <label>Staff ID <span style={{ color: '#718096', fontSize: '.8rem' }}>(optional — links to staff record)</span></label>
              <input
                type="number"
                min="1"
                value={form.staff_id}
                onChange={set('staff_id')}
                placeholder="Leave blank if not assigned"
              />
            </div>
          )}
          {form.role === 'patient' && (
            <div className="form-group" style={{ marginBottom: 12 }}>
              <label>Patient ID <span style={{ color: '#718096', fontSize: '.8rem' }}>(optional — links to patient record)</span></label>
              <input
                type="number"
                min="1"
                value={form.patient_id}
                onChange={set('patient_id')}
                placeholder="Leave blank if not assigned"
              />
            </div>
          )}

          {/* Password */}
          <div className="form-group" style={{ marginBottom: 12 }}>
            <label>Password <span style={{ color: '#e53e3e' }}>*</span></label>
            <input
              type="password"
              value={form.password}
              onChange={set('password')}
              placeholder="Min 6 characters"
              required
            />
          </div>

          {/* Confirm */}
          <div className="form-group" style={{ marginBottom: 16 }}>
            <label>Confirm Password <span style={{ color: '#e53e3e' }}>*</span></label>
            <input
              type="password"
              value={form.confirm}
              onChange={set('confirm')}
              placeholder="Re-enter password"
              required
            />
          </div>

          <button
            type="submit"
            className="btn-primary"
            style={{ width: '100%', padding: '10px', fontSize: '1rem' }}
            disabled={loading}
          >
            {loading ? 'Creating account…' : 'Sign Up'}
          </button>
        </form>

        <p style={{ textAlign: 'center', marginTop: 18, fontSize: '.9rem', color: '#4a5568' }}>
          Already have an account?{' '}
          <Link to="/login" style={{ color: '#1a56db', fontWeight: 600 }}>Sign In</Link>
        </p>

        <div className="login-roles" style={{ marginTop: 16 }}>
          <span className="role-badge role-admin">Admin</span>
          <span className="role-badge role-staff">Staff</span>
          <span className="role-badge role-patient">Patient</span>
        </div>
      </div>
    </div>
  )
}
