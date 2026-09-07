# -*- coding: utf-8 -*-
"""本地辨证路由 — 纯规则匹配，不调外部 API"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas import SymptomDiagnoseRequest, SymptomDiagnoseResponse, SyndromeResult
from algorithms.syndrome import classify_symptoms

router = APIRouter()


@router.post("/diagnose", response_model=SymptomDiagnoseResponse)
def diagnose(body: SymptomDiagnoseRequest, db: Session = Depends(get_db)):
    """输入症状，用本地规则引擎匹配证型"""
    results = classify_symptoms(body.symptoms)
    # 当前为纯本地匹配，ai_note 预留（后续可接 DeepSeek 润色）
    return SymptomDiagnoseResponse(
        results=[SyndromeResult(**r) for r in results],
        ai_note=None,
    )
