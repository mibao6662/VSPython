# -*- coding: utf-8 -*-
"""草药识别路由 — 上传图片 + 本地分类 + 手动输入 + 库内查询 + DeepSeek 兜底"""

import os, uuid, json, logging, base64, hashlib

from fastapi import APIRouter, File, UploadFile, Form, Depends, HTTPException
from sqlalchemy.orm import Session
import torch
from torchvision import transforms, models
from PIL import Image
import imagehash

from auth import get_current_user
from config import UPLOAD_DIR, MAX_UPLOAD_SIZE_MB, MODEL_CACHE_DIR, DEEPSEEK_VISION_MODEL
from database import get_db
from models.herb import Herb
from models.user import User
from schemas import HerbRecognizeResponse, HerbDetail
from utils.deepseek import generate_herb_info, chat_complete
from utils.trace import add_trace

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

# 本地模型采纳阈值：softmax 概率达到该值才接受本地识别结果，
# 否则认为模型拿不准（对真实图常因训练于合成数据而低置信），落到哈希缓存 / DeepSeek 兜底。
# 注：模型由合成图 + demo_images 4 类真图热身微调，仅对参与过微调的照片可靠，
#     阈值取 0.85 以挡住多数「自信但可能错」的未见图。
HERB_LOCAL_CONF_THRESHOLD = 0.85


def _accept_local_prediction(
    conf: float, top_name: str, threshold: float = HERB_LOCAL_CONF_THRESHOLD
) -> str | None:
    """置信度门控：>= 阈值才采纳本地结果，否则返回 None 交由兜底来源。"""
    if conf >= threshold:
        logger.info(f"本地模型识别: {top_name} (conf={conf:.2f})")
        return top_name
    logger.info(
        f"本地模型置信不足: top={top_name} conf={conf:.2f} (<{threshold}) → 转兜底"
    )
    return None


def classify_herb_image(image_path: str) -> str | None:
    """
    本地 MobileNetV3 分类（置信度阈值门控）。

    仅当最高类概率 >= HERB_LOCAL_CONF_THRESHOLD 才返回类名；
    否则返回 None，交由 哈希缓存 → DeepSeek 视觉 兜底，避免合成数据训练的
    模型在真实照片上自信地给出错误答案。
    """
    if _model is None or not _classes:
        return None
    img = Image.open(image_path).convert("RGB")
    tensor = _classify_transform(img).unsqueeze(0)
    with torch.no_grad():
        probs = torch.softmax(_model(tensor), dim=1)[0]
    conf = float(probs.max(0).values)
    idx = int(probs.max(0).indices)
    return _accept_local_prediction(conf, _classes[idx])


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
    current_user: User | None = Depends(get_current_user),
):
    """上传草药图片 → 本地模型 → 哈希缓存 → DeepSeek → 手动输入"""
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

    source = "database"

    # ── Step 1: 用户手动输入（显式覆盖，最高优先） ──
    if herb_name and herb_name.strip():
        herb_name = herb_name.strip()
        source = "manual"
        logger.info(f"手动输入: {herb_name}")

    # ── Step 2: 本地模型优先（置信度阈值内才采纳） ──
    if not herb_name:
        herb_name = classify_herb_image(filepath)
        if herb_name:
            source = "local_model"
            logger.info(f"本地模型: {herb_name}")

    # ── Step 3: 哈希指纹缓存（同一张图再次上传，秒识别） ──
    if not herb_name:
        matched = db.query(Herb).filter(Herb.image_hash == phash).first()
        if matched:
            herb_name = matched.name
            source = "image_cache"
            logger.info(f"哈希指纹命中: {herb_name}")

    # ── Step 4: DeepSeek 视觉兜底 ──
    if not herb_name:
        herb_name = await deepseek_identify_herb(filepath)
        if herb_name:
            source = "deepseek_vision"
            logger.info(f"DeepSeek 视觉: {herb_name}")

    # ── Step 5: 全部失败 → 需要手动输入 ──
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

    # 登录用户记一条识别轨迹（供个人统计/数据大屏）
    if current_user is not None:
        add_trace(
            db, "recognize", user_id=current_user.id,
            target_type="herb", target=herb.name,
        )
        db.commit()

    return HerbRecognizeResponse(
        recognized_name=herb.name,
        details=HerbDetail.model_validate(herb),
        source=source,
    )
