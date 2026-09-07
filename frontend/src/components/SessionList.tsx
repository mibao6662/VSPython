import { useEffect, useState } from 'react'
import * as chatApi from '../api/chat'
import type { Session } from '../api/chat'

interface Props {
  activeId: number | null
  onSelect: (s: Session) => void
  onNew: () => void
  refreshKey: number
}

export default function SessionList({ activeId, onSelect, onNew, refreshKey }: Props) {
  const [sessions, setSessions] = useState<Session[]>([])

  useEffect(() => {
    chatApi.listSessions().then(setSessions).catch(() => {})
  }, [refreshKey])

  return (
    <div className="w-64 shrink-0 border-r border-tcm-border/50 bg-gradient-to-b from-tcm-card to-tcm-bg flex flex-col h-full">
      {/* Header */}
      <div className="px-3 pt-3 pb-1">
        <p className="text-[10px] text-tcm-brown-light/60 tracking-widest mb-2">问 诊 记 录</p>
        <button
          onClick={onNew}
          className="w-full py-2.5 border-2 border-dashed border-tcm-border/70 rounded-xl text-sm text-tcm-brown-light hover:border-tcm-red hover:text-tcm-red hover:bg-tcm-red/5 transition-all duration-300 flex items-center justify-center gap-1.5"
        >
          <span className="text-lg leading-none">＋</span> 新 问 诊
        </button>
      </div>

      {/* Session list */}
      <div className="flex-1 overflow-y-auto px-2 pb-2 space-y-0.5">
        {sessions.length === 0 ? (
          <p className="text-xs text-tcm-brown-light/50 text-center mt-12">尚无问诊记录</p>
        ) : (
          sessions.map((s) => (
            <button
              key={s.id}
              onClick={() => onSelect(s)}
              className={`w-full text-left px-3 py-3 rounded-xl text-sm transition-all duration-200 truncate block ${
                s.id === activeId
                  ? 'bg-tcm-red text-white shadow-md shadow-tcm-red/15 font-medium'
                  : 'hover:bg-tcm-card text-tcm-brown'
              }`}
            >
              <div className="flex items-center gap-2">
                <span className="text-xs opacity-60">📋</span>
                {s.title}
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  )
}
