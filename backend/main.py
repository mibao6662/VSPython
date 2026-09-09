# -*- coding: utf-8 -*-
"""FastAPI 应用入口 — 中医药智能问诊与学习平台"""

import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import UPLOAD_DIR, MODEL_CACHE_DIR
from database import init_db

# ── 日志 ────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# ── 生命周期 ────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭时的初始化与清理"""
    # 启动时
    logger.info("🚀 中医药智能问诊平台后端启动中...")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(MODEL_CACHE_DIR, exist_ok=True)
    init_db()
    logger.info("✅ 数据库表初始化完成")
    yield
    # 关闭时
    logger.info("👋 后端服务已关闭")


# ── FastAPI 实例 ────────────────────────────────────────
app = FastAPI(
    title="中医药智能问诊与学习平台 API",
    description="提供模拟问诊、中草药识别、知识图谱等核心功能",
    version="0.1.0",
    lifespan=lifespan,
)

# ── CORS 中间件 ─────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── 根路由（健康检查）───────────────────────────────────
@app.get("/")
def root():
    return {
        "service": "TCM Intelligent Consultation Platform",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


# ── 注册业务路由 ─────────────────────────────────────
from routers.auth import router as auth_router
from routers.chat import router as chat_router
from routers.herb import router as herb_router
from routers.kg import router as kg_router
from routers.syndrome import router as syndrome_router
from routers.learning import router as learning_router
from routers.dashboard import router as dashboard_router

app.include_router(auth_router, prefix="/api/auth", tags=["用户管理"])
app.include_router(chat_router, prefix="/api/chat", tags=["智能问诊"])
app.include_router(herb_router, prefix="/api/herb", tags=["草药识别"])
app.include_router(kg_router, prefix="/api/kg", tags=["知识图谱"])
app.include_router(syndrome_router, prefix="/api/syndrome", tags=["本地辨证"])
app.include_router(learning_router, prefix="/api", tags=["学习中心"])
app.include_router(dashboard_router, prefix="/api/dashboard", tags=["数据大屏"])


# ── 直接运行入口 ────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
