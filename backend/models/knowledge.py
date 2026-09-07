# -*- coding: utf-8 -*-
"""知识图谱节点表 (kg_nodes) & 关系表 (kg_links) — 用于 ECharts 渲染关系拓扑图"""

from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class KgNode(Base):
    """知识图谱节点"""
    __tablename__ = "kg_nodes"

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="节点唯一ID"
    )
    name: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="节点名（如'人参'、'脾虚证'、'四君子汤'）"
    )
    label: Mapped[str] = mapped_column(
        String(20), nullable=False,
        comment="节点类型: 'disease'(疾病), 'symptom'(症状), 'herb'(中药), 'formula'(药方)"
    )

    def __repr__(self) -> str:
        return f"<KgNode(id={self.id}, name='{self.name}', label='{self.label}')>"


class KgLink(Base):
    """知识图谱关系"""
    __tablename__ = "kg_links"

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="关系唯一ID"
    )
    source_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("kg_nodes.id"), nullable=False, comment="源节点ID"
    )
    target_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("kg_nodes.id"), nullable=False, comment="目标节点ID"
    )
    relation_type: Mapped[str] = mapped_column(
        String(50), nullable=False,
        comment="关系描述（如'表现为'、'对应中药'、'组成药方'）"
    )

    def __repr__(self) -> str:
        return f"<KgLink(id={self.id}, type='{self.relation_type}')>"
