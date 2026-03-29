import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Navbar from './components/Navbar'

import Login    from './pages/Login'
import Register from './pages/Register'

// Admin pages
import AdminDashboard   from './pages/admin/Dashboard'
import StaffManagement  from './pages/admin/StaffManagement'
import PatientManagement from './pages/admin/PatientManagement'
import TaskManagement   from './pages/admin/TaskManagement'
import AlertsManagement from './pages/admin/AlertsManagement'
import EngineControl    from './pages/admin/EngineControl'
import ScheduleImport  from './pages/admin/ScheduleImport'

// Staff pages
import MySchedule from './pages/staff/MySchedule'
import MyProfile  from './pages/staff/MyProfile'

// Patient pages
import PatientTasks from './pages/patient/PatientTasks'

function Unauthorized() {
  return (
    <div className="page" style={{ textAlign: 'center', marginTop: 80 }}>
      <h1>🚫 Access Denied</h1>
      <p>You do not have permission to view this page.</p>
    </div>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Navbar />
        <Routes>
          {/* Public */}
          <Route path="/login"        element={<Login />} />
          <Route path="/register"     element={<Register />} />
          <Route path="/unauthorized" element={<Unauthorized />} />
          <Route path="/"             element={<Navigate to="/login" replace />} />

          {/* ── ADMIN routes ── */}
          <Route path="/admin/dashboard"  element={<ProtectedRoute allowedRoles={['admin']}><AdminDashboard /></ProtectedRoute>} />
          <Route path="/admin/staff"      element={<ProtectedRoute allowedRoles={['admin']}><StaffManagement /></ProtectedRoute>} />
          <Route path="/admin/patients"   element={<ProtectedRoute allowedRoles={['admin']}><PatientManagement /></ProtectedRoute>} />
          <Route path="/admin/tasks"      element={<ProtectedRoute allowedRoles={['admin']}><TaskManagement /></ProtectedRoute>} />
          <Route path="/admin/alerts"     element={<ProtectedRoute allowedRoles={['admin']}><AlertsManagement /></ProtectedRoute>} />
          <Route path="/admin/engine"     element={<ProtectedRoute allowedRoles={['admin']}><EngineControl /></ProtectedRoute>} />
          <Route path="/admin/schedule-import" element={<ProtectedRoute allowedRoles={['admin']}><ScheduleImport /></ProtectedRoute>} />

          {/* ── STAFF routes ── */}
          <Route path="/staff/schedule" element={<ProtectedRoute allowedRoles={['staff', 'admin']}><MySchedule /></ProtectedRoute>} />
          <Route path="/staff/profile"  element={<ProtectedRoute allowedRoles={['staff', 'admin']}><MyProfile /></ProtectedRoute>} />

          {/* ── PATIENT routes ── */}
          <Route path="/patient/tasks"  element={<ProtectedRoute allowedRoles={['patient', 'admin']}><PatientTasks /></ProtectedRoute>} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
