# -*- coding: utf-8 -*-
"""学习中心路由 — 收藏增删/切换、学习轨迹、个人统计（均需登录）"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.learning import Favorite, LearningTrace
from auth import require_user
from utils.trace import add_trace
from schemas import (
    FavoriteCreate,
    FavoriteResponse,
    FavoriteListResponse,
    FavoriteToggleResponse,
    TraceResponse,
    UserStatsResponse,
    FAVORITE_TYPES,
)

router = APIRouter()


# ═══════════════════════════════════════════════════════════
# 收藏
# ═══════════════════════════════════════════════════════════

@router.get("/favorites", response_model=FavoriteListResponse)
def list_favorites(
    item_type: Optional[str] = Query(default=None, description="按类型过滤 herb/formula/syndrome"),
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """当前用户的收藏列表（可按类型过滤，按收藏时间倒序）"""
    q = db.query(Favorite).filter(Favorite.user_id == current_user.id)
    if item_type:
        q = q.filter(Favorite.item_type == item_type)
    favorites = q.order_by(Favorite.created_at.desc()).all()
    return FavoriteListResponse(favorites=favorites, total=len(favorites))


@router.post("/favorites/toggle", response_model=FavoriteToggleResponse)
def toggle_favorite(
    body: FavoriteCreate,
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """收藏/取消收藏切换。重复收藏则取消，否则新增。"""
    if body.item_type not in FAVORITE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"item_type 仅支持 {'/'.join(FAVORITE_TYPES)}",
        )
    exists = (
        db.query(Favorite)
        .filter(
            Favorite.user_id == current_user.id,
            Favorite.item_type == body.item_type,
            Favorite.item_name == body.item_name,
        )
        .first()
    )
    if exists:
        db.delete(exists)
        add_trace(
            db, "favorite", user_id=current_user.id,
            target_type=body.item_type, target=body.item_name,
        )
        db.commit()
        return FavoriteToggleResponse(favorited=False, favorite=None)

    fav = Favorite(
        user_id=current_user.id,
        item_type=body.item_type,
        item_name=body.item_name,
        item_id=body.item_id,
    )
    db.add(fav)
    try:
        db.flush()
        add_trace(
            db, "favorite", user_id=current_user.id,
            target_type=body.item_type, target=body.item_name,
        )
        db.commit()
    except IntegrityError:
        # 并发双击竞态：另一请求已插入同一条 → 回滚并按「取消收藏」处理
        db.rollback()
        existing = (
            db.query(Favorite)
            .filter(
                Favorite.user_id == current_user.id,
                Favorite.item_type == body.item_type,
                Favorite.item_name == body.item_name,
            )
            .first()
        )
        if existing is not None:
            db.delete(existing)
            db.commit()
        return FavoriteToggleResponse(favorited=False, favorite=None)
    db.refresh(fav)
    return FavoriteToggleResponse(favorited=True, favorite=FavoriteResponse.model_validate(fav))


@router.delete("/favorites/{favorite_id}")
def delete_favorite(
    favorite_id: int,
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """按 ID 取消收藏"""
    fav = db.query(Favorite).filter(
        Favorite.id == favorite_id, Favorite.user_id == current_user.id
    ).first()
    if not fav:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="收藏不存在")
    db.delete(fav)
    db.commit()
    return {"ok": True}


# ═══════════════════════════════════════════════════════════
# 学习轨迹 & 个人统计
# ═══════════════════════════════════════════════════════════

@router.get("/traces", response_model=list[TraceResponse])
def list_traces(
    limit: int = Query(default=30, ge=1, le=200, description="返回条数"),
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """当前用户最近的学习轨迹（按时间倒序）"""
    return (
        db.query(LearningTrace)
        .filter(LearningTrace.user_id == current_user.id)
        .order_by(LearningTrace.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/me/stats", response_model=UserStatsResponse)
def my_stats(
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """当前用户的个人统计"""
    traces = db.query(LearningTrace).filter(LearningTrace.user_id == current_user.id)

    def cnt(action: str) -> int:
        return traces.filter(LearningTrace.action == action).count()

    return UserStatsResponse(
        favorites=db.query(Favorite).filter(Favorite.user_id == current_user.id).count(),
        consultations=cnt("consult"),
        diagnoses=cnt("diagnose"),
        recognitions=cnt("recognize"),
        total_traces=traces.count(),
    )
