import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/authStore'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import CreateProject from './pages/CreateProject'
import ProjectDetail from './pages/ProjectDetail'

function App() {
  const { token } = useAuthStore()

  return (
    <div className="min-h-screen bg-gray-50">
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route
          path="/"
          element={token ? <Dashboard /> : <Navigate to="/login" />}
        />
        <Route
          path="/create"
          element={token ? <CreateProject /> : <Navigate to="/login" />}
        />
        <Route
          path="/project/:id"
          element={token ? <ProjectDetail /> : <Navigate to="/login" />}
        />
      </Routes>
    </div>
  )
}

export default App
