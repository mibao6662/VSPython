# 数据库部署与运维说明

> 本文档说明本系统的数据库环境、启动方式、建表与灌数据流程，以及生产化加固建议。
> 更新日期：2026-09-16

---

## 一、当前使用的数据库

本系统**已使用 MySQL 8.4** 作为业务数据库（不是 SQLite，也不是 PostgreSQL）。

| 项目 | 实际配置 |
|------|----------|
| 数据库 | MySQL Community Server **8.4.11** LTS（Windows x64） |
| 安装位置 | `E:\MySQL` |
| 端口 | `3306` |
| 数据库名 | `tcm_db` |
| 字符集 | `utf8mb4`（中文内容必须，否则乱码） |
| 驱动 | `pymysql` |
| 访问方式 | SQLAlchemy 2.0 ORM，连接串由 `.env` 的 `TCM_DATABASE_URL` 决定 |

服务端脚本位于 `E:\MySQL`：`start_mysql.bat`（启动）、`status_mysql.bat`（查看状态）、`stop_mysql.bat`（停止）。

---

## 二、连接串配置

连接串从 `backend/.env` 读取，**不写在代码里**（`.env` 已加入 `.gitignore`）。

```
TCM_DATABASE_URL=mysql+pymysql://root:密码@localhost:3306/tcm_db?charset=utf8mb4
```

### ⚠️ 两个必须注意的坑

1. **密码中的 `@` 必须 URL 编码为 `%40`**
   例：密码 `Root@123456` → 连接串中写 `Root%40123456`。
   原因：SQLAlchemy 按 `@` 切分「用户信息」与「主机名」，密码里的裸 `@` 会让它把密码后半段误判成主机名，报连接失败。

2. **中文内容必须带 `?charset=utf8mb4`**，否则中文与 emoji 写不进去或是乱码。

**改完 `.env` 必须重启后端**——uvicorn 只在启动时读取一次环境变量。

---

## 三、建表与灌数据

### 3.1 建表（自动）

后端启动时会调用 `database.init_db()`，执行 `Base.metadata.create_all()`，**自动创建所有尚不存在的表**，无需手工执行 DDL。

当前共 **8 张表**：

| 表 | 用途 |
|---|---|
| `users` | 用户（学号/邮箱、bcrypt 密码哈希） |
| `chat_sessions` / `chat_messages` | 问诊会话与消息（含 DeepSeek 思维链字段） |
| `herbs` | 草药字典（含图片哈希指纹） |
| `kg_nodes` / `kg_links` | 知识图谱节点与关系 |
| `favorites` | 学习中心·收藏（联合唯一约束：用户+类型+名称） |
| `learning_traces` | 学习轨迹埋点（驱动个人统计与数据大屏） |

> `create_all` 只建缺失的表，**不会修改已存在表的结构**。若改了模型字段定义，需要自行 `ALTER TABLE` 或重建表。

### 3.2 灌静态知识数据

知识数据来自 `data/` 下的 JSON 数据集，由两个种子脚本导入：

```bash
cd backend
python seed.py        # 草药字典 herbs
python seed_kg.py     # 知识图谱 kg_nodes / kg_links（会先清空两表再重建）
```

`seed_kg.py` 会为方剂组成中引用、但草药数据集未收录的药味补建 herb 节点——这是为了让「组成药方」关系不被跳过（否则方剂组成残缺会拉偏相似方剂推荐）。当前灌入结果：**122 个节点 / 175 条关系**。

### 3.3 一键迁移脚本

`backend/migrate_to_prod_db.py` 可在换库时一键完成：安装驱动 → 打印连接串（密码打码）→ 建表 → 重灌静态数据 → 校验并打印表数与记录数。

```bash
cd backend
python migrate_to_prod_db.py
```

### 3.4 连接自检

```bash
cd backend
python test_db_connection.py
```

---

## 四、启动系统

```bash
# 方式一：一键启动（会先结束已有 python/node 进程，再分别开两个窗口）
start.bat

# 方式二：分别手动启动
cd backend  && python -m uvicorn main:app --port 9005
cd frontend && npx vite --port 5173
```

| 服务 | 端口 | 说明 |
|---|---|---|
| MySQL | 3306 | 需**先于后端**启动 |
| 后端 FastAPI | **9005** | 前端 `/api` 经 Vite 代理转发到此端口 |
| 前端 Vite | 5173 | 浏览器访问入口 |
| 接口文档 | 9005/docs | Swagger UI，可现场调试接口 |

> 启动顺序：MySQL → 后端 → 前端。**MySQL 未启动时后端虽能起，但所有涉及数据库的接口都会失败。**

---

## 五、数据迁移的范围说明

| 数据类型 | 迁移方式 |
|---------|---------|
| 静态知识（`herbs` / `kg_nodes` / `kg_links`） | ✅ 由 `seed.py` / `seed_kg.py` 重新灌入，无需迁移 |
| 用户业务数据（`users` / `chat_sessions` / `chat_messages` / `favorites` / `learning_traces`） | ⚠️ 需专门写导出导入脚本；如需保留需单独处理 |

---

## 六、生产化加固建议

若要真正部署上线，还需处理：

- **JWT 密钥**：`JWT_SECRET_KEY` 不要用默认值，换成长随机串
- **CORS 白名单**：`main.py` 中目前只允许 `localhost:5173/3000`，上线需加实际域名
- **数据库账号**：不要用 `root`，为应用单独建账号并只授予必要权限
- **`create_all` 不适用于生产**：字段变更应改用正式迁移工具（如 Alembic）
- **应用服务器**：开发用的 `uvicorn` 单进程不适合生产，应使用 `gunicorn`/`uvicorn workers` 多进程并置于反向代理之后
- **旧 API Key**：本项目 git 历史中曾提交过旧 DeepSeek key，**务必在 DeepSeek 后台确认旧 key 已停用**

---

## 七、回滚到 SQLite（应急）

若 MySQL 出问题需要快速恢复演示环境，把 `.env` 中的连接串改为 SQLite 并重启后端即可：

```
TCM_DATABASE_URL=sqlite:///./tcm_v2.db
```

后端启动时会自动建表；再跑一次 `seed.py` 与 `seed_kg.py` 灌入静态数据即可使用。MySQL 中的原数据不受影响。
