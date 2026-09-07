# -*- coding: utf-8 -*-
"""知识图谱路由 — 返回 ECharts 渲染所需的数据"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.knowledge import KgNode, KgLink
from schemas import GraphResponse, GraphNode, GraphLink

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
