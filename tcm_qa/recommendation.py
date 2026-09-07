# -*- coding: utf-8 -*-
"""方剂推荐引擎 — 症状输入 -> 辨证 -> 方剂匹配 -> 排序 -> 解释"""

from typing import List, Optional, Tuple
from difflib import SequenceMatcher

from .models import Syndrome, Formula, Recommendation
from .knowledge_base import KnowledgeBase
from .utils import parse_symptom_input, fuzzy_match, compute_symptom_coverage


class RecommendationEngine:
    """方剂推荐引擎。

    流水线：症状输入 -> 解析标准化 -> 证型评分 -> 选择最佳证型 -> 方剂匹配 -> 排序 -> 生成解释
    """

    # 证型评分阈值
    SYMPTOM_MATCH_THRESHOLD = 0.5      # 症状匹配阈值（较宽松，用户用口语化表述）
    KEY_SYMPTOM_WEIGHT = 3             # 主症权重
    SECONDARY_SYMPTOM_WEIGHT = 1       # 次症权重
    MIN_SYNDROME_SCORE = 0.15          # 最低证型得分（低于此值认为不相关）
    MIN_SYMPTOM_COUNT = 2              # 建议最少症状数

    def __init__(self, kb: KnowledgeBase):
        self.kb = kb

    # ─── 主接口 ──────────────────────────────────────

    def recommend(self, user_input: str) -> Recommendation:
        """核心推荐接口。

        Args:
            user_input: 用户描述的症状，用逗号/顿号/分号分隔

        Returns:
            Recommendation 对象，包含辨证结果和推荐方剂
        """
        user_input = user_input.strip()

        if not user_input:
            return Recommendation(
                symptoms_input=[],
                top_syndrome=None,
                syndrome_score=0.0,
                alternative_syndromes=[],
                recommended_formulas=[],
                explanation="请输入您的症状，多个症状之间用逗号或顿号分隔。\n"
                            "示例：食欲不振，倦怠乏力，大便稀溏，面色萎黄",
            )

        # 步骤1: 解析症状
        raw_symptoms = parse_symptom_input(user_input)
        if len(raw_symptoms) < self.MIN_SYMPTOM_COUNT:
            return Recommendation(
                symptoms_input=raw_symptoms,
                top_syndrome=None,
                syndrome_score=0.0,
                alternative_syndromes=[],
                recommended_formulas=[],
                explanation=f"您只输入了 {len(raw_symptoms)} 个症状。为了更好地辨证，建议至少提供 "
                            f"{self.MIN_SYMPTOM_COUNT} 个症状。\n"
                            f"可以试试描述得更详细一些，例如：\n"
                            f"  · 食欲不振，倦怠乏力，大便稀溏\n"
                            f"  · 头晕眼花，心悸失眠，面色苍白\n"
                            f"  · 胸胁胀痛，情绪抑郁，烦躁易怒",
            )

        # 步骤2: 症状标准化（模糊匹配到已知症状词汇）
        normalized = self._normalize_symptoms(raw_symptoms)

        # 步骤3: 证型评分
        scored_syndromes = self._score_all_syndromes(normalized)
        if not scored_syndromes:
            return Recommendation(
                symptoms_input=normalized,
                top_syndrome=None,
                syndrome_score=0.0,
                alternative_syndromes=[],
                recommended_formulas=[],
                explanation="根据您提供的症状，在知识库中未能找到匹配的证型。\n"
                            "建议：\n"
                            "  1. 尝试使用更标准的中医症状描述\n"
                            "  2. 增加更多症状细节\n"
                            "  3. 如有舌象和脉象信息，可一并提供\n"
                            "  4. 以上推荐仅供参考，具体用药请咨询专业中医师",
            )

        # 步骤4: 选择最佳证型
        top = scored_syndromes[0]
        top_syndrome, top_score = top
        alternatives = scored_syndromes[1:4]  # 保留前几个备选

        # 步骤5: 方剂匹配和排序
        formulas = self._select_and_rank_formulas(top_syndrome, normalized)

        # 步骤6: 生成解释
        explanation = self._generate_explanation(
            raw_symptoms, normalized, top_syndrome, top_score,
            alternatives, formulas, scored_syndromes
        )

        return Recommendation(
            symptoms_input=normalized,
            top_syndrome=top_syndrome,
            syndrome_score=top_score,
            alternative_syndromes=alternatives,
            recommended_formulas=formulas[:3],  # 最多推荐3个
            explanation=explanation,
        )

    # ─── 症状标准化 ──────────────────────────────────

    def _normalize_symptoms(self, raw_symptoms: List[str]) -> List[str]:
        """将用户输入的症状模糊匹配到知识库中的标准症状词汇。"""
        known_symptoms = self.kb.get_all_symptom_names()
        normalized = []
        for sym in raw_symptoms:
            # 先精确匹配
            if sym in known_symptoms:
                normalized.append(sym)
                continue
            # 模糊匹配
            matches = fuzzy_match(sym, known_symptoms, threshold=self.SYMPTOM_MATCH_THRESHOLD)
            if matches:
                normalized.append(matches[0][0])  # 取最佳匹配
            else:
                normalized.append(sym)  # 保留原词，后续尝试直接匹配证型症状
        return normalized

    # ─── 证型评分 ──────────────────────────────────────

    def _score_all_syndromes(self, symptoms: List[str]) -> List[Tuple[Syndrome, float]]:
        """对所有证型进行评分，返回按得分降序排列的 (证型, 得分) 列表。"""
        scores = []
        for syndrome in self.kb.syndromes:
            score = self._score_one_syndrome(syndrome, symptoms)
            if score >= self.MIN_SYNDROME_SCORE:
                scores.append((syndrome, score))
        return sorted(scores, key=lambda x: x[1], reverse=True)

    def _score_one_syndrome(self, syndrome: Syndrome, symptoms: List[str]) -> float:
        """计算单个证型与用户症状的匹配得分。

        主症匹配：权重 3
        次症匹配：权重 1
        最终得分 = (matched_key*3 + matched_secondary*1) / (total_key*3 + total_secondary*1)
        """
        key_score = 0
        secondary_score = 0

        # 合并主症和次症
        all_key = list(syndrome.key_symptoms)
        all_secondary = list(syndrome.secondary_symptoms)

        for sym in symptoms:
            # 尝试精确匹配主症
            matched = False
            for ks in all_key:
                if sym == ks or self._fuzzy_match_symptom(sym, ks):
                    key_score += self.KEY_SYMPTOM_WEIGHT
                    matched = True
                    break

            if matched:
                continue

            # 尝试精确匹配次症
            for ss in all_secondary:
                if sym == ss or self._fuzzy_match_symptom(sym, ss):
                    secondary_score += self.SECONDARY_SYMPTOM_WEIGHT
                    break

        max_possible = (len(all_key) * self.KEY_SYMPTOM_WEIGHT +
                        len(all_secondary) * self.SECONDARY_SYMPTOM_WEIGHT)

        if max_possible == 0:
            return 0.0

        return (key_score + secondary_score) / max_possible

    @staticmethod
    def _fuzzy_match_symptom(user_sym: str, known_sym: str) -> bool:
        """判断用户症状与已知症状是否模糊匹配。"""
        if user_sym == known_sym:
            return True
        # 子串包含
        if user_sym in known_sym or known_sym in user_sym:
            return True
        # difflib
        return SequenceMatcher(None, user_sym, known_sym).ratio() >= 0.55

    # ─── 方剂选择与排序 ────────────────────────────────

    def _select_and_rank_formulas(self, syndrome: Syndrome,
                                   symptoms: List[str]) -> List[Formula]:
        """为给定证型选择并排序推荐方剂。"""
        formulas = self.kb.get_formulas_by_syndrome(syndrome.name)

        # 如果证型关联的方剂为0，用证型名模糊匹配
        if not formulas:
            formulas = [
                f for f in self.kb.formulas
                if any(self._fuzzy_match_symptom(syndrome.name, ind) for ind in f.indications)
            ]

        if not formulas:
            return []

        # 按症状覆盖率排序
        scored = []
        for f in formulas:
            coverage = compute_symptom_coverage(symptoms, f.symptoms,
                                                threshold=self.SYMPTOM_MATCH_THRESHOLD)
            scored.append((f, coverage))

        scored.sort(key=lambda x: x[1], reverse=True)
        return [f for f, _ in scored]

    # ─── 解释生成 ─────────────────────────────────────

    def _generate_explanation(self, raw_symptoms: List[str],
                               normalized: List[str],
                               top_syndrome: Syndrome,
                               top_score: float,
                               alternatives: List[Tuple[Syndrome, float]],
                               formulas: List[Formula],
                               all_scored: List[Tuple[Syndrome, float]]) -> str:
        """生成完整的中文辨证解释。"""
        lines = []
        score_pct = int(top_score * 100)

        lines.append("=" * 50)
        lines.append("            辨证分析结果")
        lines.append("=" * 50)
        lines.append("")

        # 用户症状
        lines.append(f"[您输入的症状]")
        lines.append(f"  原文：{'、'.join(raw_symptoms)}")
        if normalized != raw_symptoms:
            lines.append(f"  标准化：{'、'.join(normalized)}")
        lines.append("")

        # 辨证结果
        lines.append(f"[辨证结果] {top_syndrome.name}（置信度：{score_pct}%）")
        lines.append(f"  证型分类：{top_syndrome.category}")
        lines.append(f"  治则：{top_syndrome.principle}")
        lines.append(f"  舌象：{top_syndrome.tongue}")
        lines.append(f"  脉象：{top_syndrome.pulse}")
        lines.append("")

        # 匹配详情
        matched_key, matched_sec = self._get_matched_symptoms(top_syndrome, normalized)
        lines.append(f"[症状匹配详情]")
        if matched_key:
            lines.append(f"  主症匹配（权重x3）：{'、'.join(matched_key)}")
        if matched_sec:
            lines.append(f"  次症匹配（权重x1）：{'、'.join(matched_sec)}")
        unmatched = [s for s in normalized if s not in matched_key and s not in matched_sec]
        if unmatched:
            lines.append(f"  未匹配症状：{'、'.join(unmatched)}")
        lines.append("")

        # 证型描述
        lines.append(f"[证型说明] {top_syndrome.description}")
        lines.append("")

        # 推荐方剂
        if formulas:
            lines.append(f"[推荐方剂]")
            for i, f in enumerate(formulas):
                star = "首选" if i == 0 else "备选"
                lines.append(f"  {'★' if i == 0 else '☆'} {f.name}（{star}）")
                lines.append(f"    出处：{f.source}")
                lines.append(f"    功效：{'；'.join(f.functions)}")
                lines.append(f"    组成：")
                for ing in f.composition:
                    lines.append(f"      {ing.herb_name} {ing.amount}（{ing.role}）")
                lines.append(f"    用法：{f.usage}")
                if f.explanation:
                    # 只取方解第一句作为简要说明
                    first_sentence = f.explanation.split("。")[0] + "。"
                    lines.append(f"    方解：{first_sentence}")
                lines.append("")
        else:
            lines.append(f"[推荐方剂] 知识库中暂未收录针对此证型的方剂。")
            lines.append("")

        # 备选证型
        if alternatives:
            lines.append(f"[备选证型] 以下证型也与您的症状部分相关，供鉴别参考：")
            for alt_s, alt_score in alternatives:
                alt_pct = int(alt_score * 100)
                lines.append(f"  * {alt_s.name}（置信度：{alt_pct}%）— 治则：{alt_s.principle}")
            lines.append("")

        # 免责声明
        lines.append("-" * 50)
        lines.append("[重要提示]")
        lines.append("以上推荐仅供参考和学习使用，不构成医疗建议。")
        lines.append("具体用药请务必咨询执业中医师，切勿自行服药。")
        lines.append("-" * 50)

        return "\n".join(lines)

    def _get_matched_symptoms(self, syndrome: Syndrome,
                               symptoms: List[str]) -> Tuple[List[str], List[str]]:
        """返回用户症状中哪些匹配了主症、哪些匹配了次症。"""
        matched_key = []
        matched_sec = []
        for sym in symptoms:
            key_found = False
            for ks in syndrome.key_symptoms:
                if sym == ks or self._fuzzy_match_symptom(sym, ks):
                    matched_key.append(ks)
                    key_found = True
                    break
            if not key_found:
                for ss in syndrome.secondary_symptoms:
                    if sym == ss or self._fuzzy_match_symptom(sym, ss):
                        matched_sec.append(ss)
                        break
        return matched_key, matched_sec
