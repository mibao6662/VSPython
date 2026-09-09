# -*- coding: utf-8 -*-
"""应用配置中心"""

import os

# ── 项目根目录 ──────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── 从 .env 加载环境变量（若存在）─────────────────────────
# 优先读取后端目录下的 .env，用户配好连接串后无需改代码
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(BASE_DIR, ".env"))
except ImportError:
    pass  # 未安装 python-dotenv 时忽略，仍可用系统环境变量

# ── 数据库 ──────────────────────────────────────────────
DATABASE_URL = os.getenv(
    "TCM_DATABASE_URL",
    f"sqlite:///{os.path.join(BASE_DIR, 'tcm_v2.db')}",
)

# ── DeepSeek API ────────────────────────────────────────
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro")
# 图片识别专用视觉模型（deepseek-v4-flash 等文本模型不支持图片输入）
DEEPSEEK_VISION_MODEL = os.getenv(
    "DEEPSEEK_VISION_MODEL", "deepseek-v4-flash-vision-exp"
)

# ── JWT ─────────────────────────────────────────────────
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24  # 24 小时

# ── 文件上传 ────────────────────────────────────────────
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
MAX_UPLOAD_SIZE_MB = 10

# ── PyTorch 模型 ────────────────────────────────────────
MODEL_CACHE_DIR = os.path.join(BASE_DIR, "model_cache")
HERB_CLASSES_JSON = os.path.join(BASE_DIR, "herb_classes.json")
