import { useCallback, useEffect, useState } from 'react'
import KnowledgeGraph from '../components/KnowledgeGraph'
import * as kgApi from '../api/kg'
import type { GraphData, GraphStats, SimilarFormulaResponse } from '../api/kg'

const LABEL_ZH: Record<string, string> = {
  herb: '中药',
  formula: '方剂',
  disease: '证型',
  symptom: '症状',
}

function PanelCard({ title, icon, children }: { title: string; icon: string; children: React.ReactNode }) {
  return (
    <div className="bg-tcm-card border border-tcm-border rounded-2xl p-5 tcm-card animate-fade-in">
      <h2 className="text-base font-bold text-tcm-brown mb-4 flex items-center gap-2">
        <span className="text-tcm-red">{icon}</span>
        {title}
      </h2>
      {children}
    </div>
  )
}

/* ═══════════════════════════════════════════════════════
   图谱统计面板
   ═══════════════════════════════════════════════════════ */
function GraphStatsPanel() {
  const [stats, setStats] = useState<GraphStats | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    kgApi.getGraphStats()
      .then((s) => { if (!cancelled) setStats(s) })
      .catch((err) => { if (!cancelled) setError(err.message || '加载失败') })
    return () => { cancelled = true }
  }, [])

  if (error) return <PanelCard title="图谱统计" icon="📊"><p className="text-sm text-tcm-red">加载失败：{error}</p></PanelCard>
  if (!stats) return <PanelCard title="图谱统计" icon="📊"><p className="text-sm text-tcm-brown-light">统计加载中…</p></PanelCard>

  // 组成药方（君/臣/佐/使）归并成一行展示
  const grouped: Record<string, number> = {}
  for (const [rel, count] of Object.entries(stats.relation_counts)) {
    const key = rel.startsWith('组成药方') ? '组成药方' : rel
    grouped[key] = (grouped[key] || 0) + count
  }
  const relationRows = Object.entries(grouped).sort((a, b) => b[1] - a[1])

  return (
    <PanelCard title="图谱统计" icon="📊">
      {/* 节点统计 */}
      <div className="grid grid-cols-2 gap-2 mb-4">
        {Object.entries(stats.node_counts)
          .sort((a, b) => b[1] - a[1])
          .map(([label, count]) => (
            <div key={label} className="flex items-center justify-between bg-tcm-bg rounded-xl px-3 py-2">
              <span className="text-xs text-tcm-brown-light">{LABEL_ZH[label] || label}</span>
              <span className="text-lg font-bold text-tcm-brown">{count}</span>
            </div>
          ))}
        <div className="flex items-center justify-between bg-tcm-red/10 rounded-xl px-3 py-2">
          <span className="text-xs font-medium text-tcm-red">合计节点 / 关系</span>
          <span className="text-lg font-bold text-tcm-red">{stats.total_nodes} / {stats.total_links}</span>
        </div>
      </div>

      {/* 关系类型分布 */}
      <div className="space-y-2 mb-4">
        {relationRows.map(([rel, count]) => (
          <div key={rel} className="flex items-center gap-2 text-xs">
            <span className="w-20 shrink-0 text-tcm-brown-light">{rel}</span>
            <div className="flex-1 h-2 bg-tcm-bg rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-tcm-red/70 to-tcm-red rounded-full"
                style={{ width: `${(count / stats.total_links) * 100}%` }}
              />
            </div>
            <span className="w-8 text-right text-tcm-brown font-medium">{count}</span>
          </div>
        ))}
      </div>

      {/* 度中心度 Top */}
      <div className="border-t border-tcm-border pt-3">
        <p className="text-xs font-medium text-tcm-brown mb-2">度中心度 Top {Math.min(stats.top_degree.length, 5)}</p>
        <ul className="space-y-1.5">
          {stats.top_degree.slice(0, 5).map((d, i) => (
            <li key={d.name} className="flex items-center justify-between text-sm">
              <span className="text-tcm-brown">
                <span className="text-tcm-gold mr-2">{i + 1}.</span>
                {d.name}
                <span className="text-[10px] text-tcm-brown-light ml-2">{LABEL_ZH[d.label] || d.label}</span>
              </span>
              <span className="text-xs text-tcm-red font-medium">关联 {d.degree}</span>
            </li>
          ))}
        </ul>
      </div>
    </PanelCard>
  )
}

/* ═══════════════════════════════════════════════════════
   相似方剂推荐面板
   ═══════════════════════════════════════════════════════ */
function SimilarFormulaPanel() {
  const [formulas, setFormulas] = useState<string[]>([])
  const [query, setQuery] = useState('')
  const [result, setResult] = useState<SimilarFormulaResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    kgApi.getGraph()
      .then((g: GraphData) => {
        if (cancelled) return
        const names = g.nodes.filter((n) => n.category === 'formula').map((n) => n.name)
        setFormulas(names)
        if (names.length) setQuery(names[0])
      })
      .catch(() => { /* 忽略：主图已有错误态 */ })
    return () => { cancelled = true }
  }, [])

  const recommend = useCallback(async () => {
    if (!query.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await kgApi.getSimilarFormula(query.trim(), 5)
      setResult(res)
    } catch (e: any) {
      setError(e.response?.data?.detail || '查询失败')
      setResult(null)
    } finally {
      setLoading(false)
    }
  }, [query])

  return (
    <PanelCard title="相似方剂推荐" icon="⚗️">
      <div className="flex gap-2 mb-4">
        <select
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="flex-1 min-w-0"
          aria-label="选择方剂"
        >
          {formulas.map((name) => (
            <option key={name} value={name}>{name}</option>
          ))}
        </select>
        <button onClick={recommend} disabled={loading || !query} className="btn-primary px-4 py-2 text-sm shrink-0">
          {loading ? '计算中…' : '推荐'}
        </button>
      </div>

      {error && (
        <div className="text-xs text-white bg-tcm-red/90 rounded-lg px-3 py-2 mb-3 animate-fade-in">{error}</div>
      )}

      {result && (
        result.results.length === 0 ? (
          <p className="text-sm text-tcm-brown-light">没有找到与「{result.formula}」组成相似的其他方剂。</p>
        ) : (
          <ul className="space-y-3">
            {result.results.map((r, i) => (
              <li key={r.name}>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm text-tcm-brown font-medium">
                    <span className="text-tcm-gold mr-1.5">{i + 1}.</span>{r.name}
                  </span>
                  <span className="text-xs text-tcm-red font-semibold">
                    {(r.similarity * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="h-1.5 bg-tcm-bg rounded-full overflow-hidden mb-1">
                  <div
                    className="h-full bg-gradient-to-r from-tcm-gold to-tcm-red rounded-full"
                    style={{ width: `${r.similarity * 100}%` }}
                  />
                </div>
                <p className="text-[10px] text-tcm-brown-light truncate">
                  共同组成：{r.shared_herbs.join('、')}
                </p>
              </li>
            ))}
          </ul>
        )
      )}
    </PanelCard>
  )
}

export default function GraphPage() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      <div className="text-center mb-6">
        <h1 className="text-3xl font-bold text-tcm-brown inline-block page-title">🕸️ 知识图谱</h1>
        <p className="text-sm text-tcm-brown-light mt-4">
          症状 · 证型 · 方剂 · 中药 — 辨证论治关系全景
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 关系拓扑图 */}
        <div className="lg:col-span-2 bg-tcm-card border border-tcm-border rounded-2xl overflow-hidden tcm-card">
          <KnowledgeGraph />
        </div>

        {/* 右栏：统计 + 相似推荐 */}
        <div className="space-y-6 min-w-0">
          <GraphStatsPanel />
          <SimilarFormulaPanel />
        </div>
      </div>
    </div>
  )
}
