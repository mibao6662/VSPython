# -*- coding: utf-8 -*-
"""学习行为表 (favorites, learning_traces) — 收藏 + 学习轨迹"""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Favorite(Base):
    """收藏表 — 收藏证型/方剂/中药"""

    __tablename__ = "favorites"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "item_type", "item_name",
            name="uq_favorite_user_type_name",
            comment="同一用户对同一对象的收藏唯一",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="收藏ID"
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False, comment="关联的学生ID"
    )
    item_type: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="收藏对象类型: herb/formula/syndrome"
    )
    item_name: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="收藏对象名（如'四君子汤'）"
    )
    item_id: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="图谱/数据库中的对象ID（可为空）"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, server_default=func.now(), comment="收藏时间"
    )

    def __repr__(self) -> str:
        return f"<Favorite(id={self.id}, {self.item_type}:{self.item_name})>"


class LearningTrace(Base):
    """学习轨迹表 — 记录问诊/辨证/识别/收藏等行为（供个人统计与数据大屏）"""

    __tablename__ = "learning_traces"

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="轨迹ID"
    )
    user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=True,
        comment="关联用户ID（未登录操作可为空，仍计入全局统计）",
    )
    action: Mapped[str] = mapped_column(
        String(20), nullable=False,
        comment="行为类型: consult/diagnose/recognize/favorite",
    )
    target_type: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, comment="对象类型（如 syndrome/herb/formula）"
    )
    target: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True, comment="对象名（如证型/草药名）"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, server_default=func.now(),
        index=True, comment="发生时间",
    )

    def __repr__(self) -> str:
        return f"<LearningTrace(id={self.id}, action={self.action}, target={self.target})>"
