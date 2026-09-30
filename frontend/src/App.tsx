import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import RequireAuth from './components/RequireAuth'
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
        {/* 登录页独立于应用壳层：不渲染侧边栏，也不受鉴权守卫影响 */}
        <Route path="/login" element={<LoginPage />} />

        {/* 功能页统一包在鉴权守卫 + 应用壳内 */}
        <Route
          element={
            <RequireAuth>
              <Layout />
            </RequireAuth>
          }
        >
          <Route path="/consultation" element={<ConsultationPage />} />
          <Route path="/herb" element={<HerbPage />} />
          <Route path="/graph" element={<GraphPage />} />
          <Route path="/syndrome" element={<SyndromePage />} />
          <Route path="/learning" element={<LearningPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
        </Route>

        <Route path="*" element={<Navigate to="/consultation" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
