import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import LoginPage from './pages/LoginPage'
import ConsultationPage from './pages/ConsultationPage'
import HerbPage from './pages/HerbPage'
import GraphPage from './pages/GraphPage'
import SyndromePage from './pages/SyndromePage'
import LearningPage from './pages/LearningPage'
import DashboardPage from './pages/DashboardPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/consultation" element={<ConsultationPage />} />
          <Route path="/herb" element={<HerbPage />} />
          <Route path="/graph" element={<GraphPage />} />
          <Route path="/syndrome" element={<SyndromePage />} />
          <Route path="/learning" element={<LearningPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="*" element={<Navigate to="/consultation" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
