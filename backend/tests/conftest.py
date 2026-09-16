# -*- coding: utf-8 -*-
"""pytest 全局配置 — 生产库写入防护

问诊 SSE 的流式落库走 `routers.chat` 的**模块级 `SessionLocal`**，绕过 FastAPI
的依赖注入，因此覆写 `get_db` 挡不住它：任何一条驱动 `/api/chat/message` 的
测试，若只覆写依赖而未同时替换该会话工厂，助手回复就会被写进真实 MySQL
（本项目已实际发生过一次）。

本文件提供一个**全局 autouse 兜底**：把路由模块的会话工厂换成「毒化替身」——
被调用即抛出明确错误。这样忘记替换的测试会**立刻大声失败**，而不是静默写库。
需要真实（测试）会话的测试可自行覆写：文件级 fixture 在同一 monkeypatch 上
后写，会覆盖本守卫，测试结束后再由 monkeypatch 逐层还原。
"""

import sys
from pathlib import Path

# conftest 早于测试模块导入，需先把 backend/ 加入 sys.path 才能导入 routers
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest

import routers.chat as chat_router


class _PoisonedSessionFactory:
    """毒化替身：一旦被真正使用即报错，杜绝测试静默写入生产库。"""

    def __call__(self, *args, **kwargs):
        raise RuntimeError(
            "测试使用了 routers.chat 的模块级 SessionLocal，这会写入真实数据库。"
            '请在本测试中替换为测试库会话工厂，例如：'
            'monkeypatch.setattr(chat_router, "SessionLocal", TestSessionLocal)'
        )


@pytest.fixture(autouse=True)
def _guard_against_production_db(monkeypatch):
    """全局兜底：除非测试显式替换，否则路由的会话工厂一律不可用。

    仅替换引用；真正使用时才抛错，故对不碰问诊落库的测试无任何影响。
    """
    monkeypatch.setattr(chat_router, "SessionLocal", _PoisonedSessionFactory())
