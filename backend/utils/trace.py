# -*- coding: utf-8 -*-
"""学习轨迹埋点 — 统一的 add_trace 写入接口

在问诊/辨证/识别/收藏等动作点调用（同一请求的 db 会话），由调用方 commit。
"""

from typing import Optional

from sqlalchemy.orm import Session

from models.learning import LearningTrace


def add_trace(
    db: Session,
    action: str,
    *,
    user_id: Optional[int] = None,
    target_type: Optional[str] = None,
    target: Optional[str] = None,
) -> LearningTrace:
    """写入一条学习轨迹（不 commit，交由请求生命周期统一提交）。"""
    trace = LearningTrace(
        user_id=user_id,
        action=action,
        target_type=target_type,
        target=target,
    )
    db.add(trace)
    return trace
