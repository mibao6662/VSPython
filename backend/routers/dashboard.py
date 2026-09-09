# -*- coding: utf-8 -*-
"""数据大屏路由 — 全局聚合：用户/问诊/识别/图谱/趋势/热门排行"""

from collections import Counter
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.chat import ChatSession, ChatMessage
from models.knowledge import KgNode, KgLink
from models.learning import Favorite, LearningTrace
from schemas import DashboardResponse, DailyTrendPoint, HotItem

router = APIRouter()

TREND_DAYS = 7
TOP_N = 5


def _hot(items: Counter, top_n: int = TOP_N) -> list[HotItem]:
    return [HotItem(name=n, count=c) for n, c in items.most_common(top_n)]


@router.get("", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db)):
    """返回数据大屏所需的全局统计（供答辩演示，无需登录）"""
    total_users = db.query(User).count()
    total_sessions = db.query(ChatSession).count()
    total_messages = db.query(ChatMessage).count()

    # 图谱节点/关系（按 label 计数）
    node_counts: dict[str, int] = {}
    for label, cnt in (
        db.query(KgNode.label, func.count()).group_by(KgNode.label).all()
    ):
        node_counts[label] = cnt
    total_nodes = sum(node_counts.values())
    total_links = db.query(KgLink).count()

    # 累计各行为数（learning_traces）
    trace_counts = dict(
        db.query(LearningTrace.action, func.count())
        .group_by(LearningTrace.action)
        .all()
    )
    consultations = trace_counts.get("consult", 0)
    diagnoses = trace_counts.get("diagnose", 0)
    recognitions = trace_counts.get("recognize", 0)

    # 近 7 天趋势（按 created_at 聚合）
    today = date.today()
    start = datetime.combine(today - timedelta(days=TREND_DAYS - 1), datetime.min.time())
    recent = (
        db.query(LearningTrace.action, LearningTrace.created_at)
        .filter(LearningTrace.created_at >= start)
        .all()
    )
    by_day: dict[str, Counter] = {str((start.date() + timedelta(days=i))): Counter() for i in range(TREND_DAYS)}
    for action, ts in recent:
        day = str(ts.date()) if ts.date() >= start.date() else str(start.date())
        if day in by_day:
            by_day[day][action] += 1

    trend = [
        DailyTrendPoint(
            date=d,
            consultations=c.get("consult", 0),
            diagnoses=c.get("diagnose", 0),
            recognitions=c.get("recognize", 0),
        )
        for d, c in sorted(by_day.items())
    ]

    # 热门排行：方剂/草药按收藏数，证型按辨证命中数
    fav_q = db.query(Favorite.item_type, Favorite.item_name).all()
    formula_counter = Counter(n for t, n in fav_q if t == "formula")
    herb_counter = Counter(n for t, n in fav_q if t == "herb")

    syndrome_counter = Counter(
        target for target, in (
            db.query(LearningTrace.target)
            .filter(
                LearningTrace.action == "diagnose",
                LearningTrace.target.isnot(None),
            )
            .all()
        )
    )

    return DashboardResponse(
        total_users=total_users,
        total_sessions=total_sessions,
        total_messages=total_messages,
        total_nodes=total_nodes,
        total_links=total_links,
        node_counts=node_counts,
        consultations=consultations,
        diagnoses=diagnoses,
        recognitions=recognitions,
        trend=trend,
        hot_formulas=_hot(formula_counter),
        hot_herbs=_hot(herb_counter),
        hot_syndromes=_hot(syndrome_counter),
    )
