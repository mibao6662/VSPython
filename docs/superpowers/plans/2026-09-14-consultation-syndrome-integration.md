# AI 问诊 × 本地辨证引擎 集成 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 打通「AI 问诊」与「本地辨证引擎」，使证型判定由本地规则引擎产出、大模型仅负责抽取症状与组织语言，并在问诊过程中通过 SSE 实时推送辨证候选到前端侧栏。

**Architecture:** 在每轮用户消息后，先用大模型把对话内容抽取为 60 词标准症状表（LLM 只做抽取），再交给纯本地的规则引擎做辨证（推理），然后把结论注入动态构造的系统提示词，最后流式生成回答。SSE 事件顺序为 `syndrome` → `content` → `done`。

**Tech Stack:** Python 3.13 / FastAPI / SQLAlchemy / pytest；React 19 / TypeScript / Vite。

**Spec:** `docs/superpowers/specs/2026-09-14-consultation-syndrome-integration-design.md`

## Global Constraints

- 大模型调用一律放在 `backend/utils/deepseek.py`（LLM 层）；`backend/algorithms/` 保持纯本地、不得引入网络依赖。
- 症状抽取必须约束到规则表导出的 60 词标准词表，词表外标签一律丢弃。
- 新增环节（抽取）失败时**不得影响对话主流程**——失败即跳过 `syndrome` 事件，`content` 与 `done` 照常。
- 每轮对**全对话**重新抽取（幂等），不做增量累加。
- 现有 32 项后端测试须保持全绿；前端 `npx tsc --noEmit` 须 0 错误。
- 前端无测试框架，前端任务的验证方式为 `npx tsc --noEmit`（在 `frontend/` 下执行）。
- 后端测试命令统一为 `cd backend && python -m pytest ...`。

---

### Task 1: 导出标准症状词表

**Files:**
- Modify: `backend/algorithms/syndrome.py`
- Test: `backend/tests/test_symptom_vocabulary.py`（新建）

**Interfaces:**
- Consumes: `algorithms.syndrome.load_rules() -> list[dict]`（已存在，规则每项含 `features: list[str]`）
- Produces: `algorithms.syndrome.symptom_vocabulary() -> list[str]` — 去重、升序的标准症状词表（60 项）

- [ ] **Step 1: 写失败测试**

新建 `backend/tests/test_symptom_vocabulary.py`：

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && python -m pytest tests/test_symptom_vocabulary.py -v`
Expected: FAIL — `ImportError: cannot import name 'symptom_vocabulary'`

- [ ] **Step 3: 最小实现**

在 `backend/algorithms/syndrome.py` 末尾追加：

```python
def symptom_vocabulary() -> list[str]:
    """从规则表特征并集导出标准症状词表（去重、升序）。

    供症状抽取提示词作为约束词表使用。纯本地，不依赖网络。
    底层 load_rules() 已带模块级缓存，此处仅做 60 项集合运算，无需再缓存。
    """
    vocab: set[str] = set()
    for rule in load_rules():
        vocab.update(rule["features"])
    return sorted(vocab)
```

- [ ] **Step 4: 运行测试确认通过**

Run: `cd backend && python -m pytest tests/test_symptom_vocabulary.py -v`
Expected: 4 passed

- [ ] **Step 5: 提交**

```bash
git add backend/algorithms/syndrome.py backend/tests/test_symptom_vocabulary.py
git commit -m "feat(syndrome): export standard symptom vocabulary from rules"
```

---

### Task 2: 症状抽取与解析（LLM 层）

**Files:**
- Modify: `backend/utils/deepseek.py`
- Test: `backend/tests/test_symptom_extraction.py`（新建）

**Interfaces:**
- Consumes: `utils.deepseek.chat_complete(messages, model=None) -> dict`（已存在，返回 `{"content": str, "reasoning_content": str|None}`）
- Produces:
  - `utils.deepseek.extract_symptoms(messages: list[dict], vocab: list[str]) -> list[str] | None`（async；**三态**：`None`=抽取失败、`[]`=成功但无症状、非空=命中标签）
  - `utils.deepseek._parse_symptom_list(text: str, vocab_set: set[str]) -> list[str]`（纯函数，供测试）

- [ ] **Step 1: 写失败测试**

新建 `backend/tests/test_symptom_extraction.py`。**注意：只测纯函数 `_parse_symptom_list`，不触发真实 LLM 调用。**

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && python -m pytest tests/test_symptom_extraction.py -v`
Expected: FAIL — `ImportError: cannot import name '_parse_symptom_list'`

- [ ] **Step 3: 最小实现**

在 `backend/utils/deepseek.py` 中，先确认文件顶部已 `import json`；若无则在 `import logging` 附近补上 `import json`。

在 `TCM_CONSULTATION_PROMPT` 定义之后追加常量：

```python
SYMPTOM_EXTRACTION_PROMPT = """
你是一个症状标准化模块。请从医患对话中提取患者陈述的全部症状，
并映射到给定的标准症状词表。

【标准症状词表】（只能从中选择，不得自创、不得输出词表外的词）
{vocab}

要求：
1. 只输出词表中存在的症状；
2. 若患者用口语表达（如"怕冷"），选择语义最接近的标准症状（如"恶寒重"）；
3. 严格输出 JSON 数组，不要任何解释，例如：["恶寒重", "无汗"]
4. 对话中若没有症状信息，输出 []
"""
```

在 `chat_complete` 函数之后追加：

```python
def _parse_symptom_list(text: str, vocab_set: set[str]) -> list[str]:
    """从模型输出中解析症状数组：截取 JSON、过滤词表外项、去重。

    纯函数，便于单测。任何解析失败均返回空列表（调用方据此降级）。
    """
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end == -1 or end < start:
        return []
    try:
        raw = json.loads(text[start:end + 1])
    except (ValueError, TypeError):
        return []
    # 注：截取范围必以 [ 开头、] 结尾，解析成功即为 list，无需再判类型

    seen: set[str] = set()
    out: list[str] = []
    for item in raw:
        if isinstance(item, str) and item in vocab_set and item not in seen:
            seen.add(item)
            out.append(item)
    return out


async def extract_symptoms(
    messages: list[dict], vocab: list[str]
) -> list[str] | None:
    """从对话中抽取标准症状标签（LLM 抽取，约束到给定词表）。

    注意：此处的大模型只做"抽取/翻译"，不做辨证推理。

    返回值是三态契约，调用方据此区分「失败」与「成功但无症状」：
      - None  → 抽取失败（调用方应跳过 syndrome 事件，前端保留上次结果）
      - []    → 抽取成功，但对话中确实没有症状信息
      - [...] → 抽取成功，命中词表内的症状标签
    """
    convo = "\n".join(
        f"{m.get('role', 'user')}: {m.get('content', '')}" for m in messages
    )
    prompt = SYMPTOM_EXTRACTION_PROMPT.format(vocab="、".join(vocab))
    try:
        result = await chat_complete(
            [{"role": "user", "content": f"{prompt}\n\n【对话内容】\n{convo}"}]
        )
    except Exception as e:
        logger.warning(f"症状抽取调用失败: {e}")
        return None
    return _parse_symptom_list(result.get("content", ""), set(vocab))
```

- [ ] **Step 4: 运行测试确认通过**

Run: `cd backend && python -m pytest tests/test_symptom_extraction.py -v`
Expected: 8 passed

- [ ] **Step 5: 提交**

```bash
git add backend/utils/deepseek.py backend/tests/test_symptom_extraction.py
git commit -m "feat(deepseek): extract standard symptoms from conversation (LLM as extractor only)"
```

---

### Task 3: 动态系统提示词与 chat_stream 参数化

**Files:**
- Modify: `backend/utils/deepseek.py:87-98`（`chat_stream` 签名与 `full_messages` 构造处）
- Test: `backend/tests/test_consultation_prompt.py`（新建）

**Interfaces:**
- Consumes: `utils.deepseek.TCM_CONSULTATION_PROMPT`（已存在的常量）
- Produces:
  - `utils.deepseek.build_consultation_prompt(local_diagnosis: dict | None) -> str`
  - `utils.deepseek.chat_stream(messages: list[dict], system_prompt: str | None = None) -> AsyncGenerator[dict, None]`（**新增第二个参数**，默认 `None` 时行为与改造前完全一致）

- [ ] **Step 1: 写失败测试**

新建 `backend/tests/test_consultation_prompt.py`：

```python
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
```

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && python -m pytest tests/test_consultation_prompt.py -v`
Expected: FAIL — `ImportError: cannot import name 'build_consultation_prompt'`

- [ ] **Step 3: 最小实现**

在 `backend/utils/deepseek.py` 中，紧跟 `TCM_CONSULTATION_PROMPT` 常量之后追加两个块常量与构造函数：

```python
# ── 本地辨证结论块（注入系统提示词，强制 AI 只做表达）─────────
_LOCAL_DX_BLOCK = """
【本地辨证引擎结论】
当前证型：{syndrome}（置信度 {confidence}）
命中症状：{matched}
推荐方剂：{formulas}
常用中药：{herbs}

【重要约束】
上述结论由本地规则引擎给出。你不得自行诊断或更改证型与方剂，
只能依据该结论组织语言，生成规范的中医辨证论治报告。
"""

_NO_LOCAL_DX_BLOCK = """
【本地辨证引擎结论】
尚未得出明确结论。请继续按"望闻问切"的顺序询问，以收集更多信息。
"""


def build_consultation_prompt(local_diagnosis: dict | None) -> str:
    """构造本轮系统提示词 = 基础人格与交互规范 + 本地辨证结论约束块。

    local_diagnosis 为 None（本地引擎无匹配）时，注入"继续追问"措辞，
    使多轮问诊行为由算法状态自然驱动。
    """
    if local_diagnosis is None:
        block = _NO_LOCAL_DX_BLOCK
    else:
        block = _LOCAL_DX_BLOCK.format(
            syndrome=local_diagnosis["syndrome"],
            confidence=f"{round(local_diagnosis['confidence'] * 100)}%",
            matched="、".join(local_diagnosis.get("matched", [])),
            formulas="、".join(local_diagnosis.get("formulas", [])),
            herbs="、".join(local_diagnosis.get("herbs", [])),
        )
    return TCM_CONSULTATION_PROMPT + block
```

然后把 `chat_stream` 的签名与 `full_messages` 构造改为：

```python
async def chat_stream(
    messages: list[dict], system_prompt: str | None = None
) -> AsyncGenerator[dict, None]:
    """
    流式对话 — 逐 chunk 产出回复文本和思维链推理。
    自动重试 503 过载等可重试错误。

    Args:
        messages: 对话消息列表
        system_prompt: 系统提示词；为 None 时使用基础提示词（保持旧行为）

    Yields:
        {"type": "content", "text": str}  或  {"type": "reasoning", "text": str}
    """
    client = get_deepseek_client()

    full_messages = [
        {"role": "system", "content": system_prompt or TCM_CONSULTATION_PROMPT},
        *messages,
    ]
```

（`chat_stream` 函数的其余部分保持不变。）

- [ ] **Step 4: 运行测试确认通过**

Run: `cd backend && python -m pytest tests/test_consultation_prompt.py -v`
Expected: 5 passed

再跑全量回归：`cd backend && python -m pytest tests -q`
Expected: **49 passed, 0 failed**（原有 32 + Task1 词表 4 + Task2 抽取 8 + 本任务提示词 5）

- [ ] **Step 5: 提交**

```bash
git add backend/utils/deepseek.py backend/tests/test_consultation_prompt.py
git commit -m "feat(deepseek): dynamic consultation prompt injecting local diagnosis"
```

---

### Task 4: 问诊路由集成与 SSE 事件

**Files:**
- Modify: `backend/routers/chat.py:78-155`（`send_message`）
- Test: `backend/tests/test_chat_syndrome_api.py`（新建）

**Interfaces:**
- Consumes: `algorithms.syndrome.symptom_vocabulary()`（Task 1）、`algorithms.syndrome.classify_symptoms(symptoms) -> list[dict]`（已存在）、`utils.deepseek.extract_symptoms(messages, vocab)`（Task 2）、`utils.deepseek.build_consultation_prompt(local_diagnosis)` 与 `chat_stream(messages, system_prompt)`（Task 3）
- Produces: SSE 新增事件 `{"type": "syndrome", "symptoms": list[str], "candidates": list[dict]}`，且该事件在 `content` 之前推送

- [ ] **Step 1: 写失败测试**

新建 `backend/tests/test_chat_syndrome_api.py`。用内存 SQLite 覆写 `get_db`（同 `test_learning_api.py` 的做法），并 monkeypatch 掉 `extract_symptoms` 与 `chat_stream`，**不触发真实大模型**。

```python
# -*- coding: utf-8 -*-
"""问诊 × 本地辨证 集成测试 — mock 掉大模型，验证 SSE 事件序列"""

import pathlib
import sys
import uuid
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
import routers.chat as chat_router

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def _override_get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def _patch_stream_session(monkeypatch):
    """SSE 流式落库走的是 routers.chat 的模块级 SessionLocal，
    必须一并指向测试库，否则测试会写入真实 MySQL。"""
    monkeypatch.setattr(chat_router, "SessionLocal", SessionLocal)


@pytest.fixture()
def token():
    username = f"chat_{uuid.uuid4().hex[:10]}"
    r = client.post(
        "/api/auth/register",
        json={"username": username, "password": "test123456"},
    )
    assert r.status_code == 201, r.text
    return r.json()["access_token"]


def _make_session(token: str) -> int:
    r = client.post(
        "/api/chat/session",
        json={"title": "集成测试"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201, r.text
    return r.json()["id"]


def _fake_stream_factory(captured: dict):
    async def _fake_stream(messages, system_prompt=None):
        captured["system_prompt"] = system_prompt
        yield {"type": "content", "text": "依据本地结论，您属"}
        yield {"type": "content", "text": "风寒表实证。"}
    return _fake_stream


def test_syndrome_event_precedes_content(monkeypatch, token):
    """正常路径：先推 syndrome，再推 content，最后 done；且提示词含本地结论"""
    captured: dict = {}

    async def _fake_extract(messages, vocab):
        return ["恶寒重", "发热轻", "无汗", "头身疼痛", "鼻塞流涕"]

    monkeypatch.setattr(chat_router, "extract_symptoms", _fake_extract)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "我怕冷，不出汗，浑身疼"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    body = r.text

    assert '"type": "syndrome"' in body
    assert '"type": "content"' in body
    assert '"type": "done"' in body
    # syndrome 必须出现在第一个 content 之前
    assert body.index('"type": "syndrome"') < body.index('"type": "content"')
    # 证型由本地引擎产出（风寒表实证），且提示词被注入结论
    assert "风寒表实证" in body
    assert captured["system_prompt"] is not None
    assert "不得自行诊断" in captured["system_prompt"]
    assert "风寒表实证" in captured["system_prompt"]


def test_extraction_failure_does_not_break_chat(monkeypatch, token):
    """降级路径：抽取失败时仍应有 content 与 done，且不含 syndrome"""
    captured: dict = {}

    async def _boom(messages, vocab):
        raise RuntimeError("抽取服务不可用")

    monkeypatch.setattr(chat_router, "extract_symptoms", _boom)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "你好"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    assert '"type": "content"' in r.text
    assert '"type": "done"' in r.text
    # 抽取失败时不得推送 syndrome 事件（前端应保留上次结果）
    assert '"type": "syndrome"' not in r.text
    # 提示词退化为"继续追问"分支
    assert "尚未得出明确结论" in captured["system_prompt"]


def test_extraction_returning_none_suppresses_syndrome_event(monkeypatch, token):
    """真实降级路径：extract_symptoms 内部捕获异常并返回 None（不抛出）"""
    captured: dict = {}

    async def _returns_none(messages, vocab):
        return None

    monkeypatch.setattr(chat_router, "extract_symptoms", _returns_none)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "你好"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    assert '"type": "syndrome"' not in r.text
    assert '"type": "content"' in r.text
    assert '"type": "done"' in r.text


def test_empty_but_successful_extraction_still_emits_event(monkeypatch, token):
    """抽取成功但确实无症状（[]）→ 仍应推送 syndrome 事件（前端显示空态而非保留旧值）"""
    captured: dict = {}

    async def _returns_empty(messages, vocab):
        return []

    monkeypatch.setattr(chat_router, "extract_symptoms", _returns_empty)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "今天天气不错"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    assert '"type": "syndrome"' in r.text
    assert '"symptoms": []' in r.text


def test_no_match_injects_undetermined_prompt(monkeypatch, token):
    """本地引擎无匹配时，提示词应转为继续追问"""
    captured: dict = {}

    async def _fake_extract(messages, vocab):
        return ["与中医无关的症状xyz"]

    monkeypatch.setattr(chat_router, "extract_symptoms", _fake_extract)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "随便说说"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert "尚未得出明确结论" in captured["system_prompt"]
```

> 注：测试中 `extract_symptoms` 抛异常是为了模拟"调用失败"；生产代码里 `extract_symptoms` 内部已 try/except 返回空列表，此测试额外覆盖路由层的兜底（Step 3 中同样加 try/except）。

- [ ] **Step 2: 运行测试确认失败**

Run: `cd backend && python -m pytest tests/test_chat_syndrome_api.py -v`
Expected: FAIL — 断言 `'"type": "syndrome"' in body` 失败（当前实现不推送该事件）

- [ ] **Step 3: 最小实现**

修改 `backend/routers/chat.py`。先把导入改为：

```python
from auth import require_user
from utils.deepseek import chat_stream, extract_symptoms, build_consultation_prompt
from utils.trace import add_trace
from algorithms.syndrome import symptom_vocabulary, classify_symptoms
```

然后在 `send_message` 中，把构造完 `messages` 之后、`async def event_stream` 之前的位置插入本地辨证步骤：

```python
    # ── 本地辨证：抽取症状 → 规则匹配 → 构造带结论的系统提示词 ──
    # 三态契约：None=抽取失败（不推送 syndrome 事件，前端保留上次结果）
    #           []=成功但无症状；[...]=命中标签
    # 抽取失败不影响对话主流程；此处再兜一层，确保路由不会被拖垮
    symptoms: list[str] | None = None
    try:
        vocab = symptom_vocabulary()
        symptoms = await extract_symptoms(messages, vocab)
    except Exception as e:
        logger.warning(f"症状抽取环节异常，跳过本地辨证: {e}")
        symptoms = None
    results = classify_symptoms(symptoms) if symptoms else []
    local_dx = results[0] if results else None
    system_prompt = build_consultation_prompt(local_dx)
```

再把 `event_stream` 改为先推 `syndrome` 事件，并把 `system_prompt` 传给 `chat_stream`：

```python
    async def event_stream() -> AsyncGenerator[str, None]:
        # Bug fix 1: 创建独立 DB 会话，不依赖外层已关闭的 session
        stream_db = SessionLocal()
        try:
            # 仅在抽取成功时推送（symptoms is None 表示抽取失败 → 前端保留上次结果）
            if symptoms is not None:
                yield f"data: {json.dumps({'type': 'syndrome', 'symptoms': symptoms, 'candidates': results}, ensure_ascii=False)}\n\n"

            full_content = ""
            reasoning_parts: list[str] = []

            async for chunk in chat_stream(messages, system_prompt):
```

（`event_stream` 其余部分保持不变。）

在文件顶部导入区补上 `logger`（**已确认 `chat.py` 当前没有 logging，需新增**）：

```python
import logging

logger = logging.getLogger(__name__)
```

- [ ] **Step 4: 运行测试确认通过**

Run: `cd backend && python -m pytest tests/test_chat_syndrome_api.py -v`
Expected: 5 passed

再跑全量回归：`cd backend && python -m pytest tests -q`
Expected: 0 failed

- [ ] **Step 5: 提交**

```bash
git add backend/routers/chat.py backend/tests/test_chat_syndrome_api.py
git commit -m "feat(chat): integrate local syndrome engine into consultation via SSE syndrome event"
```

---

### Task 5: 前端 SSE 类型与回调

**Files:**
- Modify: `frontend/src/api/chat.ts`

**Interfaces:**
- Produces（供 Task 6/7 使用）：
  - `SyndromeCandidate { syndrome: string; confidence: number; matched: string[]; formulas: string[]; herbs: string[] }`
  - `SyndromeEvent { symptoms: string[]; candidates: SyndromeCandidate[] }`
  - `sendMessageStream(sessionId, content, onContent, onDone, onError, onSyndrome: (e: SyndromeEvent) => void): AbortController`（**新增第 6 个参数**）

- [ ] **Step 1: 加类型定义**

在 `frontend/src/api/chat.ts` 中，紧跟 `Message` 接口之后追加：

```ts
export interface SyndromeCandidate {
  syndrome: string;
  confidence: number;
  matched: string[];
  formulas: string[];
  herbs: string[];
}

export interface SyndromeEvent {
  symptoms: string[];
  candidates: SyndromeCandidate[];
}
```

- [ ] **Step 2: 扩展回调签名**

把 `sendMessageStream` 的签名改为（新增最后一个参数）：

```ts
export function sendMessageStream(
  sessionId: number,
  content: string,
  onContent: (text: string) => void,
  onDone: (messageId: number) => void,
  onError: (err: string) => void,
  onSyndrome: (e: SyndromeEvent) => void
): AbortController {
```

同步更新该函数的 JSDoc，补一行：

```ts
 * onSyndrome: 收到本地辨证结果时回调（在正文之前推送）
```

- [ ] **Step 3: 处理 syndrome 事件分支**

在 SSE 解析的分支链中，把：

```ts
              if (data.type === 'content') {
                onContent(data.text);
              } else if (data.type === 'done') {
```

改为：

```ts
              if (data.type === 'content') {
                onContent(data.text);
              } else if (data.type === 'syndrome') {
                onSyndrome({ symptoms: data.symptoms ?? [], candidates: data.candidates ?? [] });
              } else if (data.type === 'done') {
```

- [ ] **Step 4: 类型检查**

Run: `cd frontend && npx tsc --noEmit`
Expected: 报错指出 `ConsultationPage.tsx` 调用处缺少第 6 个参数（这是预期的，Task 7 修复）。

> 说明：本任务单独执行时 tsc 会报 1 个错（调用方未传新参数），这是接口变更的必然中间态——Task 7 完成后即消除。若要避免中间态红灯，可将 Task 5 与 Task 7 合并执行。

- [ ] **Step 5: 提交**

```bash
git add frontend/src/api/chat.ts
git commit -m "feat(api): add syndrome event type and onSyndrome callback to chat stream"
```

---

### Task 6: 辨证提示侧栏组件

**Files:**
- Create: `frontend/src/components/SyndromeHintPanel.tsx`

**Interfaces:**
- Consumes: `SyndromeEvent`、`SyndromeCandidate`（Task 5 定义于 `../api/chat`）
- Produces: `export default function SyndromeHintPanel({ data }: { data: SyndromeEvent | null })`

- [ ] **Step 1: 创建组件**

新建 `frontend/src/components/SyndromeHintPanel.tsx`（纯展示，不做任何计算）：

```tsx
import type { SyndromeEvent } from '../api/chat';

export default function SyndromeHintPanel({ data }: { data: SyndromeEvent | null }) {
  return (
    <aside className="w-full lg:w-72 shrink-0 border-t lg:border-t-0 lg:border-l border-tcm-border bg-tcm-card/60 overflow-y-auto">
      <div className="px-4 py-3 border-b border-tcm-border">
        <h3 className="text-sm font-bold text-tcm-brown">🧭 本地辅助辨证</h3>
        <p className="text-[10px] text-tcm-brown-light mt-0.5">
          规则引擎实时判定，非大模型生成
        </p>
      </div>

      <div className="p-4 space-y-4">
        {!data ? (
          <p className="text-xs text-tcm-brown-light">
            开始问诊后，本地辨证引擎将在此给出证型候选。
          </p>
        ) : (
          <>
            {/* 抽取到的症状 */}
            <div>
              <p className="text-xs font-medium text-tcm-brown mb-1.5">
                已识别症状（{data.symptoms.length}）
              </p>
              {data.symptoms.length === 0 ? (
                <p className="text-[10px] text-tcm-brown-light">暂未识别到标准症状</p>
              ) : (
                <div className="flex flex-wrap gap-1">
                  {data.symptoms.map((s) => (
                    <span
                      key={s}
                      className="text-[10px] px-2 py-0.5 rounded-full bg-tcm-gold/15 text-tcm-gold"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* 证型候选 */}
            <div>
              <p className="text-xs font-medium text-tcm-brown mb-1.5">证型候选</p>
              {data.candidates.length === 0 ? (
                <p className="text-[10px] text-tcm-brown-light">
                  尚未得出明确结论，请继续补充症状。
                </p>
              ) : (
                <ul className="space-y-3">
                  {data.candidates.map((c, i) => (
                    <li
                      key={c.syndrome}
                      className="bg-tcm-bg rounded-xl p-3 animate-fade-in"
                    >
                      <div className="flex items-center justify-between mb-1">
                        <span className="text-sm font-semibold text-tcm-brown">
                          <span className="text-tcm-gold mr-1">{i + 1}.</span>
                          {c.syndrome}
                        </span>
                        <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-tcm-red/10 text-tcm-red font-medium">
                          {Math.round(c.confidence * 100)}%
                        </span>
                      </div>
                      <div className="h-1 bg-tcm-border/40 rounded-full overflow-hidden mb-1.5">
                        <div
                          className="h-full bg-gradient-to-r from-tcm-gold to-tcm-red rounded-full"
                          style={{ width: `${c.confidence * 100}%` }}
                        />
                      </div>
                      {c.matched.length > 0 && (
                        <p className="text-[10px] text-tcm-brown-light">
                          命中：{c.matched.join('、')}
                        </p>
                      )}
                      {c.formulas.length > 0 && (
                        <p className="text-[10px] text-tcm-brown mt-0.5">
                          方剂：{c.formulas.join('、')}
                        </p>
                      )}
                      {c.herbs.length > 0 && (
                        <p className="text-[10px] text-tcm-brown mt-0.5">
                          中药：{c.herbs.join('、')}
                        </p>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </>
        )}
      </div>
    </aside>
  );
}
```

- [ ] **Step 2: 类型检查**

Run: `cd frontend && npx tsc --noEmit`
Expected: 仅剩 `ConsultationPage.tsx` 缺参数那 1 个错（Task 7 消除），`SyndromeHintPanel.tsx` 本身无错

- [ ] **Step 3: 提交**

```bash
git add frontend/src/components/SyndromeHintPanel.tsx
git commit -m "feat(ui): add SyndromeHintPanel for realtime local syndrome candidates"
```

---

### Task 7: 问诊页接线与三栏布局

**Files:**
- Modify: `frontend/src/pages/ConsultationPage.tsx`
- Test: 手动验收（浏览器）

**Interfaces:**
- Consumes: `SyndromeHintPanel`（Task 6）、`SyndromeEvent` 与 `sendMessageStream` 的新签名（Task 5）

- [ ] **Step 1: 引入组件与状态**

在 `ConsultationPage.tsx` 顶部导入区加入：

```tsx
import SyndromeHintPanel from '../components/SyndromeHintPanel';
import type { SyndromeEvent } from '../api/chat';
```

在组件内 state 声明区（`const [isStreaming, setIsStreaming] = useState(false);` 附近）加入：

```tsx
  const [syndromeHint, setSyndromeHint] = useState<SyndromeEvent | null>(null);
```

- [ ] **Step 2: 传入回调并重置状态**

把 `handleSend` 中调用 `chatApi.sendMessageStream(...)` 的部分，在 `onError` 回调之后补上第 6 个参数：

```tsx
      (err) => {
        streamingRef.current = '';
        setStreamingText('');
        setIsStreaming(false);
        alert('AI 回复失败: ' + err);
      },
      (e) => setSyndromeHint(e)
    );
```

并在 `handleSend` 开头（`setIsStreaming(true);` 之后）重置上一轮提示：

```tsx
    setSyndromeHint(null);
```

另外在 `handleSelectSession` 与 `handleNewSession` 中，切换会话时同样重置：

```tsx
    setSyndromeHint(null);
```

- [ ] **Step 3: 三栏布局**

把页面根节点（原为两栏）改为三栏，并在窄屏下把提示栏移到下方：

```tsx
  return (
    <div className="flex flex-col lg:flex-row h-[calc(100vh-56px-32px)]">
      <SessionList
        activeId={activeSession?.id ?? null}
        onSelect={handleSelectSession}
        onNew={handleNewSession}
        refreshKey={sessionsRefresh}
      />
      <div className="flex-1 flex flex-col min-w-0">
```

（中间对话区内容保持不变。）

在对话区 `</div>` 闭合之后、根节点 `</div>` 之前插入提示栏——但**仅在已有会话时显示**：

```tsx
      {activeSession && <SyndromeHintPanel data={syndromeHint} />}
```

- [ ] **Step 4: 类型检查**

Run: `cd frontend && npx tsc --noEmit`
Expected: 0 错误（Task 5 遗留的缺参数错误在此消除）

- [ ] **Step 5: 手动验收**

启动前后端（`start.bat` 或分别启动 9005 / 5173），在 `/consultation` 完成：

1. 新建会话 → 发送「我怕冷，不出汗，浑身疼，还有点鼻塞」；
2. 预期：**侧栏在回答正文出现之前**先显示出症状标签与证型候选（应为「风寒表实证」，置信度约 71%，推荐方剂麻黄汤）；
3. 预期：AI 的回答内容与侧栏证型一致，且不再自行编造其他方剂；
4. 再发一句「我不发烧，就是怕冷」→ 侧栏应更新；
5. 缩小浏览器窗口至 < 1024px → 提示栏应移到对话区下方而非消失。

- [ ] **Step 6: 提交**

```bash
git add frontend/src/pages/ConsultationPage.tsx
git commit -m "feat(ui): wire syndrome hint panel into consultation page (3-column layout)"
```

---

### Task 8: 文档同步

**Files:**
- Modify: `docs/thesis.md`、`docs/test_report.md`、`docs/NEXT_STEPS.md`

**Interfaces:** 无代码接口。

- [ ] **Step 1: 更新论文**

`docs/thesis.md`：
1. §1.3「主要研究内容」加一条：集成 AI 问诊与本地辨证引擎，使问诊报告结论由本地引擎产出；
2. §5 新增小节「5.4 问诊与本地辨证引擎的集成」：说明症状抽取（LLM 只做抽取/翻译，约束到 60 词表）→ 本地规则匹配（推理）→ 结论注入提示词（AI 只做表达）的三段式，并给出 SSE 事件序列；
3. §6.3 前端实现要点补一条：问诊页三栏布局与实时辨证提示栏；
4. 复核 §1/§5 中原有「AI 只做表达，不做推理」表述——集成完成后该表述**已完全成立**，可去掉此前的保留说明。

- [ ] **Step 2: 更新测试报告**

`docs/test_report.md`：
1. §4.1 单元测试表新增三行（词表导出 4 项、症状抽取解析 8 项、提示词构造 5 项），并更新合计数字；
2. §4.2 接口验收表新增一项：问诊 SSE 含 `syndrome` 事件且先于 `content`；
3. §4.4 界面验收表补充问诊页侧栏验收项。

- [ ] **Step 3: 更新交接清单**

`docs/NEXT_STEPS.md`：新增一节记录本模块已完成（含 spec 与 plan 路径、测试数字、SSE 事件约定），并更新文档头的 HEAD 与日期。

- [ ] **Step 4: 核对数字真实性**

运行 `cd backend && python -m pytest tests -q` 与 `cd frontend && npx tsc --noEmit`，把**实际输出**的数字（测试总数、是否 0 failed、tsc 是否 0 错误）写入三份文档，不得凭估算填写。

- [ ] **Step 5: 提交**

```bash
git add docs/thesis.md docs/test_report.md docs/NEXT_STEPS.md
git commit -m "docs: sync thesis, test report and handover notes with consultation-syndrome integration"
```

---

## 完成标准

全部任务完成后应满足：

1. `cd backend && python -m pytest tests -q` — 0 failed（含新增 17 项用例）；
2. `cd frontend && npx tsc --noEmit` — 0 错误；
3. 浏览器中 `/consultation` 发送症状后，侧栏**先于**回答正文显示证型候选，且回答内容与本地结论一致；
4. 抽取环节失败时对话仍可正常进行（可临时改坏 `extract_symptoms` 验证）；
5. 三份文档数字与实测一致。
