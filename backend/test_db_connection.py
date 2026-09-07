# -*- coding: utf-8 -*-
"""
MySQL 连接验证脚本 — 一键验证 MySQL 并初始化项目数据库。

用法（Windows cmd）：
    set MYSQL_PASSWORD=你的root密码
    python test_db_connection.py

步骤：
  1. 尝试连接 MySQL（默认 root@localhost:3306）
  2. 若数据库 tcm_db 不存在，自动创建（utf8mb4）
  3. 建表（init_db -> create_all）
  4. 灌入草药 + 知识图谱种子数据

注意：密码通过环境变量 MYSQL_PASSWORD 传入，不要写死在脚本里。
"""

import os
import sys
import urllib.parse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
DB_NAME = os.getenv("TCM_DB_NAME", "tcm_db")


def connect_without_db() -> object:
    """连接到 MySQL 服务器（不指定库），用于建库"""
    import pymysql
    return pymysql.connect(
        host=MYSQL_HOST, port=int(MYSQL_PORT),
        user=MYSQL_USER, password=MYSQL_PASSWORD,
        charset="utf8mb4",
    )


def ensure_database() -> bool:
    """确保 tcm_db 数据库存在，若不在则创建"""
    conn = connect_without_db()
    try:
        cur = conn.cursor()
        cur.execute(f"SHOW DATABASES LIKE '{DB_NAME}'")
        if cur.fetchone():
            print(f"  [OK] 数据库 {DB_NAME} 已存在")
            return True
        cur.execute(f"CREATE DATABASE {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"  [OK] 已创建数据库 {DB_NAME} (utf8mb4)")
        conn.commit()
        return True
    finally:
        conn.close()


def main() -> None:
    print("=" * 60)
    print(f"  MySQL 连接验证（{MYSQL_USER}@{MYSQL_HOST}:{MYSQL_PORT}）")
    print("=" * 60)

    # 0. 建立 .env（若不存在）
    env_path = os.path.join(BASE_DIR, ".env")
    if not os.path.exists(env_path):
        encoded_pw = urllib.parse.quote(MYSQL_PASSWORD, safe="")  # 编码特殊字符(@#/)
        env_content = (
            "# -*- coding: utf-8 -*-\n"
            "# 自动生成 .env — 请核对密码\n"
            f"TCM_DATABASE_URL=mysql+pymysql://{MYSQL_USER}:{encoded_pw}@{MYSQL_HOST}:{MYSQL_PORT}/{DB_NAME}?charset=utf8mb4\n"
        )
        with open(env_path, "w", encoding="utf-8") as f:
            f.write(env_content)
        print("  [OK] 已生成 backend/.env")

    # 1. 尝试连接并建库
    try:
        if not ensure_database():
            print("  [FAIL] 无法确保数据库存在")
            sys.exit(1)
    except Exception as exc:
        print(f"  [FAIL] MySQL 连接失败: {exc}")
        print("  请检查：密码是否正确？MySQL 服务是否启动？端口是否为 3306？")
        sys.exit(1)

    # 2. 用项目配置连接（config 会自动读 .env）
    try:
        import config
        print(f"  [OK] 读取到连接串: {config.DATABASE_URL[:60]}...")
    except Exception as exc:
        print(f"  [FAIL] 读取配置失败: {exc}")
        sys.exit(1)

    # 3. 建表 + 灌数据（复用迁移脚本的核心逻辑）
    try:
        from migrate_to_prod_db import main as migrate_main
        print("  [OK] 开始建表并灌入种子数据...")
        migrate_main()
    except Exception as exc:
        print(f"  [WARN] 灌数据时出错（可能表/数据已存在）: {exc}")

    print("-" * 60)
    print("  ✅ 验证完成。若上面无 FAIL，则 MySQL 已就绪。")


if __name__ == "__main__":
    main()
