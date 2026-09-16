# 项目交接清单 — 剩余任务

> 更新日期：2026-09-16
> 当前分支：`main`（HEAD = `bbe9e62`，**已推送 origin，本地与远端同步**）。本轮 5 个特征分支（syndrome-engine / herb-vision / kg-algorithms / learning-dashboard / consultation-syndrome）均已 FF 合并；其中 consultation-syndrome 合并后已删除，前 4 个保留未删。
> 设计规格：`docs/superpowers/specs/2026-09-07-tcm-graduation-project-upgrade-design.md`
> 问诊集成规格：`docs/superpowers/specs/2026-09-14-consultation-syndrome-integration-design.md`
>
> **验收状态（2026-09-14）**：既有功能全栈浏览器验收通过。API 侧 13 项全绿（注册/登录/会话/辨证/收藏/轨迹/统计/大屏/图谱统计/相似方剂/4 张真图本地识别/AI 流式）；界面侧 7 页人工确认无异常。问诊 × 本地辨证集成另经真实 LLM 多轮问诊实测通过（见「八」），其界面侧有 2 项待人工确认。
> **剩余**：W4 收尾文档（论文与测试报告已随本模块同步；部署文档、PPT、答辩稿待更新，见「七」）。

## 一、已完成 ✅

| 子系统 | 状态 |
|--------|------|
| 本地辨证引擎（规则表 + 算法 + API + 前端页） | 完成，7 commit，后端 9 测试 + 前端 tsc 全绿，全分支审查通过 |
| 问诊 × 本地辨证引擎集成（症状抽取 → 本地辨证 → 结论注入提示词 + 实时提示栏） | 完成，4 commit（`7c28add`/`a1b6cc0`/`89d9dcb`/`cf3ad58`），后端 58 测试全绿 + tsc 0 错误，真实多轮问诊实测通过（见「八」） |
| 仓库卫生清理（删 42 个课程练习文件） | 完成（`e8eafa8`） |
| DeepSeek API key 外移到 `.env` | 完成（`e8eafa8`，config.py 不再硬编码） |
| 技术栈 | Python 3.13 + FastAPI + SQLAlchemy + MySQL；React 19 + TS 6 + Vite 8 + Tailwind 4 + ECharts 6 |
| DeepSeek 连接 | 已实测：新 key `sk-c3c29c...` + `deepseek-v4-flash` 鉴权通过 |

## 二、卡点排查结论（2026-09-09 已解决）

**「AI 问诊用不了」= 环境问题，非代码 bug。** 端到端实测证据（后端 9005 + MySQL 已起、新注册临时号跑完即删）：

| 步骤 | 结果 |
|---|---|
| `POST /api/auth/register` / `login` / 错密码 | 201 / 200 / 401 |
| `/api/chat/session` 无 token / 坏 token / 合法 token | 401「请先登录」/ 401 / 201 |
| `/api/chat/message` 合法 token | SSE 200，`deepseek-v4-flash` 实时流式返回 |

结论与注意：
1. 根因是 **MySQL 服务停着 + 后端/前端未启动**；`.env` 改动（key/model）须**重启 uvicorn** 才生效。
2. **旧假设作废**：`users` 表**非空**（学号 `2023207325053` 已注册，另有历史会话）；`require_user`/JWT/前端自动带 token 均正常。
3. 遗留小 UX（可选优化）：未登录访问 `/consultation` 只显示「请先登录」无「去登录」按钮，需点头部导航「登录」。
4. **图片识别视觉模型（已解决 2026-09-09）**：DeepSeek key 可用模型含 `deepseek-v4-flash` / `deepseek-v4-pro` / **`deepseek-v4-flash-vision-exp`（视觉）**。前两者纯文本不支持图片，视觉须用 `vision-exp`。
   - 已在 `config.py` 加 `DEEPSEEK_VISION_MODEL`（默认 `deepseek-v4-flash-vision-exp`）；`chat_complete` 支持 `model` 参数；`deepseek_identify_herb` 改走视觉模型并加拒语黑名单（防「无法识别」误入库）。实测识别 `demo_images/甘草.jpg` → 甘草。
   - ~~本地 `classify_herb_image()` 仍被 TODO 禁用~~ → **已于 W2 启用**（见「五」），现流程：本地模型(阈值 0.85) → 哈希缓存 → DeepSeek 视觉兜底。

## 三、分支集成（2026-09-09 已解决）

三个特征分支均已本地 **fast-forward 合并回 `main`**（HEAD = `f6f41a4`）：
`feature/syndrome-engine` → `e8eafa8`；`feature/herb-vision`（视觉模型）→ `cfab75b`；
`feature/kg-algorithms`（feat + review fix）→ `158d808`；kg seed 补全 → `f6f41a4`。特征分支均保留未删。
**已推送 origin/main**（2026-09-09，`ebf4ad4..f6f41a4`）：历史旧 key（data/app.py、config.py 两处）经 GitHub secret-scanning **unblock 放行**。本地与远端已同步。

## 四、知识图谱图算法（W1 已完成 2026-09-09）

规格 §3.2。已完成并合入 main（`158d808`）：`backend/algorithms/graph_algo.py`（统计+Jaccard 相似+命中缓存）、`GET /kg/stats`、`GET /kg/similar-formula/{name}`、GraphPage 统计/相似面板；单测 24 绿（graph_algo 11 + kg_api 4 + 原有），tsc 绿，fresh 子代理 code review 后修复（悬空边 KeyError、DB 读取层集成测试等）。
- **功能1 图谱统计**：节点数（按 label：herb/formula/disease/symptom）、关系数（按 relation_type）、度中心度 Top-K。
- **功能2 相似方剂推荐**：方剂中药组成向量 → Jaccard 相似度 → Top-K。
- **缓存友好**（用户明确要求「命中缓存」风格）：模块级 `_stats_cache`、`_formula_herb_cache`、`functools.lru_cache` 的 `_jaccard`、按方剂名缓存结果。
- 数据从 `kg_nodes`/`kg_links`（MySQL）读。组成药方关系方向：`source=herb → target=formula`，`relation_type` 形如 `组成药方（君）`。

**方剂组成（14 方，供相似度测试用）**：
四君子汤=人参/白术/茯苓/甘草；四物汤=当归/川芎/白芍/熟地黄；八珍汤=四君子+四物；六味地黄丸=熟地黄/山茱萸/山药/泽泻/牡丹皮/茯苓；金匮肾气丸=六味+桂枝/附子；桂枝汤=桂枝/白芍/生姜/大枣/甘草；麻黄汤=麻黄/桂枝/杏仁/甘草；小柴胡汤=柴胡/黄芩/半夏/人参/生姜/大枣/甘草；逍遥散=柴胡/当归/白芍/白术/茯苓/甘草；二陈汤=半夏/陈皮/茯苓/甘草；补中益气汤=黄芪/人参/白术/当归/陈皮/升麻/柴胡/甘草；归脾汤=人参/黄芪/白术/当归/茯神/远志/酸枣仁/龙眼肉/木香/甘草；银翘散=金银花/连翘/竹叶/荆芥/牛蒡子/薄荷/甘草；桑菊饮=桑叶/菊花/杏仁/连翘/薄荷/桔梗/甘草/芦根。

**后续步骤**（均已实现，见上）：
1. `graph_algo.py`（算法 + 缓存）+ `backend/tests/test_graph_algo.py`
2. schemas + `routers/kg.py` 加 `GET /kg/stats`、`GET /kg/similar-formula/{name}` + 测试
3. 前端 `api/kg.ts` + `GraphPage.tsx` 加统计面板 + 相似推荐面板 + `npx tsc --noEmit`

**数据补全（2026-09-09 已解决，`f6f41a4`）**：原方剂组成不完整曾拉偏相似推荐。
根因：`data/formulas.json` 组成齐全（含君臣佐使），但 `data/herbs.json` 仅 20 味，`seed_kg.py` 只为已收录的药建节点 → 缺节点的「组成药方」边被跳过。
**修复方式（未改 herbs.json）**：`seed_kg.py` 增加「为 formulas.json 引用但 herbs.json 未收录的药补建 herb 节点」——只补节点、不动 herbs 表/训练集规模。
重种结果：节点 99 → **122**（herb 20→43），边 143 → **175**。实测相似推荐合理：六味地黄丸↔金匮肾气丸 **0.75**、桑菊饮→银翘散 0.25。
> 遗留（可选）：若希望这 23 味药也有完整详情（四气五味/归经/功效/用量/禁忌），仍需向 `data/herbs.json` 补写**完整条目**——那是另一个问题（herbs 表详情），不影响图谱与相似推荐。

## 五、草药本地识别（W2 — 架构先行已完成，真实重训待做）

规格 §3.3。2026-09-09 落地（`2a90356`）：
- `classify_herb_image()` 已启用，`softmax ≥ HERB_LOCAL_CONF_THRESHOLD(0.85)` 才采纳，低置信自动落兜底（防止合成训练的模型在真图上自信判错 —— 实测微调前真图全部 >0.88 且判错）。
- 识别流程改为：**手动 → 本地(阈值) → 哈希缓存 → DeepSeek 视觉兜底**。
- `backend/warmup_finetune_herb.py`：用 `demo_images` 4 张真图（人参/当归/甘草/黄连）+ 增强对合成模型热身微调（CPU ~10 epoch）。微调后 demo 真图识别正确率高置信（人参0.96/当归1.0/甘草0.99/黄连0.93），e2e 经 `/api/herb/recognize` 返回 `local_model`。
- 全量 28 后端测试绿。

**已知限制**：`model_cache/herb_model.pth` 被 gitignore，不入库；换机需先 `train_herb_model.py`（合成基线）→ `warmup_finetune_herb.py`（热身）。模型只对参与热身的 demo 照片可靠；**真实数据集重训（覆盖 20+ 类的真图、识别率达标）仍是遗留项** —— `real_herbs/` 目前为空，需用户提供真实数据集后才能真重训。

## 六、学习中心 + 数据大屏（W3 已完成 2026-09-09）

规格 §3.4/§3.5 + 前端 §4。已合入 main（`c07f57b`，已推送）：
- 新表 `favorites`（唯一约束 user+type+name）/ `learning_traces`（user_id 可空），`init_db(create_all)` 自动建（重启后端即建表）。
- API：`/api/favorites`（toggle/list/delete，需登录）、`/api/traces`、`/api/me/stats`、`/api/dashboard`（公开聚合）。
- 埋点：问诊 `consult` / 辨证 `diagnose`(登录) / 识别 `recognize`(登录) / 收藏 `favorite`；`utils/trace.py` 统一。
- 前端：`/learning`（收藏/轨迹/统计三 tab）、`/dashboard`（ECharts 近7天趋势，调色板红#c43d3d/金#b8860b/蓝#3f6fa8 已过色觉校验）、导航加两入口、SyndromePage 结果卡 ☆ 收藏。
- 测试：`test_learning_api.py`（SQLite 依赖覆写）4 例，全量 32 绿；code review 后修复（toggle 并发竞态、recognize 轨迹原子事务）。
- **注意**：统计只记「登录用户」行为；未登录在辨证/识别页的操作不计入大屏。答辩建议先登录或用演示账号。原 `daily_stats` 表未建——趋势由 `learning_traces` 实时聚合，避免双写不一致。

## 七、收尾文档（W4）

规格 §8：
1. 毕业设计论文（系统分析、数据库设计、算法说明、测试、总结）
2. 测试报告
3. 部署文档（环境、启动、迁移）
4. PPT 按新架构更新（`make_ppt.py`）
5. 答辩稿/问答手册更新

## 八、问诊 × 本地辨证引擎集成（已完成 2026-09-14）

规格：`docs/superpowers/specs/2026-09-14-consultation-syndrome-integration-design.md`
实施计划：`docs/superpowers/plans/2026-09-14-consultation-syndrome-integration.md`
分支：`feature/consultation-syndrome` → **已 FF 合并入 `main` 并推送**（模块验收时为 `a4e9f98`；功能提交 `7c28add`、`a1b6cc0`、`89d9dcb`、`cf3ad58`；最终审查后修复 `d1c218f`、`bbe9e62`）。合并后在该分支上已删除。

**做了什么**：打通「AI 问诊」与「本地辨证引擎」两条此前互不相通的链路，使问诊报告的临床结论由本地引擎产出。
- 三段式：LLM 抽取症状（约束到 60 词表，只做「口语 → 术语」翻译）→ 本地规则引擎辨证（推理）→ 本轮结论注入系统提示词（AI 只做表达）。
- 词表：`symptom_vocabulary()` 由规则表导出，11 条规则 / 70 条特征条目去重后 **60** 项；`algorithms/` 仍为纯本地、不依赖大模型。
- 前端：问诊页由两栏扩为三栏（会话列表 + 对话区 + 实时辨证提示栏 `SyndromeHintPanel`）。提示栏只展示、不计算，内容全部来自后端推送。

**API / SSE 约定**（`POST /api/chat/message`）：
- 事件类型：`syndrome`（新增，载荷 `{symptoms, candidates}`）、`content`、`reasoning`（不下发前端）、`done`、`error`。
- 事件顺序：`syndrome` → `content` … → `done`。抽取必须**串行前置**于生成（结论要写进本轮提示词），不能与内容流并发；代价是每轮首字延迟增加一次小模型调用（**设计预计**约 1～2 秒，未单独计时采样）。
- **抽取三态契约**：`None` = 抽取失败（**不推送** `syndrome`，前端侧栏保留上次结果）；`[]` = 成功但未识别到标准症状（推送空事件，侧栏显示「尚未得出明确结论」）；非空 = 命中。前端据此区分「失败」与「无症状」两种情形。
- 抽取失败不影响对话主流程；词表外的抽取标签一律过滤丢弃。

**测试数字（2026-09-14 实测，可复现）**：
- `cd backend && python -m pytest tests -q` → **58 passed, 0 failed**（13 个测试文件，约 4.2 秒）。本模块新增 26 项：词表导出 4 + 症状抽取 12 + 提示词构造 5 + 问诊 SSE 5。
- `cd frontend && npx tsc --noEmit` → **0 错误**。

**运行时验收（真实 LLM + 真实多轮问诊）**：
- SSE 事件顺序实测为 `['syndrome', 'content', 'content', …]`，`syndrome` 首发。
- 口语输入「怕冷得厉害，一点汗都不出，浑身骨头疼，还鼻塞流鼻涕」→ 正确抽取 `['恶寒重','无汗','头身疼痛','鼻塞流涕']`。
- 本地引擎置信度 0.57 → 0.71（补入「口不渴」「苔薄白」）→ 0.86（补入「脉浮紧」），每轮均选中 风寒表实证 → 麻黄汤。
- 报告【经典推荐方剂】= **麻黄汤**（麻黄/桂枝/杏仁/炙甘草，与本地中药列表一致）；本地排序第二（0.17）但未被本地选中的**桂枝汤未出现**。核心论点「AI 只做表达，不做推理」在问诊模块上由此成立。

**尚未验证（需人工在浏览器确认，勿在答辩中宣称已通过）**：
1. 窄屏（≤375px）下提示栏下移、对话区不被压为 0 高度的实际渲染；
2. 抽取失败后侧栏**保留上次提示**的渲染表现（接口层与单测已覆盖，界面渲染未肉眼确认）。

**已知遗留（低优先，非阻塞）**：
- `extract_symptoms` 内部 `return None` 兜底分支已补直接单测（调用异常、超时两条路径）；抽取调用已由 `EXTRACT_TIMEOUT_SECONDS`（15 秒）限时，超时按「抽取失败」降级。**主对话**的流式生成仍未设显式超时，外部服务长时间无响应时回答首字延迟仍会被拉长（既有行为，非本模块引入）。
- **抽取契约的边界情形**：调用成功但输出畸形（返回文本中无法解析出 JSON 数组）会被计为「无症状」并推送空 `syndrome`，从而清空侧栏——与规格 §6 首行「抽取失败时保留上次结果」的意图相反。现实中最常见的畸形形式（JSON 数组外包有解释文字）已正确处理；彻底修法需改动已评审并测试的三态契约，故本轮不改，如实记录（另见测试报告 §6.6）。
- 窄屏下页面回归文档流：`ChatInput` 不再固定、逐块 `scrollIntoView` 会滚动整页（为修复「对话区被压为 0 高度」所接受的代价）。
- **跨会话竞态（窄窗口，可自愈）**：若在某一轮流式进行中切换会话，`handleSelectSession` 会中止流并清空提示栏，但已缓冲的 `syndrome` 事件仍可能在该重置之后到达，从而在新会话的提示栏里短暂显示上一会话的证型候选。下一次发送即自行纠正；且 `onDone` 早有同类问题，故作为独立清理项，未在本模块一并修。修法：在 `handleSend` 中捕获 `session.id`，回调里判断 `sessionRef.current?.id !== session.id` 时跳过。

## 九、遗留风险

- **旧 key 在 git 历史里（已放行，仍有残留风险）**：`config.py`/`data/app.py` 历史仍含旧 DeepSeek key；2026-09-09 已对两处 GitHub secret-scanning **unblock 放行**后推送成功。旧 key 若未在 DeepSeek 后台停用，仍建议停用；后续想彻底清除可 filter-repo 清洗历史 + force push。

## 执行约定（来自之前的决策）

- 本地为主、AI 为辅；辨证/图算法/识别不依赖外网。
- 新代码用「命中缓存」风格（模块级缓存 + lru_cache）。
- SDD 流程：每任务派 fresh 子代理 → task review → 最终整支审查，ledger 记录裁定。问诊集成模块 ledger：`.superpowers/sdd/2026-09-14-consultation-syndrome-integration/progress.md`（含三态抽取契约、窄屏固定高度限定 `lg`、取消「发送时重置提示栏」三项裁定及其理由）。
- `.env` 不提交（已 gitignore）；密码含 `@` 要 URL 编码 `%40`。
