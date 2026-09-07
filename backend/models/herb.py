# -*- coding: utf-8 -*-
"""中药字典表 (herbs) — 由本地模型分类和 DeepSeek 数据生成共同维持"""

from sqlalchemy import String, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Herb(Base):
    __tablename__ = "herbs"

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="草药ID"
    )
    name: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, comment="草药名称"
    )
    properties: Mapped[str] = mapped_column(
        String(100), default="", comment="四气五味（如'甘，平'）"
    )
    meridian_entry: Mapped[str] = mapped_column(
        String(100), default="", comment="归经（如'归脾、肺、心、胃经'）"
    )
    functions: Mapped[str] = mapped_column(
        Text, default="", comment="主要功效（如'补脾益气，清热解毒，祛痰止咳'）"
    )
    typical_formulas: Mapped[str] = mapped_column(
        Text, default="[]",
        comment="经典含有此药的方剂（JSON格式存储，如'[\"四君子汤\"]'）"
    )
    image_path: Mapped[str] = mapped_column(
        String(255), default="", comment="本地上传保存的原始图片路径"
    )
    image_hash: Mapped[str] = mapped_column(
        String(64), default="", comment="图片感知哈希值（用于二次识别）"
    )

    def __repr__(self) -> str:
        return f"<Herb(id={self.id}, name='{self.name}')>"
