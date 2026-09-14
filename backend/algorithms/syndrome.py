# -*- coding: utf-8 -*-
"""本地规则表辨证引擎 — 输入症状集，输出证型/方剂/中药及置信度。

纯本地、可解释，不依赖外部 API。
"""

import json
from pathlib import Path

_RULES_PATH = Path(__file__).parent.parent / "data" / "rules" / "syndrome_rules.json"
_cache: list[dict] | None = None


def load_rules() -> list[dict]:
    """加载规则库（带模块级缓存）"""
    global _cache
    if _cache is not None:
        return _cache
    with open(_RULES_PATH, "r", encoding="utf-8") as f:
        _cache = json.load(f)
    return _cache


def classify_symptoms(symptoms: list[str]) -> list[dict]:
    """输入症状列表，返回按置信度降序的证型结果。

    Args:
        symptoms: 用户症状标签列表，如 ["畏寒", "手脚冰凉"]

    Returns:
        list[dict]，每项:
            syndrome: 证型名
            confidence: 0~1 置信度（命中数/规则特征总数）
            matched: 命中的特征列表
            formulas: 推荐方剂
            herbs: 推荐中药
        若无任何匹配返回 []。
    """
    if not symptoms:
        return []

    input_features = set(symptoms)
    results = []

    for rule in load_rules():
        rule_features = rule["features"]
        matched = [f for f in rule_features if f in input_features]
        if not matched:
            continue
        confidence = len(matched) / len(rule_features)
        results.append({
            "syndrome": rule["syndrome"],
            "confidence": round(confidence, 2),
            "matched": matched,
            "formulas": rule["formulas"],
            "herbs": rule["herbs"],
        })

    # 按置信度降序，同分稳定
    results.sort(key=lambda x: x["confidence"], reverse=True)
    return results


def symptom_vocabulary() -> list[str]:
    """从规则表特征并集导出标准症状词表（去重、升序）。

    供症状抽取提示词作为约束词表使用。纯本地，不依赖网络。
    底层 load_rules() 已带模块级缓存，此处仅做 60 项集合运算，无需再缓存。
    """
    vocab: set[str] = set()
    for rule in load_rules():
        vocab.update(rule["features"])
    return sorted(vocab)
