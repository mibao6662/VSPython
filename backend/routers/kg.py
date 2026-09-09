# -*- coding: utf-8 -*-
"""知识图谱路由 — 图谱渲染 + 图谱统计 + 相似方剂推荐"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from algorithms import graph_algo
from database import get_db
from models.knowledge import KgNode, KgLink
from schemas import (
    GraphResponse,
    GraphNode,
    GraphLink,
    GraphStats,
    SimilarFormulaResponse,
)

router = APIRouter()


@router.get("/graph", response_model=GraphResponse)
def get_graph(db: Session = Depends(get_db)):
    """返回知识图谱的节点和关系数据，供 ECharts 渲染"""
    nodes = db.query(KgNode).all()
    links = db.query(KgLink).all()

    return GraphResponse(
        nodes=[GraphNode.model_validate(n) for n in nodes],
        links=[GraphLink.model_validate(lnk) for lnk in links],
    )


@router.get("/stats", response_model=GraphStats)
def get_graph_stats(db: Session = Depends(get_db)):
    """图谱统计：节点数（按 label）、关系数（按 relation_type）、度中心度 Top-K"""
    stats = graph_algo.get_stats(db)
    return GraphStats.model_validate(stats)


@router.get("/similar-formula/{formula_name}", response_model=SimilarFormulaResponse)
def get_similar_formula(
    formula_name: str,
    top_k: int = Query(default=5, ge=1, le=10, description="返回的相似方剂条数"),
    db: Session = Depends(get_db),
):
    """按中药组成 Jaccard 相似度推荐最接近的 Top-K 方剂"""
    data = graph_algo.get_similar_formulas(db, formula_name, top_k)
    if data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="方剂不存在或缺少组成数据",
        )
    return SimilarFormulaResponse(**data)
