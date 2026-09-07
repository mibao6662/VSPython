# -*- coding: utf-8 -*-
"""中医药领域数据模型定义"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple


@dataclass
class Herb:
    """草药"""
    name: str                          # 中文名, e.g. "人参"
    pinyin: str                        # "ren shen"
    category: str                      # 分类: "补气药", "清热药", etc.
    nature: str                        # 药性: "温", "寒", "平", "热", "凉"
    taste: List[str]                   # 药味: ["甘", "微苦"]
    meridians: List[str]               # 归经: ["脾", "肺", "心"]
    functions: List[str]               # 功效: ["大补元气", "补脾益肺"]
    dosage: str                        # 用量: "3-9g"
    contraindications: List[str]       # 禁忌: ["实证", "热证"]
    description: str                   # 详细描述


@dataclass
class FormulaIngredient:
    """方剂中的一味药"""
    herb_name: str                     # 草药名称
    amount: str                        # 用量, e.g. "9g"
    role: str                          # 角色: "君", "臣", "佐", "使"


@dataclass
class Formula:
    """方剂"""
    name: str                          # 方名: "四君子汤"
    pinyin: str                        # 拼音
    category: str                      # 分类: "补益剂", "解表剂", etc.
    source: str                        # 出处: "《太平惠民和剂局方》"
    composition: List[FormulaIngredient]  # 药物组成
    functions: List[str]               # 功效: ["益气健脾"]
    indications: List[str]             # 主治证型
    symptoms: List[str]                # 针对症状
    usage: str                         # 用法
    explanation: str                   # 方解
    contraindications: List[str]       # 禁忌


@dataclass
class Syndrome:
    """证型"""
    name: str                          # 证名: "脾胃气虚证"
    category: str                      # 分类: "虚证", "实证", etc.
    description: str                   # 证型描述
    key_symptoms: List[str]            # 主症 (权重=3)
    secondary_symptoms: List[str]      # 次症 (权重=1)
    tongue: str                        # 舌象
    pulse: str                         # 脉象
    related_formulas: List[str]        # 相关方剂
    principle: str                     # 治则


@dataclass
class Concept:
    """中医理论概念"""
    name: str                          # 概念名称
    category: str                      # 分类: "基础理论", "诊断", etc.
    keywords: List[str]                # 搜索关键词
    content: str                       # 详细解释


@dataclass
class Answer:
    """问答结果"""
    question: str
    intent: str                        # "herb"|"formula"|"syndrome"|"concept"|"unknown"
    matched_entity: Optional[str]      # 匹配到的实体名称
    content: str                       # 格式化的答案文本
    confidence: float                  # 置信度 0.0-1.0


@dataclass
class Recommendation:
    """方剂推荐结果"""
    symptoms_input: List[str]          # 用户输入的症状
    top_syndrome: Optional[Syndrome]   # 最佳匹配证型
    syndrome_score: float              # 证型匹配得分
    alternative_syndromes: List[Tuple["Syndrome", float]]  # 备选证型
    recommended_formulas: List[Formula]  # 推荐方剂
    explanation: str                   # 完整解释
