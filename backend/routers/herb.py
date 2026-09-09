# -*- coding: utf-8 -*-
"""草药识别路由 — 上传图片 + 本地分类 + 手动输入 + 库内查询 + DeepSeek 兜底"""

import os, uuid, json, logging, base64, hashlib

from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException
from sqlalchemy.orm import Session
import torch
from torchvision import transforms, models
from PIL import Image
import imagehash

from config import UPLOAD_DIR, MAX_UPLOAD_SIZE_MB, MODEL_CACHE_DIR, DEEPSEEK_VISION_MODEL
from database import get_db
from models.herb import Herb
from schemas import HerbRecognizeResponse, HerbDetail
from utils.deepseek import generate_herb_info, chat_complete

router = APIRouter()
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════
# 模型加载（启动时自动检测）
# ═══════════════════════════════════════════════════════
_model = None
_classes = []

def _load_model():
    global _model, _classes
    model_path = os.path.join(MODEL_CACHE_DIR, "herb_model.pth")
    class_path = os.path.join(MODEL_CACHE_DIR, "herb_classes.json")
    if not os.path.exists(model_path) or not os.path.exists(class_path):
        logger.info("未找到训练模型，使用 DeepSeek 识别")
        return
    with open(class_path, "r", encoding="utf-8") as f:
        _classes = json.load(f)
    _model = models.mobilenet_v3_small()
    _model.classifier[3] = torch.nn.Linear(_model.classifier[3].in_features, len(_classes))
    _model.load_state_dict(torch.load(model_path, map_location="cpu"))
    _model.eval()
    logger.info(f"已加载本地模型: {len(_classes)} 类")

_load_model()

_classify_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


def classify_herb_image(image_path: str) -> str | None:
    """
    本地 MobileNetV3 分类。
    注意：当前模型用合成数据训练，对真实草药图片识别率低。
    返回 None 会触发手动输入 → DeepSeek 兜底流程。
    待真实草药数据集训练后启用此分类器。
    """
    # TODO: 用真实草药图片数据集重新训练后，取消下面注释启用本地模型
    # if _model is None: return None
    # ...
    return None  # 当前始终走手动输入 → DeepSeek 兜底


async def deepseek_identify_herb(image_path: str) -> str | None:
    """
    调用 DeepSeek 视觉模型识别草药。

    注意：对话模型（deepseek-v4-flash/pro）不支持图片，须用 DEEPSEEK_VISION_MODEL。
    识别失败或给出「无法识别」类拒语时返回 None，触发手动输入兜底。
    """
    try:
        with open(image_path, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode()

        result = await chat_complete(
            [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
                        },
                        {
                            "type": "text",
                            "text": "这张图片中是什么中药？只回答中药名称，不要解释。",
                        },
                    ],
                }
            ],
            model=DEEPSEEK_VISION_MODEL,
        )
        name = result["content"].strip()
        # 清理输出
        for ch in "。，、\n：: ":
            name = name.replace(ch, "")
        # 拒语黑名单：视觉模型无法识别时可能回「无法识别/不知道」等，避免误当作新草药入库
        refusal = {"无法识别", "不确定", "不知道", "看不清", "不认识", "无法查看"}
        if not name or len(name) > 10 or name in refusal:
            return None
        return name
    except Exception as e:
        logger.warning(f"DeepSeek 图片识别失败: {e}")
        return None


# ═══════════════════════════════════════════════════════
# 路由
# ═══════════════════════════════════════════════════════

@router.post("/recognize", response_model=HerbRecognizeResponse)
async def recognize_herb(
    file: UploadFile = File(..., description="草药图片文件"),
    herb_name: str | None = Form(None, description="手动输入草药名"),
    db: Session = Depends(get_db),
):
    """上传草药图片 → 哈希指纹匹配 → 本地模型 → DeepSeek → 手动输入"""
    # ── 校验 ──
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(400, detail="请上传图片文件")
    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(400, detail=f"图片大小不能超过 {MAX_UPLOAD_SIZE_MB}MB")

    # ── 保存图片 ──
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = os.path.splitext(file.filename or "unknown.jpg")[1] or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(content)

    # ── 计算感知哈希（视觉指纹） ──
    phash = str(imagehash.phash(Image.open(filepath), hash_size=16))

    # ── Step 0: 哈希指纹匹配（同一张图第二次上传，秒识别） ──
    matched = db.query(Herb).filter(Herb.image_hash == phash).first()
    if matched:
        logger.info(f"哈希指纹命中: {matched.name}")
        return HerbRecognizeResponse(
            recognized_name=matched.name,
            details=HerbDetail.model_validate(matched),
            source="image_cache",
        )

    source = "database"

    # ── Step 1: 用户手动输入 ──
    if herb_name and herb_name.strip():
        herb_name = herb_name.strip()
        source = "manual"
        logger.info(f"手动输入: {herb_name}")

    # ── Step 2: 本地模型 ──
    if not herb_name:
        herb_name = classify_herb_image(filepath)
        if herb_name:
            source = "local_model"
            logger.info(f"本地模型: {herb_name}")

    # ── Step 3: DeepSeek 看图 ──
    if not herb_name:
        herb_name = await deepseek_identify_herb(filepath)
        if herb_name:
            source = "deepseek_vision"
            logger.info(f"DeepSeek 视觉: {herb_name}")

    # ── Step 4: 失败 → 需要手动输入 ──
    if not herb_name:
        try: os.remove(filepath)
        except OSError: pass
        return HerbRecognizeResponse(
            recognized_name="unknown", details=None, source="need_manual_input",
        )

    # ── 库内查询 ──
    herb = db.query(Herb).filter(Herb.name == herb_name).first()

    if herb is None:
        # DeepSeek 生成 + 写入（同时写入哈希指纹）
        try:
            info = await generate_herb_info(herb_name)
        except Exception:
            raise HTTPException(500, detail="AI 生成草药信息失败")
        herb = Herb(
            name=herb_name,
            properties=info["properties"],
            meridian_entry=info["meridian_entry"],
            functions=info["functions"],
            typical_formulas=info.get("typical_formulas", "[]"),
            image_path=filepath,
            image_hash=phash,
        )
        db.add(herb)
        db.commit()
        db.refresh(herb)
        logger.info(f"新草药入库: {herb_name} (hash={phash[:12]}...)")
    else:
        # 已存在 → 补充哈希指纹 + 路径
        herb.image_path = filepath
        if not herb.image_hash:
            herb.image_hash = phash
        db.commit()
        logger.info(f"草药更新: {herb_name}")

    return HerbRecognizeResponse(
        recognized_name=herb.name,
        details=HerbDetail.model_validate(herb),
        source=source,
    )
