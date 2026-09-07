import { useState } from 'react'
import type { Message } from '../api/chat'

interface Props {
  msg: Message
  isStreaming?: boolean
}

export default function MessageBubble({ msg, isStreaming }: Props) {
  const [showReasoning, setShowReasoning] = useState(false)
  const isUser = msg.sender === 'user'

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4 animate-fade-in`}>
      <div className={`max-w-[80%] ${isUser ? 'order-2' : ''}`}>
        {/* 角色标签 */}
        <div className={`text-[11px] mb-1.5 font-medium ${
          isUser ? 'text-right text-tcm-brown-light' : 'text-left text-tcm-red'
        }`}>
          {isUser ? (
            <>👤 问诊学生</>
          ) : (
            <>🧑‍⚕️ 中医名家{isStreaming && <span className="ml-1 animate-pulse">●</span>}</>
          )}
        </div>

        {/* 思维链（仅 AI 消息且存在） */}
        {!isUser && msg.reasoning_content && (
          <div className="mb-2">
            <button
              onClick={() => setShowReasoning(!showReasoning)}
              className="text-[11px] text-tcm-gold hover:text-tcm-red transition-colors flex items-center gap-1"
            >
              <span>{showReasoning ? '▾' : '▸'}</span>
              {showReasoning ? '收起辨证思路' : '查看辨证思路'}
            </button>
            {showReasoning && (
              <div className="mt-1.5 p-3 bg-gradient-to-br from-tcm-gold/8 to-tcm-red/5 border border-tcm-gold/20 rounded-xl text-xs text-tcm-brown-light whitespace-pre-wrap leading-relaxed">
                {msg.reasoning_content}
              </div>
            )}
          </div>
        )}

        {/* 消息正文 */}
        <div
          className={`px-4 py-3 rounded-2xl leading-relaxed text-sm ${
            isUser
              ? 'bg-gradient-to-br from-tcm-brown to-[#4a3020] text-white rounded-tr-md shadow-md'
              : 'bg-tcm-card border border-tcm-border rounded-tl-md tcm-card'
          }`}
        >
          {msg.content || (isStreaming ? '' : '...')}
          {isStreaming && (
            <span className="inline-block w-1 h-4 bg-tcm-red animate-pulse ml-0.5 rounded-sm" />
          )}
        </div>
      </div>
    </div>
  )
}
