# -*- coding: utf-8 -*-
"""中医药智能问答引擎 — 意图识别、实体提取与答案组装"""

import re
from typing import Optional, List, Tuple

from .models import Herb, Formula, Syndrome, Concept, Answer
from .knowledge_base import KnowledgeBase
from .utils import extract_chinese_keywords, fuzzy_match


class QAEngine:
    """智能问答引擎。

    流水线：问题 -> 意图识别 -> 实体名称提取 -> 实体查找 -> 答案组装。
    """

    def __init__(self, kb: KnowledgeBase):
        self.kb = kb
        self._build_intent_patterns()

    def _build_intent_patterns(self):
        """构建意图识别正则模式。每个模式对应一种意图类型。

        每个意图有一组关键词模式，用于评分匹配。
        此外还有排他性关键词（exclusive_patterns）——如果匹配到，
        则直接确定意图，跳过评分。
        """
        # 通用模式（用于评分）
        self.intent_patterns = {
            "herb": re.compile(r"(功效|作用|性味|归经|用法|用量|怎么吃"
                               r"|禁忌|不宜|不能|是什么药|能治|可以治"
                               r"|干什么用|有什么用|怎么用|介绍)"),
            "formula": re.compile(r"(组成|成分|有哪些药|配伍|方解|出自|出处|来源"
                                  r"|治什么|治啥|怎么煎|服用|是什么方)"),
            "syndrome": re.compile(r"(辨证|证型|是什么证|舌象|脉象|舌苔"
                                    r"|怎么判断|怎么辨别|表现)"),
            "concept": re.compile(r"(什么是|什么意思|怎么理解|为什么|原理|概念|解释|定义"
                                   r"|指的是|怎么样)"),
            "comparison": re.compile(r"(区别|不同|对比|比较|哪个好|差异|vs|和.*比)"),
            "treatment": re.compile(r"(怎么治|如何治|用什么药|吃什么药|怎么调理|如何调理"
                                     r"|怎么缓解|偏方|秘方)"),
        }

        # 排他性关键词：如果问题中包含这些词，直接确定意图
        self.exclusive_patterns = {
            "formula": re.compile(r"(组成|配伍|方解|怎么煎|出自.*方|什么方|有哪些药|成分)"),
            "syndrome": re.compile(r"(舌象|脉象|舌苔|怎么判断|怎么辨别|是什么证|证型)"),
            "concept": re.compile(r"(什么是|什么意思|怎么理解|原理|指的是|概念)"),
            "comparison": re.compile(r"(区别|不同|对比|比较|vs|差异)"),
            "treatment": re.compile(r"(怎么治|用什么药|怎么调理|偏方|秘方)"),
        }

    # ─── 主接口 ──────────────────────────────────────

    def ask(self, question: str) -> Answer:
        """核心问答接口。

        Args:
            question: 用户输入的自然语言问题

        Returns:
            Answer 对象，包含意图、匹配实体和格式化答案
        """
        question = question.strip()
        if not question:
            return Answer(
                question=question,
                intent="unknown",
                matched_entity=None,
                content="您好！请输入您想了解的中医药问题。\n"
                        "例如：\n"
                        "  · 人参有什么功效？\n"
                        "  · 四君子汤由哪些药组成？\n"
                        "  · 什么是阴虚证？\n"
                        "  · 阴阳是什么意思？",
                confidence=0.0,
            )

        # 步骤1: 意图识别
        intent = self._classify_intent(question)

        # 步骤2: 提取实体名称
        entity_name = self._extract_entity_name(question, intent)

        # 步骤3: 查找实体 (三层回退)
        result = self._lookup_entity(entity_name, intent)

        # 步骤4: 组装答案
        if result is not None:
            entity_type, entity = result
            content = self._build_answer(entity, entity_type, question)
            return Answer(
                question=question,
                intent=intent if intent != "unknown" else entity_type,
                matched_entity=self._entity_name(entity),
                content=content,
                confidence=1.0,
            )

        # 未找到实体 —— 尝试关键词搜索
        return self._fallback_keyword_search(question, entity_name)

    # ─── 意图识别 ─────────────────────────────────────

    def _classify_intent(self, question: str) -> str:
        """根据正则模式识别用户意图。

        策略：
        1. 优先检查排他性关键词（如"组成"确定是formula）
        2. 然后按通用模式评分，取最高分
        3. 得分相同或0分时返回unknown
        """
        # 第一步：排他性关键词（高优先级）
        for intent_name in ["formula", "syndrome", "concept", "comparison", "treatment"]:
            if self.exclusive_patterns.get(intent_name):
                if self.exclusive_patterns[intent_name].search(question):
                    return intent_name

        # 第二步：通用模式评分
        scores = {}
        for intent_name, pattern in self.intent_patterns.items():
            matches = pattern.findall(question)
            # 给"主治"特殊处理——它在herb和formula中都可能出现
            score = len(matches)
            # "主治"更偏向formula
            if intent_name == "formula" and "主治" in question:
                score += 1
            scores[intent_name] = score

        # 取最高分
        if not scores:
            return "unknown"

        best = max(scores, key=scores.get)
        max_score = scores[best]

        if max_score == 0:
            return "unknown"

        # 如果有并列最高分，用优先级：formula > syndrome > herb > concept
        ties = [k for k, v in scores.items() if v == max_score]
        if len(ties) > 1:
            priority = ["formula", "syndrome", "herb", "concept", "comparison", "treatment"]
            for p in priority:
                if p in ties:
                    return p

        return best

    # ─── 实体名称提取 ──────────────────────────────────

    def _extract_entity_name(self, question: str, intent: str) -> Optional[str]:
        """从问题中提取目标实体名称。

        策略：
        1. 从所有已知实体名称中尝试关键词提取
        2. 如果上面没找到，用正则提取引号中的内容或"什么是X"模式
        3. 如果还是没找到，返回空
        """
        # 用贪心最长匹配从问题中提取已知实体名
        all_names = self.kb.get_all_entity_names()
        extracted = extract_chinese_keywords(question, all_names)

        if extracted:
            # 返回最长的匹配（通常更精确）
            return max(extracted, key=len)

        # 回退: "什么是X"、"X是什么"模式
        m = re.search(r"什么是\s*(\S{1,10})\s*[?？]", question)
        if m:
            return m.group(1)
        m = re.search(r"(\S{1,10})\s*是什么", question)
        if m:
            return m.group(1)

        # "X有什么功效"模式
        m = re.search(r"(\S{1,10})\s*(有|的)", question)
        if m:
            return m.group(1)

        return None

    # ─── 实体查找 (三层回退) ────────────────────────────

    def _lookup_entity(self, name: Optional[str], intent: str) -> Optional[Tuple[str, object]]:
        """三层回退查找实体。

        1. 精确匹配
        2. 模糊匹配 (threshold=0.6)
        3. 返回 None，由调用方处理
        """
        if not name:
            return None

        # 第1层：精确匹配（按意图优先搜索对应类型）
        if intent == "herb" or intent == "unknown":
            h = self.kb.get_herb(name)
            if h:
                return ("herb", h)
        if intent == "formula" or intent == "unknown":
            f = self.kb.get_formula(name)
            if f:
                return ("formula", f)
        if intent == "syndrome" or intent == "unknown":
            s = self.kb.get_syndrome(name)
            if s:
                return ("syndrome", s)
        if intent == "concept" or intent == "unknown":
            c = self.kb.get_concept(name)
            if c:
                return ("concept", c)

        # 第2层：模糊匹配
        result = self.kb.fuzzy_find_entity(name, threshold=0.55)
        if result:
            matched_name, score = result
            # 确定实体类型
            for entity_type, index in [
                ("herb", self.kb._herb_index),
                ("formula", self.kb._formula_index),
                ("syndrome", self.kb._syndrome_index),
                ("concept", self.kb._concept_index),
            ]:
                if matched_name in index:
                    return (entity_type, index[matched_name])

        return None

    # ─── 答案组装 ──────────────────────────────────────

    def _build_answer(self, entity, entity_type: str, question: str) -> str:
        """根据实体类型生成格式化的中文答案。"""
        if entity_type == "herb":
            return self._format_herb_answer(entity)
        elif entity_type == "formula":
            return self._format_formula_answer(entity)
        elif entity_type == "syndrome":
            return self._format_syndrome_answer(entity)
        elif entity_type == "concept":
            return self._format_concept_answer(entity)
        else:
            return f"关于「{question}」：\n暂未找到相关信息，请尝试使用更具体的名称提问。"

    def _format_herb_answer(self, h: Herb) -> str:
        lines = [
            f"【{h.name}】（{h.pinyin}）",
            f"",
            f"[分类] {h.category}",
            f"[药性] {h.nature}",
            f"[药味] {'、'.join(h.taste)}",
            f"[归经] {'、'.join(h.meridians)}",
            f"[功效] {'；'.join(h.functions)}",
            f"[用量] {h.dosage}",
            f"[禁忌] {'；'.join(h.contraindications)}",
            f"",
            f"[详细说明]",
            f"{h.description}",
        ]
        return "\n".join(lines)

    def _format_formula_answer(self, f: Formula) -> str:
        lines = [
            f"【{f.name}】（{f.pinyin}）",
            f"",
            f"[分类] {f.category}",
            f"[出处] {f.source}",
            f"[功效] {'；'.join(f.functions)}",
            f"[主治] {'、'.join(f.indications)}",
            f"[适应症状] {'、'.join(f.symptoms)}",
            f"",
            f"[药物组成]",
        ]
        for ing in f.composition:
            lines.append(f"  * {ing.herb_name} {ing.amount}（{ing.role}）")

        lines.extend([
            f"",
            f"[用法] {f.usage}",
            f"",
            f"[方解]",
            f"{f.explanation}",
            f"",
            f"[禁忌] {'；'.join(f.contraindications) if f.contraindications else '无特殊禁忌'}",
        ])
        return "\n".join(lines)

    def _format_syndrome_answer(self, s: Syndrome) -> str:
        lines = [
            f"【{s.name}】",
            f"",
            f"[分类] {s.category}",
            f"[治则] {s.principle}",
            f"",
            f"[主要症状] {'、'.join(s.key_symptoms)}",
            f"[次要症状] {'、'.join(s.secondary_symptoms)}",
            f"[舌象] {s.tongue}",
            f"[脉象] {s.pulse}",
            f"",
            f"[相关方剂] {'、'.join(s.related_formulas)}",
            f"",
            f"[说明] {s.description}",
        ]
        return "\n".join(lines)

    def _format_concept_answer(self, c: Concept) -> str:
        lines = [
            f"【{c.name}】",
            f"",
            f"[分类] {c.category}",
            f"",
            f"{c.content}",
        ]
        return "\n".join(lines)

    # ─── 回退搜索 ──────────────────────────────────────

    def _fallback_keyword_search(self, question: str, entity_name: Optional[str]) -> Answer:
        """当精确查找和模糊查找均失败时，使用关键词全文搜索。"""
        # 提取问题中的关键词
        all_keywords = self.kb.get_all_keywords()
        found_kw = extract_chinese_keywords(question, all_keywords)

        if not found_kw:
            # 如果连关键词都提取不到，尝试用 entity_name 搜索
            if entity_name:
                found_kw = [entity_name]

        if found_kw:
            results = self.kb.search_any_keyword(found_kw[:5])  # 限制关键词数量
            if results:
                # 去重并取最佳结果
                seen = set()
                unique_results = []
                for entity_type, entity in results:
                    name = self._entity_name(entity)
                    if name not in seen:
                        seen.add(name)
                        unique_results.append((entity_type, entity))

                if len(unique_results) == 1:
                    et, e = unique_results[0]
                    return Answer(
                        question=question,
                        intent=et,
                        matched_entity=self._entity_name(e),
                        content=self._build_answer(e, et, question),
                        confidence=0.6,
                    )

                # 多个结果：列出候选
                candidates = "\n".join(
                    f"  {i+1}. [{et}] {self._entity_name(e)}"
                    for i, (et, e) in enumerate(unique_results[:5])
                )
                return Answer(
                    question=question,
                    intent="unknown",
                    matched_entity=None,
                    content=f"您的问题可能与以下内容相关：\n{candidates}\n\n请使用具体的名称重新提问。",
                    confidence=0.4,
                )

        if entity_name:
            # 最后的模糊尝试
            fuzzy_result = self.kb.fuzzy_find_entity(entity_name, threshold=0.45)
            if fuzzy_result:
                matched_name, score = fuzzy_result
                for et, idx in [
                    ("herb", self.kb._herb_index),
                    ("formula", self.kb._formula_index),
                    ("syndrome", self.kb._syndrome_index),
                    ("concept", self.kb._concept_index),
                ]:
                    if matched_name in idx:
                        return Answer(
                            question=question,
                            intent=et,
                            matched_entity=matched_name,
                            content=f"您要找的是「{matched_name}」吗？\n\n{self._build_answer(idx[matched_name], et, question)}",
                            confidence=0.35,
                        )

        return Answer(
            question=question,
            intent="unknown",
            matched_entity=None,
            content=f"抱歉，未能在知识库中找到与「{question}」相关的内容。\n\n"
                    f"建议：\n"
                    f"  1. 使用更具体的中医药术语\n"
                    f"  2. 尝试输入草药、方剂或证型的准确名称\n"
                    f"  3. 如果是症状咨询，请使用方剂推荐功能",
            confidence=0.0,
        )

    @staticmethod
    def _entity_name(entity) -> str:
        """安全获取实体名称。"""
        if isinstance(entity, (Herb, Formula, Syndrome, Concept)):
            return entity.name
        return str(entity)
