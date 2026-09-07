# -*- coding: utf-8 -*-
"""
数据库从 SQLite 迁移到生产数据库（PostgreSQL / MySQL）的一键脚本。

用法（Windows cmd）：
    cd backend
    python migrate_to_prod_db.py

它会自动：
  1. 按 TCM_DATABASE_URL 自动安装对应数据库驱动
  2. 打印当前连接串（密码打码）
  3. 建表（init_db -> create_all）
  4. 重灌静态知识数据（herbs + 知识图谱）
  5. 校验连接是否成功、表是否存在

注意：本脚本只迁移「静态知识数据」（草药、知识图谱）。
      users / chat_sessions 中的业务数据如需保留，请单独写迁移脚本。
"""

import os
import re
import sys

# 确保从 backend/ 目录运行
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# config 会自动读取 backend/.env
import config
from database import SessionLocal, init_db, engine

DATABASE_URL = config.DATABASE_URL


def mask_password(url: str) -> str:
    """把连接串里的密码打码，避免泄露"""
    return re.sub(r"(://[^:/@]+):([^@]+)@", r"\1:***@", url)


def ensure_driver(url: str) -> None:
    """根据连接串前缀自动安装所需驱动"""
    if url.startswith("postgresql"):
        print("[1/4] 检测到 PostgreSQL，确保 psycopg 已安装...")
        try:
            import psycopg  # noqa: F401
        except ImportError:
            from pip._internal import main as pip_main
            pip_main(["install", "psycopg[binary]"])
            print("   已安装 psycopg[binary]")
    elif url.startswith("mysql"):
        print("[1/4] 检测到 MySQL，确保 pymysql 已安装...")
        try:
            import pymysql  # noqa: F401
        except ImportError:
            from pip._internal import main as pip_main
            pip_main(["install", "pymysql"])
            print("   已安装 pymysql")
    else:
        print(f"[1/4] 当前仍为 SQLite（{url}）——无需额外驱动。")


def main() -> None:
    url = DATABASE_URL
    print("=" * 60)
    print("  数据库迁移到生产环境")
    print("=" * 60)
    print(f"  连接串: {mask_password(url)}")

    ensure_driver(url)

    # 建表
    print("[2/4] 初始化数据库表结构（init_db -> create_all）...")
    init_db()
    print("   建表完成")

    # 重灌静态知识数据
    print("[3/4] 灌入中草药数据（seed.py）...")
    try:
        import seed
        seed.seed_herbs()
    except Exception as exc:
        print(f"   [WARN] 草药数据灌入失败: {exc}")

    print("[4/4] 灌入知识图谱数据（seed_kg.py）...")
    try:
        import seed_kg
        seed_kg.seed_knowledge_graph()
    except Exception as exc:
        print(f"   [WARN] 知识图谱灌入失败: {exc}")

    # 校验
    print("-" * 60)
    print("  校验结果：")
    from sqlalchemy import inspect
    insp = inspect(engine)
    tables = insp.get_table_names()
    print(f"    数据库中共 {len(tables)} 张表: {', '.join(sorted(tables))}")

    if "herbs" in tables:
        from sqlalchemy import text
        db = SessionLocal()
        try:
            cnt = db.execute(text("SELECT COUNT(*) FROM herbs")).scalar()
            print(f"    herbs 表当前 {cnt} 条记录")
        except Exception as exc:
            print(f"    [WARN] 无法统计 herbs: {exc}")
        finally:
            db.close()

    print("-" * 60)
    print("✅ 迁移完成。请重启后端服务加载新连接串：")


if __name__ == "__main__":
    main()
