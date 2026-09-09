# -*- coding: utf-8 -*-
"""本地草药分类器单元测试 — 置信度门控逻辑（不触发真实推理/网络）"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import routers.herb as herb


def test_accept_threshold_high():
    assert herb._accept_local_prediction(0.9, "甘草") == "甘草"


def test_accept_threshold_low_returns_none():
    assert herb._accept_local_prediction(0.5, "甘草") is None


def test_accept_threshold_boundary():
    # 恰好等于阈值应被采纳
    assert herb._accept_local_prediction(herb.HERB_LOCAL_CONF_THRESHOLD, "当归") == "当归"


def test_classify_returns_none_without_model():
    old_model = herb._model
    herb._model = None
    try:
        assert herb.classify_herb_image("不存在的路径.jpg") is None
    finally:
        herb._model = old_model
