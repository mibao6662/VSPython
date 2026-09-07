import { useState, useRef } from 'react'
import ImageUpload from '../components/ImageUpload'
import HerbCard from '../components/HerbCard'
import * as herbApi from '../api/herb'
import type { HerbRecognizeResult } from '../api/herb'

export default function HerbPage() {
  const [result, setResult] = useState<HerbRecognizeResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [manualName, setManualName] = useState('')
  const lastFile = useRef<File | null>(null)

  const doRecognize = async (file: File, herbName?: string) => {
    setLoading(true); setError(null); setResult(null)
    try {
      const res = await herbApi.recognizeHerb(file, herbName)
      setResult(res)
    } catch (e: any) {
      setError(e.response?.data?.detail || '识别失败，请稍后重试')
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = (file: File) => {
    lastFile.current = file
    doRecognize(file)
  }

  const handleManualSubmit = () => {
    if (!manualName.trim() || !lastFile.current) return
    doRecognize(lastFile.current, manualName.trim())
    setManualName('')
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-10 space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-tcm-brown inline-block page-title">🌿 草药识别</h1>
        <p className="text-sm text-tcm-brown-light mt-4">上传草药图片 · 指纹识别 · AI 智能补充</p>
      </div>

      <ImageUpload onUpload={handleUpload} disabled={loading} />

      {loading && (
        <div className="text-center text-tcm-brown-light">
          <div className="w-8 h-8 border-2 border-tcm-red border-t-transparent rounded-full animate-spin mx-auto mb-2" />
          <p className="text-sm">正在识别...</p>
        </div>
      )}

      {error && (
        <div className="text-center text-tcm-red text-sm bg-tcm-red/5 rounded-lg py-3">{error}</div>
      )}

      {/* 🔑 手动输入框：模型无法识别时出现 */}
      {result && !result.details && (
        <div className="bg-tcm-card border border-tcm-border rounded-2xl p-6 text-center space-y-3">
          <p className="text-tcm-brown font-medium">🤔 自动识别未命中，请输入草药名称</p>
          <p className="text-xs text-tcm-brown-light">系统将自动生成该草药的完整药性归经信息并入库</p>
          <div className="flex gap-2 max-w-sm mx-auto">
            <input
              value={manualName}
              onChange={(e) => setManualName(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleManualSubmit()}
              placeholder="请输入草药名称，如：甘草"
              className="flex-1"
            />
            <button onClick={handleManualSubmit} disabled={!manualName.trim()} className="btn-primary shrink-0">
              查询
            </button>
          </div>
        </div>
      )}

      {!result && !loading && !error && (
        <div className="text-center text-tcm-brown-light/50 text-sm py-8">
          <p className="text-5xl mb-2">📸</p>
          <p>上传草药图片开始识别</p>
        </div>
      )}

      {result && result.details && (
        <div className="space-y-2">
          {result.source === 'manual' && (
            <p className="text-xs text-center text-tcm-brown-light">
              📝 手动输入模式 — 数据已由 DeepSeek 生成并入库
            </p>
          )}
          {result.source === 'deepseek_vision' && (
            <p className="text-xs text-center text-tcm-brown-light">
              🤖 DeepSeek 视觉识别 — 数据已由 AI 生成并入库
            </p>
          )}
          {result.source === 'local_model' && (
            <p className="text-xs text-center text-tcm-green">
              ✅ 本地模型识别成功
            </p>
          )}
          <HerbCard detail={result.details} source={result.source} />
        </div>
      )}
    </div>
  )
}
