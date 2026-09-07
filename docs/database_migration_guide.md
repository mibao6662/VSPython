# 数据库迁移到生产环境指南

> 把项目从 SQLite 单文件数据库，迁移到 PostgreSQL 或 MySQL 生产数据库。

---

## 为什么需要这一步

当前项目用 SQLite（`tcm_v2.db` 单文件、零配置），很适合本地开发和答辩演示。但它：
- 不适合多用户并发写入（写入会锁全库）
- 不方便远程访问 / 云环境部署
- 没有成熟的权限管理系统

生产环境通常用 **PostgreSQL** 或 **MySQL**。你的代码已经用 SQLAlchemy 2.0 抽象了数据库层，**数据库切换完全由连接串 `DATABASE_URL` 决定**，业务代码几乎不用改。

---

## 推荐：PostgreSQL

| 特征 | PostgreSQL | MySQL |
|------|-----------|-------|
| 知识图谱 / JSON 支持 | ✅ 原生 JSONB，强 | 够用 |
| 生产默认 | ✅ 更现代主流 | 通用 |
| 中文编码 | ✅ UTF8 默认 | 需 `utf8mb4` |

**如果老师/课程明确要求 MySQL 就选 MySQL**，否则推荐 PostgreSQL。

---

## 迁移步骤（三步）

### 第 1 步：安装生产数据库驱动

```bash
# PostgreSQL（推荐）
pip install "psycopg[binary]"

# 或 MySQL（二选一）
pip install pymysql
```

### 第 2 步：配置连接串

复制样例文件：

```bash
copy backend\.env.example backend\.env
```

打开 `backend\.env`，把 `TCM_DATABASE_URL` 改成你的真实连接串。

**PostgreSQL 格式：**
```
TCM_DATABASE_URL=postgresql+psycopg://用户:密码@主机:5432/数据库名
```
> 需要先创建库：`CREATE DATABASE tcm_db;`

**MySQL 格式：**
```
TCM_DATABASE_URL=mysql+pymysql://用户:密码@主机:3306/数据库名?charset=utf8mb4
```
> 需要先创建库：`CREATE DATABASE tcm_db CHARACTER SET utf8mb4;`
> **中文内容必须带 `?charset=utf8mb4`**，否则会乱码/塞不进 emoji。

同时把 `DEEPSEEK_API_KEY`、`JWT_SECRET_KEY` 也改成生产值。

> `.env` 已加入 `.gitignore` 的话安全；若没有，**不要把真实密码提交到 git**。

### 第 3 步：一键迁移（灌数据 + 建表 + 校验）

```bash
cd backend
python migrate_to_prod_db.py
```

脚本会自动：
1. 按连接串自动安装额外驱动
2. 打印连接串（密码打码）
3. 建表（`init_db -> create_all`）
4. 重灌静态知识数据（`herbs` 草药 + 知识图谱）
5. 校验：打印表数量和 herbs 记录数

完成后，会看到类似输出：
```
    数据库中共 6 张表: chat_messages, chat_sessions, herbs, kg_links, kg_nodes, users
    herbs 表当前 120 条记录
✅ 迁移完成。请重启后端服务加载新连接串：
```

---

## 数据迁移的范围说明

| 数据类型 | 是否迁移 | 说明 |
|---------|---------|------|
| **静态知识**（herbs / kg_nodes / kg_links） | ✅ 自动 | 由 `seed.py` / `seed_kg.py` 重新灌入 |
| **用户业务数据**（users / chat_sessions / chat_messages） | ❌ 需手写 | 如需保留需写专门迁移脚本 |

如果你在 SQLite 里有真实用户和对话记录想保留，告诉我，我给你单独写数据导出脚本。

---

## 改进建议清单（生产加固）

切换到生产库后，为了真的能上线，还需要：

- **JWT 密钥**：别用默认值，换成长随机串
- **CORS 白名单**：`main.py` 里目前只允许 localhost，上线要加你的域名
- **密码安全**：`db.session` 复用 `check_same_thread` 已处理，但 PostgreSQL 建议用连接池（SQLAlchemy 默认会）
- **后端端口**：`main.py` 写死 `8000`，`start.bat` 用 `9005`，生产环境建议用 WSGI 服务器（如 gunicorn）代理

---

## 一键回滚（万一失败）

改回 `.env` 里的 `TCM_DATABASE_URL` 为 SQLite：
```
TCM_DATABASE_URL=sqlite:///./tcm_v2.db
```
重启后端即可回到本地 SQLite，原数据不受影响。
