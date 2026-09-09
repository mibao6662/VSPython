# -*- coding: utf-8 -*-
"""ORM 模型包 — 导入此包即完成所有模型向 Base.metadata 的注册"""

from models.user import User
from models.chat import ChatSession, ChatMessage
from models.herb import Herb
from models.knowledge import KgNode, KgLink
from models.learning import Favorite, LearningTrace

__all__ = [
    "User",
    "ChatSession",
    "ChatMessage",
    "Herb",
    "KgNode",
    "KgLink",
    "Favorite",
    "LearningTrace",
]
