import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import * as learningApi from '../api/learning'
import type { Favorite, Trace, UserStats } from '../api/learning'

const ITEM_ZH: Record<string, string> = { herb: '中药', formula: '方剂', syndrome: '证型' }
const ACTION_ZH: Record<string, string> = {
  consult: 'AI 问诊',
  diagnose: '辨证',
  recognize: '草药识别',
  favorite: '收藏',
}

function SectionCard({ title, icon, children }: { title: string; icon: string; children: React.ReactNode }) {
  return (
    <div className="bg-tcm-card border border-tcm-border rounded-2xl p-5 tcm-card animate-fade-in">
      <h2 className="text-base font-bold text-tcm-brown mb-4 flex items-center gap-2">
        <span className="text-tcm-red">{icon}</span>{title}
      </h2>
      {children}
    </div>
  )
}

function fmtTime(iso: string) {
  const d = new Date(iso)
  return `${d.getMonth() + 1}/${d.getDate()} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

export default function LearningPage() {
  const { isLoggedIn } = useAuth()
  const [tab, setTab] = useState<'favorites' | 'traces' | 'stats'>('favorites')
  const [favorites, setFavorites] = useState<Favorite[]>([])
  const [traces, setTraces] = useState<Trace[]>([])
  const [stats, setStats] = useState<UserStats | null>(null)
  const [error, setError] = useState('')

  const loadFavorites = useCallback(async () => {
    try { setFavorites((await learningApi.listFavorites()).favorites) } catch { setFavorites([]) }
  }, [])

  useEffect(() => {
    if (!isLoggedIn) return
    loadFavorites()
    learningApi.listTraces(50).then(setTraces).catch(() => setTraces([]))
    learningApi.getMyStats().then(setStats).catch(() => setStats(null))
  }, [isLoggedIn, loadFavorites])

  const removeFav = async (id: number) => {
    try {
      await learningApi.removeFavorite(id)
      setFavorites((prev) => prev.filter((f) => f.id !== id))
      if (stats) setStats({ ...stats, favorites: Math.max(0, stats.favorites - 1) })
    } catch (e: any) {
      setError(e.response?.data?.detail || '删除失败')
    }
  }

  if (!isLoggedIn) {
    return (
      <div className="text-center py-20">
        <p className="text-4xl mb-3">🔒</p>
        <p className="text-tcm-brown font-medium">请先登录</p>
        <p className="text-sm text-tcm-brown-light mt-1">登录后查看收藏、学习轨迹与个人统计</p>
      </div>
    )
  }

  const tabs = [
    { key: 'favorites' as const, label: '⭐ 我的收藏', icon: '⭐' },
    { key: 'traces' as const, label: '📈 学习轨迹', icon: '📈' },
    { key: 'stats' as const, label: '📊 个人统计', icon: '📊' },
  ]

  return (
    <div className="max-w-4xl mx-auto px-4 py-8 space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-tcm-brown inline-block page-title">📚 学习中心</h1>
        <p className="text-sm text-tcm-brown-light mt-4">收藏 · 学习轨迹 · 个人学习统计</p>
      </div>

      <div className="flex justify-center gap-2">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`px-4 py-2 rounded-xl text-sm font-medium transition-all border ${
              tab === t.key
                ? 'bg-tcm-red text-white border-tcm-red shadow'
                : 'bg-tcm-card text-tcm-brown border-tcm-border hover:border-tcm-red'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {error && <div className="text-center text-sm text-tcm-red">{error}</div>}

      {tab === 'favorites' && (
        <SectionCard title="我的收藏" icon="⭐">
          {favorites.length === 0 ? (
            <p className="text-sm text-tcm-brown-light">还没有收藏 —— 在「辨证论治」结果卡点 ☆ 即可收藏证型/方剂/中药。</p>
          ) : (
            <ul className="space-y-2">
              {favorites.map((f) => (
                <li key={f.id} className="flex items-center justify-between bg-tcm-bg rounded-xl px-4 py-2.5">
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="text-xs px-2 py-0.5 rounded-full bg-tcm-red/10 text-tcm-red shrink-0">
                      {ITEM_ZH[f.item_type] || f.item_type}
                    </span>
                    <span className="text-sm text-tcm-brown font-medium truncate">{f.item_name}</span>
                    <span className="text-[10px] text-tcm-brown-light hidden sm:inline">{fmtTime(f.created_at)}</span>
                  </div>
                  <button onClick={() => removeFav(f.id)} className="text-xs text-tcm-brown-light hover:text-tcm-red shrink-0 ml-2">
                    取消收藏
                  </button>
                </li>
              ))}
            </ul>
          )}
        </SectionCard>
      )}

      {tab === 'traces' && (
        <SectionCard title="学习轨迹" icon="📈">
          {traces.length === 0 ? (
            <p className="text-sm text-tcm-brown-light">暂无记录 —— 去问诊、辨证或识别一次草药吧。</p>
          ) : (
            <ul className="space-y-1.5">
              {traces.map((t) => (
                <li key={t.id} className="flex items-center gap-3 text-sm border-b border-tcm-border/50 py-1.5 last:border-0">
                  <span className="text-xs px-2 py-0.5 rounded-full bg-tcm-gold/15 text-tcm-gold shrink-0 w-20 text-center">
                    {ACTION_ZH[t.action] || t.action}
                  </span>
                  <span className="text-tcm-brown truncate flex-1">
                    {t.target ? (ITEM_ZH[t.target_type ?? ''] ? `${ITEM_ZH[t.target_type!]} · ` : '') + t.target : '—'}
                  </span>
                  <span className="text-[10px] text-tcm-brown-light shrink-0">{fmtTime(t.created_at)}</span>
                </li>
              ))}
            </ul>
          )}
        </SectionCard>
      )}

      {tab === 'stats' && (
        <SectionCard title="个人统计" icon="📊">
          {!stats ? (
            <p className="text-sm text-tcm-brown-light">加载中…</p>
          ) : (
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
              {[
                { label: '收藏', value: stats.favorites, color: 'text-tcm-red' },
                { label: 'AI 问诊', value: stats.consultations, color: 'text-tcm-brown' },
                { label: '辨证次数', value: stats.diagnoses, color: 'text-tcm-gold' },
                { label: '识别次数', value: stats.recognitions, color: 'text-tcm-green' },
                { label: '总学习次数', value: stats.total_traces, color: 'text-tcm-brown' },
              ].map((s) => (
                <div key={s.label} className="bg-tcm-bg rounded-xl px-3 py-3 text-center">
                  <div className={`text-2xl font-bold ${s.color}`}>{s.value}</div>
                  <div className="text-[10px] text-tcm-brown-light mt-1">{s.label}</div>
                </div>
              ))}
            </div>
          )}
        </SectionCard>
      )}
    </div>
  )
}
