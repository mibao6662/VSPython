import type { HerbDetail } from '../api/herb'

interface Props {
  detail: HerbDetail
  source: string
}

export default function HerbCard({ detail, source }: Props) {
  const fields = [
    { label: '四气五味', value: detail.properties, icon: '🌡️' },
    { label: '归经', value: detail.meridian_entry, icon: '📍' },
    { label: '功效', value: detail.functions, icon: '💊' },
  ]

  let formulas: string[] = []
  try { formulas = JSON.parse(detail.typical_formulas || '[]') } catch { formulas = [] }

  const sourceLabel =
    source === 'image_cache' ? '⚡ 指纹识别' :
    source === 'manual' ? '📝 手动查询' :
    source === 'deepseek' ? '🤖 AI 生成' :
    source === 'local_model' ? '🧠 模型识别' : '📚 数据库'

  return (
    <div className="max-w-md mx-auto tcm-hover-card bg-tcm-card border border-tcm-border rounded-2xl overflow-hidden animate-fade-in">
      {/* 标题栏 */}
      <div className="bg-gradient-to-r from-tcm-brown to-[#4a3020] px-6 py-5 flex items-center justify-between">
        <div>
          <span className="text-[10px] text-tcm-gold font-medium tracking-wider uppercase">{sourceLabel}</span>
          <h2 className="text-2xl font-bold text-white mt-1">{detail.name}</h2>
        </div>
        <span className="text-5xl opacity-30">🌿</span>
      </div>

      {/* 药性详情 */}
      <div className="p-5 space-y-4">
        {fields.map((f) => (
          f.value ? (
            <div key={f.label} className="flex gap-3">
              <span className="text-lg shrink-0 mt-0.5">{f.icon}</span>
              <div>
                <span className="text-[11px] text-tcm-red font-semibold tracking-wider">{f.label}</span>
                <p className="text-sm text-tcm-brown mt-0.5 leading-relaxed">{f.value}</p>
              </div>
            </div>
          ) : null
        ))}

        {/* 经典方剂 */}
        {formulas.length > 0 && (
          <div className="flex gap-3 pt-2 border-t border-tcm-border/50">
            <span className="text-lg shrink-0 mt-0.5">📜</span>
            <div>
              <span className="text-[11px] text-tcm-red font-semibold tracking-wider">经典方剂</span>
              <div className="flex flex-wrap gap-1.5 mt-1">
                {formulas.map((f) => (
                  <span key={f} className="text-xs px-2 py-0.5 rounded-md bg-tcm-red/10 text-tcm-red font-medium">
                    {f}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
