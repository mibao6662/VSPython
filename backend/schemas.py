# -*- coding: utf-8 -*-
"""Pydantic 请求/响应模型 — 所有 API 的数据验证与序列化"""

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════
# 用户认证
# ═══════════════════════════════════════════════════════════════

class UserRegister(BaseModel):
    username: str = Field(..., min_length=2, max_length=50, description="用户名（学号/邮箱）")
    password: str = Field(..., min_length=6, max_length=128, description="明文密码")


class UserLogin(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="明文密码")


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT 令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
    username: str = Field(..., description="用户名")


# ═══════════════════════════════════════════════════════════════
# 问诊会话
# ═══════════════════════════════════════════════════════════════

class SessionCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="会话标题")


class SessionResponse(BaseModel):
    id: int
    title: str
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    session_id: int = Field(..., description="所属会话ID")
    content: str = Field(..., min_length=1, description="用户发送的消息")


class MessageResponse(BaseModel):
    id: int
    session_id: int
    sender: str
    content: str
    reasoning_content: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ═══════════════════════════════════════════════════════════════
# 草药识别
# ═══════════════════════════════════════════════════════════════

class HerbDetail(BaseModel):
    name: str = Field(..., description="草药名称")
    properties: str = Field(default="", description="四气五味")
    meridian_entry: str = Field(default="", description="归经")
    functions: str = Field(default="", description="主要功效")
    typical_formulas: str = Field(default="[]", description="经典方剂（JSON）")

    model_config = {"from_attributes": True}


class HerbRecognizeResponse(BaseModel):
    recognized_name: str = Field(..., description="识别出的草药名称")
    details: Optional[HerbDetail] = None
    source: str = Field(default="database", description="数据来源: 'database' 或 'deepseek'")


# ═══════════════════════════════════════════════════════════════
# 知识图谱
# ═══════════════════════════════════════════════════════════════

class GraphNode(BaseModel):
    id: int
    name: str
    category: str = Field(..., alias="label", description="节点类型")

    model_config = {"from_attributes": True, "populate_by_name": True}


class GraphLink(BaseModel):
    source: int = Field(..., alias="source_id", description="源节点ID")
    target: int = Field(..., alias="target_id", description="目标节点ID")
    value: str = Field(..., alias="relation_type", description="关系描述")

    model_config = {"from_attributes": True, "populate_by_name": True}


class GraphResponse(BaseModel):
    nodes: List[GraphNode]
    links: List[GraphLink]


class DegreeEntry(BaseModel):
    name: str
    label: str
    degree: int
    centrality: float


class GraphStats(BaseModel):
    node_counts: dict[str, int]
    relation_counts: dict[str, int]
    total_nodes: int
    total_links: int
    top_degree: List[DegreeEntry]


class SimilarFormulaItem(BaseModel):
    name: str
    similarity: float
    shared_herbs: List[str]


class SimilarFormulaResponse(BaseModel):
    formula: str
    top_k: int
    results: List[SimilarFormulaItem]


# ═══════════════════════════════════════════════════════════════
# 本地辨证
# ═══════════════════════════════════════════════════════════════

class SymptomDiagnoseRequest(BaseModel):
    symptoms: list[str] = Field(..., min_length=1, description="症状标签列表")


class SyndromeResult(BaseModel):
    syndrome: str
    confidence: float
    matched: list[str]
    formulas: list[str]
    herbs: list[str]


class SymptomDiagnoseResponse(BaseModel):
    results: list[SyndromeResult]
    ai_note: Optional[str] = None


# ═══════════════════════════════════════════════════════════════
# 学习中心（收藏 / 轨迹 / 个人统计）
# ═══════════════════════════════════════════════════════════════

FAVORITE_TYPES = ("herb", "formula", "syndrome")


class FavoriteCreate(BaseModel):
    item_type: str = Field(..., description="收藏类型: herb/formula/syndrome")
    item_name: str = Field(..., min_length=1, max_length=100, description="对象名")
    item_id: Optional[int] = Field(default=None, description="对象ID（可为空）")


class FavoriteResponse(BaseModel):
    id: int
    item_type: str
    item_name: str
    item_id: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class FavoriteListResponse(BaseModel):
    favorites: List[FavoriteResponse]
    total: int


class FavoriteToggleResponse(BaseModel):
    favorited: bool
    favorite: Optional[FavoriteResponse] = None


class TraceResponse(BaseModel):
    id: int
    action: str
    target_type: Optional[str] = None
    target: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class UserStatsResponse(BaseModel):
    favorites: int
    consultations: int
    diagnoses: int
    recognitions: int
    total_traces: int


# ═══════════════════════════════════════════════════════════════
# 数据大屏
# ═══════════════════════════════════════════════════════════════

class DailyTrendPoint(BaseModel):
    date: str = Field(..., description="日期 YYYY-MM-DD")
    consultations: int = 0
    diagnoses: int = 0
    recognitions: int = 0


class HotItem(BaseModel):
    name: str
    count: int


class DashboardResponse(BaseModel):
    total_users: int
    total_sessions: int
    total_messages: int
    total_nodes: int
    total_links: int
    node_counts: dict[str, int]
    consultations: int
    diagnoses: int
    recognitions: int
    trend: List[DailyTrendPoint]
    hot_formulas: List[HotItem]
    hot_herbs: List[HotItem]
    hot_syndromes: List[HotItem]
