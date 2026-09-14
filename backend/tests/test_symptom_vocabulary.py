# -*- coding: utf-8 -*-
"""症状词表导出测试 — 纯本地，不依赖网络"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from algorithms.syndrome import load_rules, symptom_vocabulary


def test_vocabulary_size_and_uniqueness():
    vocab = symptom_vocabulary()
    assert len(vocab) == 60, f"词表应为 60 项，实际 {len(vocab)}"
    assert len(vocab) == len(set(vocab)), "词表不得有重复项"


def test_vocabulary_equals_rules_union():
    """词表必须恰好等于全部规则特征的并集（不多不少）"""
    expected = {f for rule in load_rules() for f in rule["features"]}
    assert set(symptom_vocabulary()) == expected


def test_vocabulary_is_sorted():
    vocab = symptom_vocabulary()
    assert vocab == sorted(vocab), "词表应升序排列，保证提示词稳定"


def test_vocabulary_contains_known_symptoms():
    vocab = set(symptom_vocabulary())
    for s in ("恶寒重", "无汗", "脉浮紧", "舌苔薄白"):
        assert s in vocab
