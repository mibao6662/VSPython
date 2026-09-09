import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import * as syndromeApi from '../api/syndrome'
import * as learningApi from '../api/learning'

// 症状标签直接派生自规则库特征并集（按证型聚类有序），
// 确保前端展示的每个症状都能被本地辨证引擎匹配，且所有证型可达。
const ALL_SYMPTOMS = [
  '恶寒重','发热轻','无汗','头身疼痛','鼻塞流涕','舌苔薄白','脉浮紧',
  '恶风','有汗','脉浮缓',
  '发热重','恶寒轻','微汗','咽喉肿痛','咳嗽','痰黄黏','舌尖红','脉浮数',
  '腹胀纳少','少气懒言','面色萎黄','大便溏薄','神疲乏力','舌淡','脉缓弱',
  '面色苍白','头晕目眩','心悸','失眠','手足麻木','脉细',
  '心悸气短','脉细弱',
  '腰膝酸软','畏寒肢冷','夜尿频多','精神不振','舌淡胖','脉沉迟',
  '头晕耳鸣','盗汗','五心烦热','舌红少苔','脉细数',
  '情志抑郁','胸胁胀满','善太息','月经不调','脉弦',
  '咳嗽痰多','痰白黏','胸闷','形体肥胖','舌苔白腻','脉滑',
  '寒热往来','口苦','咽干','目眩','胸胁苦满'
]

export default function SyndromePage() {
  const { isLoggedIn } = useAuth()
  const [selected, setSelected] = useState<string[]>([])
  const [results, setResults] = useState<syndromeApi.SyndromeResult[]>([])
  const [error, setError] = useState('')
  const [hasDiagnosed, setHasDiagnosed] = useState(false)
  // 已收藏的证型名集合（登录后加载，用于 ☆/★ 状态）
  const [favSet, setFavSet] = useState<Set<string>>(new Set())
  const [favMsg, setFavMsg] = useState('')

  useEffect(() => {
    if (!isLoggedIn) return
    learningApi.listFavorites('syndrome')
      .then(({ favorites }) => setFavSet(new Set(favorites.map((f) => f.item_name))))
      .catch(() => { /* 未登录/失败忽略 */ })
  }, [isLoggedIn])

  const toggle = (s: string) => {
    setSelected((prev) => prev.includes(s) ? prev.filter(x => x !== s) : [...prev, s])
    setHasDiagnosed(false)
    setResults([])
  }

  const toggleFav = useCallback(async (name: string) => {
    if (!isLoggedIn) {
      setFavMsg('登录后可收藏')
      setTimeout(() => setFavMsg(''), 2000)
      return
    }
    try {
      const r = await learningApi.toggleFavorite('syndrome', name)
      setFavSet((prev) => {
        const next = new Set(prev)
        if (r.favorited) next.add(name); else next.delete(name)
        return next
      })
      setFavMsg(r.favorited ? `已收藏「${name}」` : `已取消收藏「${name}」`)
    } catch (e: any) {
      setFavMsg(e.response?.data?.detail || '收藏失败')
    }
    setTimeout(() => setFavMsg(''), 2000)
  }, [isLoggedIn])

  const run = async () => {
    setError('')
    setHasDiagnosed(true)
    try {
      const res = await syndromeApi.diagnose(selected)
      setResults(res.results)
    } catch (e: any) {
      setResults([])
      setError(e.response?.data?.detail || '辨证失败')
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-10 space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-tcm-brown inline-block page-title">🩺 辨证论治</h1>
        <p className="text-sm text-tcm-brown-light mt-4">选择症状 → 本地智能辨证 → 推荐方剂</p>
      </div>

      <div className="flex flex-wrap gap-2 justify-center">
        {ALL_SYMPTOMS.map((s) => (
          <button
            key={s}
            onClick={() => toggle(s)}
            className={`px-3 py-1.5 rounded-full text-sm border transition-all ${
              selected.includes(s)
                ? 'bg-tcm-red text-white border-tcm-red shadow'
                : 'bg-tcm-card text-tcm-brown border-tcm-border hover:border-tcm-red'
            }`}
          >
            {s}
          </button>
        ))}
      </div>

      <div className="text-center">
        <button onClick={run} disabled={selected.length === 0} className="btn-primary px-8">
          开始辨证
        </button>
      </div>

      {error && <div className="text-center text-tcm-red">{error}</div>}
      {favMsg && <div className="text-center text-xs text-tcm-gold animate-fade-in">{favMsg}</div>}

      {hasDiagnosed && results.length === 0 && !error && (
        <div className="text-center text-tcm-brown-light text-sm">未匹配到明确证型，请补充更多症状</div>
      )}

      <div className="space-y-3">
        {results.map((r) => (
          <div key={r.syndrome} className="tcm-card bg-tcm-card border border-tcm-border rounded-2xl p-5">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-lg font-bold text-tcm-brown">📌 {r.syndrome}</h3>
              <div className="flex items-center gap-2">
                <span className="text-xs px-2 py-1 rounded-full bg-tcm-red/10 text-tcm-red font-medium">
                  置信度 {Math.round(r.confidence * 100)}%
                </span>
                <button
                  onClick={() => toggleFav(r.syndrome)}
                  title={favSet.has(r.syndrome) ? '取消收藏' : '收藏到学习中心'}
                  aria-label="收藏证型"
                  className={`text-xl leading-none transition-transform hover:scale-125 ${favSet.has(r.syndrome) ? 'text-tcm-gold' : 'text-tcm-brown-light'}`}
                >
                  {favSet.has(r.syndrome) ? '★' : '☆'}
                </button>
              </div>
            </div>
            <p className="text-xs text-tcm-brown-light mb-2">命中症状：{r.matched.join('、')}</p>
            {r.formulas.length > 0 && (
              <p className="text-sm text-tcm-brown"><b>推荐方剂：</b>{r.formulas.join('、')}</p>
            )}
            {r.herbs.length > 0 && (
              <p className="text-sm text-tcm-brown mt-1"><b>常用中药：</b>{r.herbs.join('、')}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
