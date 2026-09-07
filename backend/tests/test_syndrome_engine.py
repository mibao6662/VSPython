# backend/tests/test_syndrome_engine.py
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from algorithms.syndrome import classify_symptoms

def test_match_exact_features():
    # 匹配 5 个特征 → 风寒表实证
    result = classify_symptoms(["恶寒重", "发热轻", "无汗", "头身疼痛", "鼻塞流涕"])
    assert result, "应匹配到证型"
    assert result[0]["syndrome"] == "风寒表实证"
    assert result[0]["confidence"] > 0
    assert "麻黄汤" in result[0]["formulas"]

def test_no_match_returns_empty():
    assert classify_symptoms(["与中医无关的症状a"]) == []

def test_confidence_sorted_desc():
    r = classify_symptoms(["畏寒肢冷", "夜尿频多", "腰膝酸软", "腹胀纳少", "神疲乏力"])
    news = [x["syndrome"] for x in r]
    confs = [x["confidence"] for x in r]
    assert len(confs) == len(set(news))  # 无重复证型
    assert confs == sorted(confs, reverse=True)  # 按置信度降序
