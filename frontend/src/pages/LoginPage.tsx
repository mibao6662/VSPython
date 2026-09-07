import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export default function LoginPage() {
  const { isLoggedIn, login, register, loading, error, setError } = useAuth()
  const navigate = useNavigate()
  const [isRegister, setIsRegister] = useState(false)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')

  useEffect(() => {
    if (isLoggedIn) navigate('/consultation', { replace: true })
  }, [isLoggedIn, navigate])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const fn = isRegister ? register : login
    try {
      await fn(username, password)
      navigate('/consultation')
    } catch { /* error handled in hook */ }
  }

  return (
    <div className="min-h-[80vh] flex items-center justify-center px-4">
      <div className="w-full max-w-sm animate-fade-in">

        {/* Logo — seal stamp style */}
        <div className="text-center mb-8">
          <span className="seal w-20 h-20 text-4xl mx-auto">医</span>
          <h1 className="text-2xl font-bold text-tcm-brown mt-4">中医药智能问诊平台</h1>
          <div className="flex items-center justify-center gap-3 mt-2">
            <span className="w-8 h-px bg-tcm-border" />
            <p className="text-xs text-tcm-brown-light tracking-widest">传 承 经 典 · 智 问 医 道</p>
            <span className="w-8 h-px bg-tcm-border" />
          </div>
        </div>

        {/* Form card — paper texture feel */}
        <form
          onSubmit={handleSubmit}
          className="tcm-card bg-tcm-card border border-tcm-border rounded-2xl p-8 space-y-5"
        >
          <h2 className="text-lg font-bold text-tcm-brown text-center">
            {isRegister ? '创建账号' : '欢迎回来'}
          </h2>

          {error && (
            <div className="text-sm text-white bg-tcm-red/90 rounded-lg px-3 py-2.5 text-center animate-fade-in">
              {error}
            </div>
          )}

          <div>
            <label className="text-xs text-tcm-brown-light mb-1.5 block font-medium">用户名</label>
            <input
              value={username}
              onChange={(e) => { setUsername(e.target.value); setError(null) }}
              placeholder="请输入学号或邮箱"
              className="w-full"
              required
            />
          </div>

          <div>
            <label className="text-xs text-tcm-brown-light mb-1.5 block font-medium">密码</label>
            <input
              type="password"
              value={password}
              onChange={(e) => { setPassword(e.target.value); setError(null) }}
              placeholder="至少 6 位密码"
              className="w-full"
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
              className="text-tcm-red font-medium hover:underline ml-1"
            >
              {isRegister ? '立即登录' : '注册新账号'}
            </button>
          </p>
        </form>

        {/* Bottom hint */}
        <p className="text-center text-[10px] text-tcm-brown-light/50 mt-6">
          本平台仅供教学演示 · 诊断结果不构成医疗建议
        </p>
      </div>
    </div>
  )
}
