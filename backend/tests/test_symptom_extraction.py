# -*- coding: utf-8 -*-
"""症状抽取测试 — 打桩大模型调用，不触发真实网络请求"""

import asyncio
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import utils.deepseek as deepseek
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


# ── 三态契约：失败(None)、成功但无症状([])、命中(非空) 必须可区分 ──────
# 以下用例覆盖 extract_symptoms 自身的异常兜底、超时兜底、解析出口，
# 以及抽取输入的范围（只取患者发言）。
# 注意：本仓库无 pytest-asyncio，故用 asyncio.run 驱动协程。
def test_returns_none_when_llm_call_raises(monkeypatch):
    """抽取调用抛异常 → 返回 None（"失败"态），而非 []。

    若此处返回 []，路由会把它当作"抽取成功但无症状"推送空 syndrome 事件，
    前端侧栏将被清空，违反规格 §6「抽取失败时侧栏保留上次结果」。
    """
    async def _boom(messages):
        raise RuntimeError("抽取服务不可用")

    monkeypatch.setattr(deepseek, "chat_complete", _boom)
    result = asyncio.run(
        deepseek.extract_symptoms([{"role": "user", "content": "我怕冷"}], sorted(VOCAB))
    )
    assert result is None


def test_returns_empty_list_when_llm_reports_no_symptoms(monkeypatch):
    """抽取调用成功且模型返回 [] → 返回 []（"成功但无症状"态），而非 None。"""
    async def _no_symptoms(messages):
        return {"content": "[]", "reasoning_content": None}

    monkeypatch.setattr(deepseek, "chat_complete", _no_symptoms)
    result = asyncio.run(
        deepseek.extract_symptoms([{"role": "user", "content": "今天天气不错"}], sorted(VOCAB))
    )
    assert result is not None
    assert result == []


def test_returns_none_when_llm_call_exceeds_timeout(monkeypatch):
    """抽取调用超过 EXTRACT_TIMEOUT_SECONDS → 返回 None（"失败"态）。

    抽取在首个 SSE 字节之前串行等待，若无上限，一次挂起的调用会把整轮问诊
    拖住（重试还会放大）。超时与"调用失败"在契约上同属"失败"态。
    """
    async def _slow(messages):
        await asyncio.sleep(0.3)
        return {"content": '["恶寒重"]', "reasoning_content": None}

    monkeypatch.setattr(deepseek, "chat_complete", _slow)
    # 缩短上限以在毫秒级验证，不实际等待 15 秒
    monkeypatch.setattr(deepseek, "EXTRACT_TIMEOUT_SECONDS", 0.05)
    result = asyncio.run(
        deepseek.extract_symptoms([{"role": "user", "content": "我怕冷"}], sorted(VOCAB))
    )
    assert result is None


def test_extraction_input_excludes_assistant_turns(monkeypatch):
    """抽取输入只含患者本人的发言。

    每轮都对全对话重新抽取，若把模型此前的输出（含对本地结论的复述、
    报告里的【经典推荐方剂】）一并回灌，模型自己的话会被当作患者陈述
    再次抽取，污染本模块要建立的"推理在本地"因果链。
    """
    captured: dict = {}

    async def _capture(messages):
        captured["messages"] = messages
        return {"content": "[]", "reasoning_content": None}

    monkeypatch.setattr(deepseek, "chat_complete", _capture)
    convo = [
        {"role": "user", "content": "我怕冷，一点汗都不出"},
        {"role": "assistant", "content": "【经典推荐方剂】麻黄汤（麻黄、桂枝、杏仁、炙甘草）"},
        {"role": "user", "content": "还有点鼻塞"},
    ]
    asyncio.run(deepseek.extract_symptoms(convo, sorted(VOCAB)))

    payload = captured["messages"][0]["content"]
    assert "我怕冷，一点汗都不出" in payload
    assert "还有点鼻塞" in payload
    assert "麻黄汤" not in payload
