# -*- coding: utf-8 -*-
"""本地辨证路由 — 纯规则匹配，不调外部 API"""
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models.user import User
from schemas import SymptomDiagnoseRequest, SymptomDiagnoseResponse, SyndromeResult
from algorithms.syndrome import classify_symptoms
from utils.trace import add_trace

router = APIRouter()


@router.post("/diagnose", response_model=SymptomDiagnoseResponse)
def diagnose(
    body: SymptomDiagnoseRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    """输入症状，用本地规则引擎匹配证型（登录用户会记录辨证轨迹）"""
    results = classify_symptoms(body.symptoms)
    # 登录用户记一条辨证轨迹（最高置信证型），供个人统计/数据大屏
    if current_user is not None and results:
        add_trace(
            db, "diagnose", user_id=current_user.id,
            target_type="syndrome", target=results[0]["syndrome"],
        )
        db.commit()
    # 当前为纯本地匹配，ai_note 预留（后续可接 DeepSeek 润色）
    return SymptomDiagnoseResponse(
        results=[SyndromeResult(**r) for r in results],
        ai_note=None,
    )
