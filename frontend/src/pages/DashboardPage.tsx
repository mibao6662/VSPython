import { useEffect, useRef, useState } from 'react'
import * as echarts from 'echarts'
import * as dashApi from '../api/dashboard'
import type { DashboardData } from '../api/dashboard'

// dataviz 验证通过的三色（红/金/蓝）：问诊、辨证、识别
const SERIES = [
  { key: 'consultations', name: 'AI 问诊', color: '#c43d3d' },
  { key: 'diagnoses', name: '辨证', color: '#b8860b' },
  { key: 'recognitions', name: '草药识别', color: '#3f6fa8' },
] as const

const LABEL_ZH: Record<string, string> = { herb: '中药', formula: '方剂', disease: '证型', symptom: '症状' }

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [error, setError] = useState<string | null>(null)
  const chartRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    dashApi.getDashboard()
      .then(setData)
      .catch((e) => setError(e.response?.data?.detail || e.message || '加载失败'))
  }, [])

  useEffect(() => {
    if (!data || !chartRef.current) return
    const chart = echarts.init(chartRef.current)
    const dates = data.trend.map((t) => t.date.slice(5)) // MM-DD

    chart.setOption({
      color: SERIES.map((s) => s.color),
      tooltip: { trigger: 'axis' },
      legend: {
        data: SERIES.map((s) => s.name),
        top: 0,
        textStyle: { color: '#3c2415' },
      },
      grid: { left: 40, right: 16, top: 40, bottom: 28 },
      xAxis: { type: 'category', data: dates, axisLine: { lineStyle: { color: '#d4c5b2' } }, axisLabel: { color: '#8b7355' } },
      yAxis: {
        type: 'value',
        minInterval: 1,
        splitLine: { lineStyle: { color: '#eee5d8' } },
        axisLabel: { color: '#8b7355' },
      },
      series: SERIES.map((s) => ({
        name: s.name,
        type: 'line',
        smooth: true,
        symbolSize: 6,
        lineStyle: { width: 2 },
        data: data.trend.map((t) => t[s.key]),
      })),
    })

    const onResize = () => chart.resize()
    window.addEventListener('resize', onResize)
    return () => {
      window.removeEventListener('resize', onResize)
      chart.dispose()
    }
  }, [data])

  if (error) return <div className="text-center py-20 text-tcm-red">数据大屏加载失败：{error}</div>
  if (!data) return <div className="text-center py-20 text-tcm-brown-light">数据加载中…</div>

  const statTiles = [
    { label: '注册用户', value: data.total_users, accent: false },
    { label: '问诊会话', value: data.total_sessions, accent: false },
    { label: '消息总数', value: data.total_messages, accent: false },
    { label: 'AI 问诊次数', value: data.consultations, accent: true },
    { label: '辨证次数', value: data.diagnoses, accent: true },
    { label: '识别次数', value: data.recognitions, accent: true },
  ]

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-tcm-brown inline-block page-title">📊 数据大屏</h1>
        <p className="text-sm text-tcm-brown-light mt-4">平台使用概览 — 答辩开场展示</p>
      </div>

      {/* 总览数字 */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
        {statTiles.map((t) => (
          <div key={t.label} className="bg-tcm-card border border-tcm-border rounded-2xl px-4 py-3 text-center tcm-card">
            <div className={`text-2xl font-bold ${t.accent ? 'text-tcm-red' : 'text-tcm-brown'}`}>{t.value}</div>
            <div className="text-[10px] text-tcm-brown-light mt-1">{t.label}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 近 7 天趋势 */}
        <div className="lg:col-span-2 bg-tcm-card border border-tcm-border rounded-2xl p-5 tcm-card">
          <h2 className="text-base font-bold text-tcm-brown mb-2">近 7 天学习趋势</h2>
          <div ref={chartRef} style={{ width: '100%', height: 300 }} />
        </div>

        {/* 图谱规模 */}
        <div className="bg-tcm-card border border-tcm-border rounded-2xl p-5 tcm-card space-y-3">
          <h2 className="text-base font-bold text-tcm-brown">知识图谱规模</h2>
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(data.node_counts).map(([label, count]) => (
              <div key={label} className="bg-tcm-bg rounded-xl px-3 py-2 flex items-center justify-between">
                <span className="text-xs text-tcm-brown-light">{LABEL_ZH[label] || label}</span>
                <span className="text-lg font-bold text-tcm-brown">{count}</span>
              </div>
            ))}
          </div>
          <div className="flex items-center justify-between bg-tcm-red/5 rounded-xl px-3 py-2">
            <span className="text-xs text-tcm-red">节点 / 关系</span>
            <span className="text-lg font-bold text-tcm-red">{data.total_nodes} / {data.total_links}</span>
          </div>
        </div>
      </div>

      {/* 热门排行 */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {([
          ['热门方剂', data.hot_formulas, '#c43d3d'],
          ['热门中药', data.hot_herbs, '#b8860b'],
          ['热门证型', data.hot_syndromes, '#3f6fa8'],
        ] as [string, { name: string; count: number }[], string][]).map(([title, items, color]) => (
          <div key={title} className="bg-tcm-card border border-tcm-border rounded-2xl p-5 tcm-card">
            <h2 className="text-base font-bold text-tcm-brown mb-3">🔥 {title}</h2>
            {items.length === 0 ? (
              <p className="text-xs text-tcm-brown-light">暂无数据</p>
            ) : (
              <ul className="space-y-2">
                {items.map((it, i) => {
                  const max = items[0].count || 1
                  return (
                    <li key={it.name}>
                      <div className="flex items-center justify-between text-sm mb-1">
                        <span className="text-tcm-brown truncate">
                          <span className="text-tcm-gold mr-1.5">{i + 1}.</span>{it.name}
                        </span>
                        <span className="text-xs text-tcm-brown-light">{it.count}</span>
                      </div>
                      <div className="h-1.5 bg-tcm-bg rounded-full overflow-hidden">
                        <div className="h-full rounded-full" style={{ width: `${(it.count / max) * 100}%`, background: color }} />
                      </div>
                    </li>
                  )
                })}
              </ul>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
