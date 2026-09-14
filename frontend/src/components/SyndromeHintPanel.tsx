import type { SyndromeEvent } from '../api/chat';

export default function SyndromeHintPanel({ data }: { data: SyndromeEvent | null }) {
  return (
    <aside className="w-full lg:w-72 shrink-0 border-t lg:border-t-0 lg:border-l border-tcm-border bg-tcm-card/60 overflow-y-auto">
      <div className="px-4 py-3 border-b border-tcm-border">
        <h3 className="text-sm font-bold text-tcm-brown">🧭 本地辅助辨证</h3>
        <p className="text-[10px] text-tcm-brown-light mt-0.5">
          规则引擎实时判定，非大模型生成
        </p>
      </div>

      <div className="p-4 space-y-4">
        {!data ? (
          <p className="text-xs text-tcm-brown-light">
            开始问诊后，本地辨证引擎将在此给出证型候选。
          </p>
        ) : (
          <>
            {/* 抽取到的症状 */}
            <div>
              <p className="text-xs font-medium text-tcm-brown mb-1.5">
                已识别症状（{data.symptoms.length}）
              </p>
              {data.symptoms.length === 0 ? (
                <p className="text-[10px] text-tcm-brown-light">暂未识别到标准症状</p>
              ) : (
                <div className="flex flex-wrap gap-1">
                  {data.symptoms.map((s) => (
                    <span
                      key={s}
                      className="text-[10px] px-2 py-0.5 rounded-full bg-tcm-gold/15 text-tcm-gold"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* 证型候选 */}
            <div>
              <p className="text-xs font-medium text-tcm-brown mb-1.5">证型候选</p>
              {data.candidates.length === 0 ? (
                <p className="text-[10px] text-tcm-brown-light">
                  尚未得出明确结论，请继续补充症状。
                </p>
              ) : (
                <ul className="space-y-3">
                  {data.candidates.map((c, i) => (
                    <li
                      key={c.syndrome}
                      className="bg-tcm-bg rounded-xl p-3 animate-fade-in"
                    >
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-sm font-semibold text-tcm-brown">
                          <span className="text-tcm-gold mr-1">{i + 1}.</span>
                          {c.syndrome}
                        </span>
                        <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-tcm-red/10 text-tcm-red font-medium">
                          {Math.round(c.confidence * 100)}%
                        </span>
                      </div>
                      <div className="h-1 bg-tcm-border/40 rounded-full overflow-hidden mb-1.5">
                        <div
                          className="h-full bg-gradient-to-r from-tcm-gold to-tcm-red rounded-full"
                          style={{ width: `${c.confidence * 100}%` }}
                        />
                      </div>
                      {c.matched.length > 0 && (
                        <p className="text-[10px] text-tcm-brown-light">
                          命中：{c.matched.join('、')}
                        </p>
                      )}
                      {c.formulas.length > 0 && (
                        <p className="text-[10px] text-tcm-brown mt-0.5">
                          方剂：{c.formulas.join('、')}
                        </p>
                      )}
                      {c.herbs.length > 0 && (
                        <p className="text-[10px] text-tcm-brown mt-0.5">
                          中药：{c.herbs.join('、')}
                        </p>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </>
        )}
      </div>
    </aside>
  );
}
