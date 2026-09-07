# -*- coding: utf-8 -*-
"""中医药知识库 — 加载 JSON 数据并构建内存索引"""

import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set

from .models import Herb, Formula, FormulaIngredient, Syndrome, Concept
from .utils import fuzzy_match, fuzzy_find_best


class KnowledgeBase:
    """中医药知识库，负责加载、索引和查询所有领域数据。"""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            # 默认：从 knowledge_base.py 位置向上两级到项目根，再进入 data/
            data_dir = Path(__file__).resolve().parent.parent / "data"
        self.data_dir = Path(data_dir)
        self._load_all()
        self._build_indexes()

    # ─── 加载 ─────────────────────────────────────────

    def _load_all(self):
        """加载全部 JSON 数据文件并反序列化。"""
        self.herbs: List[Herb] = self._load_herbs()
        self.formulas: List[Formula] = self._load_formulas()
        self.syndromes: List[Syndrome] = self._load_syndromes()
        self.concepts: List[Concept] = self._load_concepts()
        self.symptom_map: Dict[str, List[str]] = self._load_json("symptom_syndrome_map.json")

    def _load_json(self, filename: str) -> dict:
        """加载单个 JSON 文件。"""
        path = self.data_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"知识库数据文件未找到: {path}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_herbs(self) -> List[Herb]:
        raw = self._load_json("herbs.json")
        return [Herb(**item) for item in raw]

    def _load_formulas(self) -> List[Formula]:
        raw = self._load_json("formulas.json")
        formulas = []
        for item in raw:
            composition = [FormulaIngredient(**ing) for ing in item.pop("composition", [])]
            formulas.append(Formula(composition=composition, **item))
        return formulas

    def _load_syndromes(self) -> List[Syndrome]:
        raw = self._load_json("syndromes.json")
        return [Syndrome(**item) for item in raw]

    def _load_concepts(self) -> List[Concept]:
        raw = self._load_json("concepts.json")
        return [Concept(**item) for item in raw]

    # ─── 索引构建 ─────────────────────────────────────

    def _build_indexes(self):
        """构建各种内存索引以加速查询。"""
        # 名称索引
        self._herb_index: Dict[str, Herb] = {h.name: h for h in self.herbs}
        self._formula_index: Dict[str, Formula] = {f.name: f for f in self.formulas}
        self._syndrome_index: Dict[str, Syndrome] = {s.name: s for s in self.syndromes}
        self._concept_index: Dict[str, Concept] = {c.name: c for c in self.concepts}

        # 关键词索引 (用于全文搜索)
        self._keyword_index: Dict[str, List] = {}
        for herb in self.herbs:
            for kw in self._herb_keywords(herb):
                self._keyword_index.setdefault(kw, []).append(("herb", herb))
        for formula in self.formulas:
            for kw in self._formula_keywords(formula):
                self._keyword_index.setdefault(kw, []).append(("formula", formula))
        for syndrome in self.syndromes:
            for kw in self._syndrome_keywords(syndrome):
                self._keyword_index.setdefault(kw, []).append(("syndrome", syndrome))
        for concept in self.concepts:
            for kw in concept.keywords:
                self._keyword_index.setdefault(kw, []).append(("concept", concept))

        # 所有实体名称集合
        self._all_entity_names: Set[str] = (
            set(self._herb_index.keys())
            | set(self._formula_index.keys())
            | set(self._syndrome_index.keys())
            | set(self._concept_index.keys())
        )

        # 所有关键词集合
        self._all_keywords: Set[str] = set(self._keyword_index.keys())

    @staticmethod
    def _herb_keywords(h: Herb) -> List[str]:
        return [h.name, h.pinyin] + h.functions + h.meridians + [h.nature] + h.taste + [h.category]

    @staticmethod
    def _formula_keywords(f: Formula) -> List[str]:
        kws = [f.name, f.pinyin, f.category] + f.functions + f.indications + f.symptoms
        for ing in f.composition:
            kws.append(ing.herb_name)
        return kws

    @staticmethod
    def _syndrome_keywords(s: Syndrome) -> List[str]:
        return [s.name, s.category] + s.key_symptoms + s.secondary_symptoms + [s.tongue, s.pulse, s.principle]

    # ─── 公共查询 API ─────────────────────────────────

    # -- 精确查询 --

    def get_herb(self, name: str) -> Optional[Herb]:
        return self._herb_index.get(name)

    def get_formula(self, name: str) -> Optional[Formula]:
        return self._formula_index.get(name)

    def get_syndrome(self, name: str) -> Optional[Syndrome]:
        return self._syndrome_index.get(name)

    def get_concept(self, name: str) -> Optional[Concept]:
        return self._concept_index.get(name)

    # -- 模糊查询 --

    def fuzzy_find_entity(self, name: str, threshold: float = 0.6) -> Optional[Tuple[str, float]]:
        """在所有实体名称中模糊查找，返回最佳匹配的 (实体名, 得分)。"""
        return fuzzy_find_best(name, list(self._all_entity_names), threshold)

    def fuzzy_find_herb(self, name: str, threshold: float = 0.6) -> Optional[Tuple[str, float]]:
        """模糊查找草药名。"""
        return fuzzy_find_best(name, list(self._herb_index.keys()), threshold)

    def fuzzy_find_formula(self, name: str, threshold: float = 0.6) -> Optional[Tuple[str, float]]:
        """模糊查找方剂名。"""
        return fuzzy_find_best(name, list(self._formula_index.keys()), threshold)

    def fuzzy_find_syndrome(self, name: str, threshold: float = 0.6) -> Optional[Tuple[str, float]]:
        """模糊查找证型名。"""
        return fuzzy_find_best(name, list(self._syndrome_index.keys()), threshold)

    # -- 关键词搜索 --

    def search_keyword(self, keyword: str) -> List[Tuple[str, object]]:
        """根据关键词搜索所有实体类型，返回 [(实体类型, 实体对象), ...]"""
        return self._keyword_index.get(keyword, [])

    def search_any_keyword(self, keywords: List[str]) -> List[Tuple[str, object]]:
        """批量关键词搜索。"""
        results = []
        for kw in keywords:
            results.extend(self._keyword_index.get(kw, []))
        return results

    # -- 分类查询 --

    def get_herbs_by_category(self, category: str) -> List[Herb]:
        return [h for h in self.herbs if h.category == category]

    def get_formulas_by_category(self, category: str) -> List[Formula]:
        return [f for f in self.formulas if f.category == category]

    def get_formulas_by_syndrome(self, syndrome_name: str) -> List[Formula]:
        """获取某证型关联的所有方剂。"""
        return [f for f in self.formulas if syndrome_name in f.indications]

    def get_syndromes_for_symptom(self, symptom: str) -> List[str]:
        """根据症状名获取关联的证型列表。"""
        return self.symptom_map.get(symptom, [])

    # -- 枚举查询 --

    def get_all_herb_names(self) -> List[str]:
        return list(self._herb_index.keys())

    def get_all_formula_names(self) -> List[str]:
        return list(self._formula_index.keys())

    def get_all_syndrome_names(self) -> List[str]:
        return list(self._syndrome_index.keys())

    def get_all_concept_names(self) -> List[str]:
        return list(self._concept_index.keys())

    def get_all_symptom_names(self) -> List[str]:
        return list(self.symptom_map.keys())

    def get_all_keywords(self) -> Set[str]:
        return self._all_keywords

    def get_all_entity_names(self) -> Set[str]:
        return self._all_entity_names

    # -- 统计 --

    def summary(self) -> str:
        return (
            f"知识库概况:\n"
            f"  草药: {len(self.herbs)} 种\n"
            f"  方剂: {len(self.formulas)} 首\n"
            f"  证型: {len(self.syndromes)} 种\n"
            f"  概念: {len(self.concepts)} 条\n"
            f"  症状映射: {len(self.symptom_map)} 条\n"
            f"  关键词索引: {len(self._keyword_index)} 个"
        )
