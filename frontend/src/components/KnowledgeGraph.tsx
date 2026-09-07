import { useEffect, useState, useRef } from 'react'
import * as echarts from 'echarts'
import * as kgApi from '../api/kg'
import type { GraphData } from '../api/kg'

const CATEGORY_COLORS: Record<string, string> = {
  herb: '#c43d3d',
  formula: '#b8860b',
  disease: '#5a7a5a',
  symptom: '#8b7355',
}

const CATEGORY_LABELS: Record<string, string> = {
  herb: '中药',
  formula: '方剂',
  disease: '证型',
  symptom: '症状',
}

export default function KnowledgeGraph() {
  const [data, setData] = useState<GraphData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const chartRef = useRef<HTMLDivElement>(null)
  const chartInstance = useRef<echarts.ECharts | null>(null)

  useEffect(() => {
    let cancelled = false
    kgApi.getGraph()
      .then((d) => {
        if (!cancelled) { setData(d); setLoading(false) }
      })
      .catch((err) => {
        if (!cancelled) { setError(err.message || 'load failed'); setLoading(false) }
      })
    return () => { cancelled = true }
  }, [])

  useEffect(() => {
    if (!data || !chartRef.current) return

    if (chartInstance.current) {
      chartInstance.current.dispose()
    }

    const nodes = data.nodes.map((n) => ({
      id: String(n.id),
      name: n.name,
      category: n.category,
      symbolSize: 24,
    }))

    const edges = data.links.map((l) => ({
      source: String(l.source_id),
      target: String(l.target_id),
      value: l.relation_type,
    }))

    // category.name 必须和 node.category 一致(ECharts内部按名匹配),不能用翻译名
    const rawCategories = [...new Set(data.nodes.map((n) => n.category))]
    const categories = rawCategories.map((c) => ({
      name: c,
      itemStyle: { color: CATEGORY_COLORS[c] || '#8b7355' },
    }))

    const chart = echarts.init(chartRef.current)
    chartInstance.current = chart

    chart.setOption({
      tooltip: {
        formatter: (p: any) => {
          if (p.dataType === 'edge') return p.data.value
          const label = CATEGORY_LABELS[p.data.category] || p.data.category
          return `${p.name} (${label})`
        },
      },
      legend: {
        data: rawCategories.map((c) => ({ name: c, icon: 'circle' })),
        formatter: (name: string) => CATEGORY_LABELS[name] || name,
        textStyle: { color: '#3c2415' },
        top: 10,
      },
      series: [{
        type: 'graph',
        layout: 'force',
        roam: true,
        draggable: true,
        categories,
        force: { repulsion: 300, edgeLength: [80, 200] },
        label: { show: true, position: 'right', fontSize: 12, color: '#3c2415' },
        edgeLabel: { show: true, fontSize: 10, color: '#8b7355' },
        data: nodes,
        edges,
      }],
    })

    const handleResize = () => chart.resize()
    window.addEventListener('resize', handleResize)

    return () => {
      window.removeEventListener('resize', handleResize)
      chart.dispose()
      chartInstance.current = null
    }
  }, [data])

  if (loading) return <div className="text-center py-20 text-tcm-brown-light">loading graph...</div>
  if (error) return <div className="text-center py-20 text-tcm-red">Error: {error}</div>
  if (!data || data.nodes.length === 0) return <div className="text-center py-20 text-tcm-brown-light">no data</div>

  return (
    <div ref={chartRef} style={{ width: '100%', height: 600 }} />
  )
}
