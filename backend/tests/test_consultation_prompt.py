# -*- coding: utf-8 -*-
"""动态系统提示词构造测试 — 纯函数，不调用大模型"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.deepseek import TCM_CONSULTATION_PROMPT, build_consultation_prompt

DX = {
    "syndrome": "风寒表实证",
    "confidence": 0.71,
    "matched": ["恶寒重", "无汗"],
    "formulas": ["麻黄汤"],
    "herbs": ["麻黄", "桂枝"],
}


def test_no_diagnosis_prompts_further_inquiry():
    p = build_consultation_prompt(None)
    assert "尚未得出明确结论" in p
    assert "继续" in p


def test_with_diagnosis_injects_conclusion():
    p = build_consultation_prompt(DX)
    assert "风寒表实证" in p
    assert "71%" in p
    assert "麻黄汤" in p
    assert "麻黄" in p
    assert "恶寒重" in p


def test_with_diagnosis_forbids_self_diagnosis():
    p = build_consultation_prompt(DX)
    assert "不得自行诊断" in p


def test_with_diagnosis_does_not_say_undetermined():
    p = build_consultation_prompt(DX)
    assert "尚未得出明确结论" not in p


def test_base_prompt_preserved_in_both_branches():
    """两个分支都必须保留基础人格与交互规范"""
    for arg in (None, DX):
        p = build_consultation_prompt(arg)
        assert TCM_CONSULTATION_PROMPT in p
