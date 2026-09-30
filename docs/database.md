# 数据库设计说明 — 表结构、E-R 图与数据清单

> 更新日期：2026-09-30
> 数据来源：**直接从运行中的 MySQL `tcm_db` 读取**（information_schema + 逐表 COUNT），非照抄设计文档。
> 对应 ER 图：`docs/diagrams/er_diagram.png`（由 `make_diagrams.py` 生成）

---

## 一、数据库概况

| 项目 | 配置 |
|------|------|
| 数据库类型 | MySQL Community Server **8.4.11**（LTS） |
| 库名 | `tcm_db` |
| 字符集 | `utf8mb4` |
| 驱动 | PyMySQL + SQLAlchemy 2.0 ORM |
| 表数量 | **8 张** |
| 外键约束 | **6 条** |
| 唯一约束 | 3 组（含 1 组联合唯一） |
| 建表方式 | 应用启动时 `Base.metadata.create_all()` 自动创建缺失表，无需手写 DDL |

---

## 二、E-R 图

![E-R 图](diagrams/er_diagram.png)

**实体关系说明**：

- `users` 是核心实体：`chat_sessions`、`favorites`、`learning_traces` 三表均以 `user_id` 外键指向它。
- `chat_sessions` 与 `chat_messages` 为一级、二级明细，形成 `users → chat_sessions → chat_messages` 的层级链。
- `kg_nodes` / `kg_links` 构成**自反多对多**网络：`kg_links.source_id` 与 `kg_links.target_id` **两条外键都指向 `kg_nodes.id`**，承载「症状—证型—方剂—中药」四层关系。
- `herbs` **与其它表无外键关联**（独立实体）：草药字典由本地模型识别与视觉大模型生成共同维持，不与图谱耦合，便于独立重建。

### Mermaid 源码（可编辑）

```mermaid
erDiagram
    users ||--o{ chat_sessions : "拥有"
    users ||--o{ favorites : "收藏"
    users ||--o{ learning_traces : "产生"
    chat_sessions ||--o{ chat_messages : "包含"
    kg_nodes ||--o{ kg_links : "作为源节点(source_id)"
    kg_nodes ||--o{ kg_links : "作为目标节点(target_id)"

    users {
        int id PK "用户唯一ID"
        varchar username UK "用户名(学号/邮箱)"
        varchar password_hash "bcrypt加密后的密码"
        datetime created_at "注册时间"
    }
    chat_sessions {
        int id PK "会话ID"
        int user_id FK "关联的学生ID"
        varchar title "会话标题"
        datetime created_at "创建时间"
    }
    chat_messages {
        int id PK "消息ID"
        int session_id FK "关联的会话ID"
        varchar sender "发送方 user/assistant"
        text content "对话文本"
        text reasoning_content "模型思维链(可空)"
        datetime created_at "发送时间"
    }
    herbs {
        int id PK "草药ID"
        varchar name UK "草药名称"
        varchar properties "四气五味"
        varchar meridian_entry "归经"
        text functions "主要功效"
        text typical_formulas "经典方剂(JSON)"
        varchar image_path "图片路径"
        varchar image_hash "图片感知哈希"
    }
    kg_nodes {
        int id PK "节点唯一ID"
        varchar name "节点名"
        varchar label "类型 herb/formula/disease/symptom"
    }
    kg_links {
        int id PK "关系唯一ID"
        int source_id FK "源节点ID"
        int target_id FK "目标节点ID"
        varchar relation_type "关系描述"
    }
    favorites {
        int id PK "收藏ID"
        int user_id FK "关联的学生ID"
        varchar item_type "herb/formula/syndrome"
        varchar item_name "收藏对象名"
        int item_id "对象ID(可空)"
        datetime created_at "收藏时间"
    }
    learning_traces {
        int id PK "轨迹ID"
        int user_id FK "关联用户ID(可空)"
        varchar action "consult/diagnose/recognize/favorite"
        varchar target_type "对象类型"
        varchar target "对象名"
        datetime created_at "发生时间(索引)"
    }
```

---

## 三、数据字典（表结构明细）

### 3.1 用户与会话

| 表 | 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|---|
| **users** | id | int | PK, 自增 | 用户唯一ID |
| | username | varchar(50) | **UNIQUE**, NOT NULL | 用户名（学号/邮箱） |
| | password_hash | varchar(255) | NOT NULL | bcrypt 加盐哈希 |
| | created_at | datetime | NOT NULL, 默认 now() | 注册时间 |
| **chat_sessions** | id | int | PK, 自增 | 会话ID |
| | user_id | int | **FK → users.id**, NOT NULL | 关联学生 |
| | title | varchar(100) | NOT NULL | 会话标题 |
| | created_at | datetime | NOT NULL, 默认 now() | 创建时间 |
| **chat_messages** | id | int | PK, 自增 | 消息ID |
| | session_id | int | **FK → chat_sessions.id**, NOT NULL | 所属会话 |
| | sender | varchar(10) | NOT NULL | `user` / `assistant` |
| | content | text | NOT NULL | 对话正文 |
| | reasoning_content | text | **可空** | 模型思维链（教学展示用） |
| | created_at | datetime | NOT NULL, 默认 now() | 发送时间 |

### 3.2 草药字典

| 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|
| id | int | PK, 自增 | 草药ID |
| name | varchar(50) | **UNIQUE**, NOT NULL | 草药名称 |
| properties | varchar(100) | NOT NULL | 四气五味（如「甘，平」） |
| meridian_entry | varchar(100) | NOT NULL | 归经 |
| functions | text | NOT NULL | 主要功效 |
| typical_formulas | text | NOT NULL | 经典方剂（JSON 数组） |
| image_path | varchar(255) | NOT NULL | 本地上传图片路径 |
| image_hash | varchar(64) | NOT NULL | 感知哈希，用于同图二次识别 |

### 3.3 知识图谱

| 表 | 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|---|
| **kg_nodes** | id | int | PK, 自增 | 节点唯一ID |
| | name | varchar(100) | NOT NULL | 节点名（如「人参」「四君子汤」） |
| | label | varchar(20) | NOT NULL | `herb` / `formula` / `disease` / `symptom` |
| **kg_links** | id | int | PK, 自增 | 关系唯一ID |
| | source_id | int | **FK → kg_nodes.id**, NOT NULL | 源节点 |
| | target_id | int | **FK → kg_nodes.id**, NOT NULL | 目标节点 |
| | relation_type | varchar(50) | NOT NULL | 如「表现为」「对应方剂」「组成药方（君）」 |

### 3.4 学习中心

| 表 | 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|---|
| **favorites** | id | int | PK, 自增 | 收藏ID |
| | user_id | int | **FK → users.id**, NOT NULL | 关联学生 |
| | item_type | varchar(20) | NOT NULL | `herb` / `formula` / `syndrome` |
| | item_name | varchar(100) | NOT NULL | 收藏对象名 |
| | item_id | int | **可空** | 图谱中的对象ID |
| | created_at | datetime | NOT NULL, 默认 now() | 收藏时间 |
| | — | — | **UNIQUE (user_id, item_type, item_name)** | 同一用户对同一对象不可重复收藏 |
| **learning_traces** | id | int | PK, 自增 | 轨迹ID |
| | user_id | int | **FK → users.id, 可空** | 可空：设计上允许记录未登录操作 |
| | action | varchar(20) | NOT NULL | `consult` / `diagnose` / `recognize` / `favorite` |
| | target_type | varchar(20) | 可空 | 对象类型 |
| | target | varchar(100) | 可空 | 对象名 |
| | created_at | datetime | NOT NULL, **索引** | 供趋势聚合查询 |

---

## 四、数据库数据列表

> 以下为**当前实际数据**（2026-09-30 从库中直接读取）。数据库内容会随使用变化，此表为快照。

### 4.1 各表行数

| 表 | 行数 | 性质 |
|---|---:|---|
| `users` | 1 | 业务数据（真实注册用户） |
| `chat_sessions` | 5 | 业务数据 |
| `chat_messages` | 10 | 业务数据 |
| `favorites` | 0 | 业务数据（尚无收藏记录） |
| `learning_traces` | 12 | 业务数据 |
| `herbs` | 24 | 静态知识（含测试残留，见 4.5） |
| `kg_nodes` | 122 | 静态知识 |
| `kg_links` | 175 | 静态知识 |
| **合计** | **349** | |

### 4.2 知识图谱数据

**节点 122 个，按类型分布**：

| 类型 label | 数量 | 示例 |
|---|---:|---|
| `symptom` 症状 | 54 | 恶寒重、无汗、头身疼痛、苔薄白、脉浮紧 |
| `herb` 中药 | 43 | 人参、黄芪、当归、熟地黄、甘草、桂枝 |
| `formula` 方剂 | 14 | 四君子汤、四物汤、八珍汤、六味地黄丸、金匮肾气丸、桂枝汤 |
| `disease` 证型 | 11 | 脾胃气虚证、血虚证、气血两虚证、肾阴虚证、风寒表虚证 |

**关系 175 条，按类型分布**：

| 关系类型 | 数量 | 含义 |
|---|---:|---|
| 表现为 | 71 | 症状 → 证型 |
| 组成药方（佐） | 33 | 中药 → 方剂（佐药） |
| 组成药方（臣） | 21 | 中药 → 方剂（臣药） |
| 组成药方（君） | 19 | 中药 → 方剂（君药） |
| 组成药方（使） | 16 | 中药 → 方剂（使药） |
| 对应方剂 | 15 | 证型 → 方剂 |
| **合计** | **175** | |

> 关系方向约定：**`source = 中药`，`target = 方剂`**（组成药方类）；`source = 症状`，`target = 证型`（表现为）；`source = 证型`，`target = 方剂`（对应方剂）。

### 4.3 草药字典数据（24 行）

已收录药名：

> 人参、黄芪、当归、熟地黄、白术、茯苓、甘草、桂枝、麻黄、黄连、金银花、陈皮、川芎、丹参、枸杞子、肉桂、半夏、柴胡、白芍、黄芩、三七、**无法识别**、**荷叶**、**绿萝**

（前 21 项为规范药材；后 3 项为测试残留，见 4.5）

### 4.4 学习行为与问诊数据

**`learning_traces` 12 条，按行为分布**：

| 行为 | 数量 |
|---|---:|
| `recognize` 草药识别 | 6 |
| `consult` AI 问诊 | 3 |
| `diagnose` 辨证 | 3 |
| `favorite` 收藏 | 0 |

**`chat_sessions` 5 个会话**（与消息数）：

| 会话ID | 标题 | 消息数 |
|---|---:|---:|
| 1 | 新的问诊 | 5 |
| 3 | 2 | 3 |
| 6 | 新的问诊 | 0 |
| 7 | 新的问诊 | 0 |
| 8 | 新的问诊 | 2 |

### 4.5 ⚠️ 数据质量问题（如实记录）

`herbs` 表存在 **3 条测试残留数据**，均非真实药材：

| 名称 | 来源 | 建议 |
|---|---|---|
| `无法识别` | 早期缺陷产物：视觉模型的拒语曾被当作药名写库（该缺陷已修，加了拒语黑名单） | **删除** |
| `荷叶` | 草药识别功能测试过程中由视觉模型误判写入 | **删除**（若需保留应作为正式药材补充完整属性） |
| `绿萝` | 同上，测试过程写入 | **删除** |

**影响范围**：仅影响草药字典的条目数（24 应为 21），**不影响辨证、图谱与相似方剂推荐**（这三者读的是 `kg_*` 表与规则表，不读 `herbs`）。界面演示时若检索这三个词会返回无效记录。

**清理方式**（保留以备查，未执行）：

```sql
DELETE FROM herbs WHERE name IN ('无法识别', '荷叶', '绿萝');
```

> 未擅自执行删除——这些行不是本次会话创建的，且删除数据库数据属不可逆操作，需你确认后我再做。

---

## 五、数据一致性设计要点

1. **级联删除**：`User → ChatSession → ChatMessage` 在 ORM 层配置了 `cascade="all, delete-orphan"`（模型层），数据库层由外键约束保证引用完整性。
2. **收藏防重**：`favorites` 设联合唯一约束 `(user_id, item_type, item_name)`，并在接口层捕获 `IntegrityError` 回滚，处理并发重复点击。
3. **统计不落冗余表**：个人统计与数据大屏均由 `learning_traces` **实时聚合**得出，不单独维护统计表，避免双写不一致。
4. **可空外键的用途**：`learning_traces.user_id` 可空，设计上允许记录未登录操作（当前实现仅在登录时埋点）。
5. **未使用外键的取舍**：`herbs` 与图谱不建立外键关联——两者是独立的知识来源，图谱可单独重建而不影响草药字典。
