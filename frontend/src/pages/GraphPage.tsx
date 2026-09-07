import KnowledgeGraph from '../components/KnowledgeGraph'

export default function GraphPage() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      <div className="text-center mb-6">
        <h1 className="text-3xl font-bold text-tcm-brown inline-block page-title">🕸️ 知识图谱</h1>
        <p className="text-sm text-tcm-brown-light mt-4">
          症状 · 证型 · 方剂 · 中药 — 辨证论治关系全景
        </p>
      </div>
      <div className="bg-tcm-card border border-tcm-border rounded-2xl overflow-hidden tcm-card">
        <KnowledgeGraph />
      </div>
    </div>
  )
}
