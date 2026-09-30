import type { ReactNode } from 'react'

/**
 * 统一的页面骨架：页头（标题 / 说明 / 操作区）+ 内容区。
 *
 * 各页面此前各写各的外层容器（max-w-2xl / 3xl / 7xl 混用，部分页面干脆没有容器），
 * 导致导航栏与内容区左边缘对不齐、页头样式各异。此组件把骨架收敛到一处。
 */

export type PageSize = 'default' | 'narrow' | 'fill'

const WIDTH: Record<PageSize, string> = {
  default: 'max-w-[1400px]',   // 数据密集型：图谱、大屏、学习中心
  narrow: 'max-w-3xl',         // 表单/选择类：辨证、识药
  fill: 'max-w-none',          // 撑满（三栏对话页）
}

interface Props {
  title: string
  desc?: string
  actions?: ReactNode
  size?: PageSize
  children: ReactNode
}

export default function PageContainer({ title, desc, actions, size = 'default', children }: Props) {
  const isFill = size === 'fill'

  return (
    <div className={isFill ? 'flex h-full flex-col' : 'h-full overflow-y-auto'}>
      <div
        className={`mx-auto flex w-full flex-col px-6 ${WIDTH[size]} ${
          isFill ? 'h-full min-h-0 pt-5' : 'py-6'
        }`}
      >
        <header className="mb-5 flex shrink-0 items-start justify-between gap-4 border-b border-tcm-border/70 pb-4">
          <div className="min-w-0">
            <h1 className="flex items-center gap-2.5 text-xl font-bold text-tcm-brown">
              <span className="h-5 w-1 shrink-0 rounded-full bg-tcm-red" aria-hidden />
              <span className="truncate">{title}</span>
            </h1>
            {desc && <p className="mt-1.5 pl-3.5 text-xs text-tcm-brown-light">{desc}</p>}
          </div>
          {actions && <div className="flex shrink-0 items-center gap-2">{actions}</div>}
        </header>

        <div className={isFill ? 'min-h-0 flex-1' : 'min-w-0'}>{children}</div>
      </div>
    </div>
  )
}
