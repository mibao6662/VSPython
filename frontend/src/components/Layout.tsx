import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

/** 一级导航 —— 顺序即侧栏顺序 */
const NAV = [
  { to: '/consultation', icon: '🩺', label: '模拟问诊' },
  { to: '/syndrome', icon: '🧭', label: '辨证论治' },
  { to: '/graph', icon: '🕸️', label: '知识图谱' },
  { to: '/herb', icon: '🌿', label: '草药识别' },
  { to: '/learning', icon: '📚', label: '学习中心' },
  { to: '/dashboard', icon: '📊', label: '数据大屏' },
]

export default function Layout() {
  const { username, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="flex h-screen overflow-hidden bg-tcm-bg">
      {/* ── 侧边栏 ─────────────────────────────── */}
      <aside className="flex w-56 shrink-0 flex-col border-r border-tcm-border bg-tcm-card">
        <div className="h-1 shrink-0 bg-gradient-to-r from-tcm-red via-tcm-gold to-tcm-red" />

        {/* 品牌区 */}
        <div className="flex items-center gap-2.5 px-4 py-4">
          <span className="seal h-9 w-9 text-lg">医</span>
          <div className="flex min-w-0 flex-col leading-tight">
            <span className="truncate text-sm font-bold text-tcm-brown">中医智能问诊</span>
            <span className="truncate text-[10px] text-tcm-brown-light">TCM Platform</span>
          </div>
        </div>

        {/* 导航 */}
        <nav className="flex-1 space-y-1 overflow-y-auto px-2.5 py-1">
          {NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-2.5 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? 'bg-tcm-red text-white shadow-sm shadow-tcm-red/25'
                    : 'text-tcm-brown hover:bg-tcm-red/10 hover:text-tcm-red'
                }`
              }
            >
              <span className="w-5 shrink-0 text-center text-base leading-none">{item.icon}</span>
              <span className="truncate">{item.label}</span>
            </NavLink>
          ))}
        </nav>

        {/* 用户区 */}
        <div className="shrink-0 border-t border-tcm-border/70 px-3 py-3">
          {username && (
            <div className="mb-2 flex items-center gap-2 px-1">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-tcm-red/10 text-[11px] font-bold text-tcm-red">
                {username.slice(0, 1).toUpperCase()}
              </span>
              <span className="truncate text-xs text-tcm-brown" title={username}>
                {username}
              </span>
            </div>
          )}
          <button
            onClick={handleLogout}
            className="w-full rounded-lg border border-tcm-border px-3 py-1.5 text-xs text-tcm-brown-light transition-colors hover:border-tcm-red hover:text-tcm-red"
          >
            退出登录
          </button>
        </div>
      </aside>

      {/* ── 内容区（滚动由各页面自行接管）────────── */}
      <main className="min-h-0 min-w-0 flex-1">
        <Outlet />
      </main>
    </div>
  )
}
