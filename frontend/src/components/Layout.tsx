import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export default function Layout() {
  const { isLoggedIn, username, logout } = useAuth()
  const loc = useLocation()

  const navClass = (path: string) =>
    `px-4 py-2 rounded-lg text-sm font-medium transition-all duration-300 ${
      loc.pathname === path
        ? 'bg-tcm-red text-white shadow-md shadow-tcm-red/20'
        : 'text-tcm-brown hover:bg-tcm-red/10 hover:text-tcm-red'
    }`

  return (
    <div className="min-h-screen flex flex-col">
      {/* Top decorative line */}
      <div className="h-1 bg-gradient-to-r from-tcm-red via-tcm-gold to-tcm-red" />

      {/* Header */}
      <header className="sticky top-0 z-50 bg-tcm-card/95 backdrop-blur-sm border-b border-tcm-border/50 shadow-sm">
        <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
          {/* Logo — seal stamp style */}
          <Link to="/" className="flex items-center gap-2.5 group">
            <span className="seal w-9 h-9 text-lg">医</span>
            <div className="flex flex-col leading-tight">
              <span className="text-base font-bold text-tcm-brown">中医智能问诊</span>
              <span className="text-[10px] text-tcm-brown-light -mt-0.5">TCM Consultation Platform</span>
            </div>
          </Link>

          {/* Navigation */}
          <nav className="flex gap-1.5">
            <Link to="/consultation" className={navClass('/consultation')}>
              🩺 模拟问诊
            </Link>
            <Link to="/herb" className={navClass('/herb')}>
              🌿 草药识别
            </Link>
            <Link to="/graph" className={navClass('/graph')}>
              🕸️ 知识图谱
            </Link>
            <Link to="/syndrome" className={navClass('/syndrome')}>
              🩺 辨证论治
            </Link>
            <Link to="/learning" className={navClass('/learning')}>
              📚 学习中心
            </Link>
            <Link to="/dashboard" className={navClass('/dashboard')}>
              📊 数据大屏
            </Link>
          </nav>

          {/* User area */}
          <div className="flex items-center gap-3">
            {isLoggedIn ? (
              <>
                <span className="text-xs px-2 py-0.5 rounded-full bg-tcm-red/10 text-tcm-red font-medium hidden sm:inline">
                  {username}
                </span>
                <button
                  onClick={logout}
                  className="text-xs text-tcm-brown-light hover:text-tcm-red transition-colors border border-tcm-border rounded-lg px-3 py-1.5 hover:border-tcm-red"
                >
                  退出登录
                </button>
              </>
            ) : (
              <Link to="/login" className="btn-primary text-sm py-1.5 px-5">登录</Link>
            )}
          </div>
        </div>
      </header>

      {/* Content */}
      <main className="flex-1 animate-fade-in">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="relative overflow-hidden">
        <div className="h-0.5 bg-gradient-to-r from-transparent via-tcm-border to-transparent" />
        <div className="text-center py-3 text-xs text-tcm-brown-light/70">
          中医药智能问诊与学习平台 · 传承经典 · 智问医道 · 仅供学术参考
        </div>
      </footer>
    </div>
  )
}
