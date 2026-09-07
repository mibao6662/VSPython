# -*- coding: utf-8 -*-
"""SQLAlchemy 数据库引擎与会话工厂"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from config import DATABASE_URL

# ── 引擎 ────────────────────────────────────────────────
# SQLite 需要 check_same_thread=False 才能在 FastAPI 异步上下文中使用
engine = create_engine(
    DATABASE_URL,
    echo=False,                  # 生产环境关闭 SQL 日志
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

# ── 会话工厂 ────────────────────────────────────────────
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ── 声明式基类 ──────────────────────────────────────────
class Base(DeclarativeBase):
    """所有 ORM 模型的基类"""
    pass


# ── 依赖注入工具 ────────────────────────────────────────
def get_db():
    """FastAPI 依赖：每次请求获取一个数据库会话，请求结束后自动关闭"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """应用启动时调用：创建所有未存在的表"""
    # 延迟导入确保所有模型都已注册到 Base.metadata
    import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
