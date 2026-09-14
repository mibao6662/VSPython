# -*- coding: utf-8 -*-
"""症状抽取解析测试 — 只测纯函数，不调真实大模型"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.deepseek import _parse_symptom_list

VOCAB = {"恶寒重", "发热轻", "无汗", "头身疼痛", "脉浮紧", "口干"}


def test_parses_plain_json_array():
    assert _parse_symptom_list('["恶寒重", "无汗"]', VOCAB) == ["恶寒重", "无汗"]


def test_parses_json_wrapped_in_prose():
    """模型常在 JSON 外带解释文字，应能截取"""
    text = '好的，提取结果如下：\n["恶寒重", "脉浮紧"]\n以上。'
    assert _parse_symptom_list(text, VOCAB) == ["恶寒重", "脉浮紧"]


def test_filters_out_of_vocabulary_items():
    """词表外的标签必须丢弃"""
    text = '["恶寒重", "怕冷", "无汗", "打喷嚏"]'
    assert _parse_symptom_list(text, VOCAB) == ["恶寒重", "无汗"]


def test_deduplicates():
    assert _parse_symptom_list('["无汗", "无汗", "恶寒重"]', VOCAB) == ["无汗", "恶寒重"]


def test_returns_empty_on_malformed_json():
    assert _parse_symptom_list("模型抽风了没有 JSON", VOCAB) == []
    assert _parse_symptom_list('["恶寒重",', VOCAB) == []


def test_returns_empty_when_no_json_array():
    """文本中根本没有 JSON 数组时返回空列表"""
    assert _parse_symptom_list('{"a": 1}', VOCAB) == []
    assert _parse_symptom_list("好的，没有症状。", VOCAB) == []


def test_ignores_non_string_items():
    assert _parse_symptom_list('["无汗", 123, null]', VOCAB) == ["无汗"]


def test_empty_array_returns_empty():
    assert _parse_symptom_list("[]", VOCAB) == []
