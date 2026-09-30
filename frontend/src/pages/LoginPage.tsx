import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

const FEATURES = [
  ['🧭', '本地辨证引擎', '规则表驱动的症状→证型推理，可解释、可离线'],
  ['🩺', 'AI 模拟问诊', '多轮望闻问切；结论由本地引擎产出，AI 只做表达'],
  ['🕸️', '知识图谱', '症状-证型-方剂-中药关系网络 + 相似方剂推荐'],
  ['🌿', '草药识别', '本地 CNN + 置信度门控，视觉大模型兜底'],
]

export default function LoginPage() {
  const { login, register, loading, error, setError } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [isRegister, setIsRegister] = useState(false)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')

  // 登录后回到被拦截的原页面（无来源时进问诊页）
  const from = (location.state as { from?: string } | null)?.from || '/consultation'

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const fn = isRegister ? register : login
    try {
      await fn(username, password)
      navigate(from, { replace: true })
    } catch { /* 错误由 useAuth 写入 error */ }
  }

  return (
    <div className="flex min-h-screen bg-tcm-bg">
      {/* ── 左侧品牌区（窄屏隐藏）────────────────── */}
      <aside className="relative hidden w-[46%] shrink-0 flex-col justify-center overflow-hidden bg-tcm-brown px-12 lg:flex">
        <div className="absolute left-0 top-0 h-1 w-full bg-gradient-to-r from-tcm-red via-tcm-gold to-tcm-red" />

        <span className="seal h-16 w-16 text-3xl">医</span>
        <h1 className="mt-6 text-3xl font-bold leading-snug text-white">
          中医药智能问诊
          <br />
          与学习平台
        </h1>
        <div className="mt-3 flex items-center gap-3">
          <span className="h-px w-8 bg-tcm-gold" />
          <p className="text-xs tracking-[0.25em] text-tcm-gold">传 承 经 典 · 智 问 医 道</p>
        </div>

        <ul className="mt-10 space-y-4">
          {FEATURES.map(([icon, name, desc]) => (
            <li key={name} className="flex gap-3">
              <span className="w-6 shrink-0 text-center text-lg leading-none">{icon}</span>
              <div className="min-w-0">
                <p className="text-sm font-semibold text-white">{name}</p>
                <p className="mt-0.5 text-xs leading-relaxed text-tcm-light">{desc}</p>
              </div>
            </li>
          ))}
        </ul>

        <p className="mt-10 text-[10px] text-tcm-light/70">
          本地推理为主 · 大模型仅做自然语言表达
        </p>
      </aside>

      {/* ── 右侧表单区 ───────────────────────────── */}
      <main className="flex flex-1 items-center justify-center px-5 py-10">
        <div className="w-full max-w-sm animate-fade-in">
          {/* 窄屏下的品牌标识 */}
          <div className="mb-8 text-center lg:hidden">
            <span className="seal mx-auto h-16 w-16 text-3xl">医</span>
            <h1 className="mt-4 text-xl font-bold text-tcm-brown">中医药智能问诊与学习平台</h1>
            <p className="mt-1.5 text-[10px] tracking-widest text-tcm-brown-light">
              传 承 经 典 · 智 问 医 道
            </p>
          </div>

          <form
            onSubmit={handleSubmit}
            className="tcm-card space-y-5 rounded-2xl border border-tcm-border bg-tcm-card p-8"
          >
            <div>
              <h2 className="text-lg font-bold text-tcm-brown">
                {isRegister ? '创建账号' : '欢迎回来'}
              </h2>
              <p className="mt-1 text-xs text-tcm-brown-light">
                {isRegister ? '注册后即可进入平台' : '请登录后使用平台功能'}
              </p>
            </div>

            {error && (
              <div className="animate-fade-in rounded-lg bg-tcm-red/90 px-3 py-2.5 text-center text-sm text-white">
                {error}
              </div>
            )}

            <div>
              <label className="mb-1.5 block text-xs font-medium text-tcm-brown-light">用户名</label>
              <input
                value={username}
                onChange={(e) => { setUsername(e.target.value); setError(null) }}
                placeholder="请输入学号或邮箱"
                className="w-full"
                autoComplete="username"
                required
              />
            </div>

            <div>
              <label className="mb-1.5 block text-xs font-medium text-tcm-brown-light">密码</label>
              <input
                type="password"
                value={password}
                onChange={(e) => { setPassword(e.target.value); setError(null) }}
                placeholder="至少 6 位密码"
                className="w-full"
                autoComplete={isRegister ? 'new-password' : 'current-password'}
                required
                minLength={6}
              />
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full py-3 text-base">
              {loading ? '处理中...' : isRegister ? '注 册 并 进 入' : '登 录'}
            </button>

            <div className="divider-tcm" />

            <p className="text-center text-xs text-tcm-brown-light">
              {isRegister ? '已有账号？' : '还没有账号？'}
              <button
                type="button"
                onClick={() => { setIsRegister(!isRegister); setError(null) }}
                className="ml-1 font-medium text-tcm-red hover:underline"
              >
                {isRegister ? '立即登录' : '注册新账号'}
              </button>
            </p>
          </form>

          <p className="mt-6 text-center text-[10px] text-tcm-brown-light/60">
            本平台仅供教学演示 · 诊断结果不构成医疗建议
          </p>
        </div>
      </main>
    </div>
  )
}
