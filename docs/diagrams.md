# 系统设计图 — 类图与时序图

> 更新日期：2026-09-23
> 全部图形与代码实现一致，字段名取自已部署的 ORM 模型与路由实现。
>
> **如何查看**：本文件在 GitHub 上会直接渲染成图。本地预览可用 VS Code 的 Markdown 预览（需 Mermaid 插件），或粘贴到 <https://mermaid.live>。
> **对应的 PNG 图片**：由 `make_diagrams.py` 生成在 `docs/diagrams/` 下，可直接插入论文。

---

## 图 1 类图 — 数据模型（8 个实体）

```mermaid
classDiagram
    direction LR

    class User {
        +int id PK
        +string username UK
        +string password_hash
        +datetime created_at
    }

    class ChatSession {
        +int id PK
        +int user_id FK
        +string title
        +datetime created_at
    }

    class ChatMessage {
        +int id PK
        +int session_id FK
        +string sender
        +text content
        +text reasoning_content
        +datetime created_at
    }

    class Herb {
        +int id PK
        +string name UK
        +string properties
        +string meridian_entry
        +text functions
        +text typical_formulas
        +string image_path
        +string image_hash
    }

    class KgNode {
        +int id PK
        +string name
        +string label
    }

    class KgLink {
        +int id PK
        +int source_id FK
        +int target_id FK
        +string relation_type
    }

    class Favorite {
        +int id PK
        +int user_id FK
        +string item_type
        +string item_name
        +int item_id
        +datetime created_at
    }

    class LearningTrace {
        +int id PK
        +int user_id FK
        +string action
        +string target_type
        +string target
        +datetime created_at
    }

    User "1" --> "0..*" ChatSession : 拥有
    User "1" --> "0..*" Favorite : 收藏
    User "1" --> "0..*" LearningTrace : 产生
    ChatSession "1" --> "0..*" ChatMessage : 包含
    KgNode "1" --> "0..*" KgLink : 作为源节点 source
    KgNode "1" --> "0..*" KgLink : 作为目标节点 target

    note for Favorite "联合唯一约束 (user_id, item_type, item_name)"
    note for LearningTrace "user_id 可空；created_at 建索引"
    note for KgNode "label ∈ {herb, formula, disease, symptom}"
    note for Herb "无外键关联：草药字典与图谱相互独立"
```

**说明**：

- `User → ChatSession → ChatMessage` 是一对多级联（会话删除时消息级联删除）。
- `KgNode / KgLink` 自成一域：图谱节点通过 `KgLink` 的 source/target 形成**自反多对多**网络（症状—证型—方剂—中药），不与其他表设置外键，便于独立重建。
- `Favorite` / `LearningTrace` 是学习中心模块，均以 `user_id` 关联用户，驱动个人统计与数据大屏。
- `Herb` 独立存在：草药字典由本地模型识别与视觉大模型生成共同维持，不与其他表关联。

---

## 图 2 时序图 — AI 问诊三段式流程（核心）

```mermaid
sequenceDiagram
    autonumber
    actor S as 学生
    participant FE as 前端 React
    participant API as 后端 chat 路由
    participant EXT as 症状抽取(LLM)
    participant ENG as 本地辨证引擎
    participant LLM as 大模型(表达层)
    participant DB as MySQL

    S->>FE: 输入口语症状「怕冷、不出汗…」
    FE->>API: POST /api/chat/message (JWT)
    API->>DB: 保存用户消息 + 记 consult 轨迹
    API->>DB: 读取全对话历史

    Note over API,EXT: ① 抽取 —— 只做「口语 → 术语」翻译
    API->>EXT: 抽取标准症状（输出硬约束在 60 词表内）
    EXT-->>API: ["恶寒重","无汗","头身疼痛","鼻塞流涕"]
    Note right of API: 抽取失败则返回 None，跳过后续事件

    Note over API,ENG: ② 推理 —— 在本地算法完成
    API->>ENG: classify_symptoms(症状)
    ENG-->>API: 证型/置信度/方剂/中药（纯本地，无网络）

    API->>API: 构造系统提示词：注入本地结论 + 禁止自行诊断

    API-->>FE: SSE 事件 syndrome（★ 先于正文推送）
    FE->>FE: 侧栏实时更新症状标签与证型候选

    Note over API,LLM: ③ 表达 —— 只做语言组织
    API->>LLM: 流式生成（system=注入结论的提示词）
    LLM-->>API: content 增量
    API-->>FE: SSE 事件 content（逐块）
    FE->>S: 打字机式渲染回答

    API->>DB: 保存助手回复 + 思维链
    API-->>FE: SSE 事件 done
    FE->>S: 侧栏显示算法结论，正文显示模型表达
```

**这页图的要点**：三段职责分明 —— ① 抽取是**翻译**、② 推理是**本地算法**、③ 表达是**语言组织**。事件顺序 `syndrome → content → done` 是本系统「本地为主」最直接的证据。

---

## 图 3 时序图 — 草药识别多级兜底

```mermaid
sequenceDiagram
    autonumber
    actor S as 学生
    participant FE as 前端 React
    participant API as 后端 herb 路由
    participant CNN as 本地 CNN 模型
    participant VIS as 视觉大模型
    participant DB as MySQL

    S->>FE: 上传草药图片
    FE->>API: POST /api/herb/recognize
    API->>API: 保存图片 + 计算感知哈希 pHash

    alt 用户手动指定药名
        API->>API: 直接采用（最高优先）
    else 未手动指定
        API->>CNN: classify_herb_image(图片)
        CNN-->>API: 类别 + softmax 置信度
        alt 置信度 ≥ 0.85
            API->>API: 采纳本地识别结果
        else 置信度 < 0.85（模型拿不准）
            API->>DB: 按 pHash 查 herbs.image_hash
            alt 哈希命中（同一张图上传过）
                DB-->>API: 药名（秒级返回）
            else 哈希未命中
                API->>VIS: 图片识别（视觉模型）
                VIS-->>API: 药名
                Note right of API: 拒语（如「无法识别」）按黑名单丢弃
            end
        end
    end

    API->>DB: 查询草药详情；未收录则生成并写入
    API-->>FE: 识别结果 + 来源标识
    FE->>S: 展示药名、四气五味、归经、功效、经典方剂

    Note over API,FE: 来源标识 ∈ {manual, local_model, image_cache, deepseek_vision, need_manual_input}
```

**这页图的要点**：五级兜底体现「宁可说『不确定』，也不给自信的错误答案」——置信度门控是关键设计。

---

## 图 4 时序图 — 用户登录与 JWT 鉴权

```mermaid
sequenceDiagram
    autonumber
    actor S as 学生
    participant FE as 前端 React
    participant AUTH as 后端 auth 路由
    participant API as 受保护接口
    participant DB as MySQL

    S->>FE: 输入用户名与密码
    FE->>AUTH: POST /api/auth/login
    AUTH->>DB: 按 username 查询用户
    DB-->>AUTH: password_hash
    AUTH->>AUTH: bcrypt 校验密码

    alt 校验失败
        AUTH-->>FE: 401 用户名或密码错误
        FE->>S: 显示错误提示
    else 校验成功
        AUTH->>AUTH: 签发 JWT（sub=user_id, exp=24h）
        AUTH-->>FE: 200 + access_token
        FE->>FE: 存入 localStorage

        S->>FE: 访问受保护功能（如收藏）
        FE->>API: 请求（拦截器自动注入 Bearer token）
        API->>API: require_user 解析 JWT 并查询用户

        alt token 缺失或无效
            API-->>FE: 401 请先登录
            FE->>FE: 清除本地 token，跳转登录页
        else token 有效
            API->>DB: 按 current_user.id 限定范围查询
            DB-->>API: 该用户的数据
            API-->>FE: 200 + 数据
            FE->>S: 仅展示当前用户自己的数据
        end
    end
```

**这页图的要点**：JWT 无状态鉴权 + **查询一律以 `current_user.id` 限定范围**，这是防止越权访问他人数据的关键。

---

## 附：如何重新生成 PNG

```bash
python make_diagrams.py
```

脚本会用 matplotlib 把上面四张图渲染到 `docs/diagrams/` 下（PNG，可直接插入论文）。修改图内容时，请同时更新本文件的 Mermaid 源码与 `make_diagrams.py` 中的绘制定义。
