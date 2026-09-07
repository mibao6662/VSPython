# 本地辨证引擎 实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现本地规则表辨证引擎——输入症状集，输出证型/方剂/中药及置信度，不依赖外部 API。

**Architecture:** 纯 Python 模块 `backend/algorithms/syndrome.py`，内含规则表 + 加权匹配算法。通过 `backend/routers/syndrome.py` 暴露 REST 接口。前端「模拟问诊」页调用该接口做本地辨证，DeepSeek 仅作为可选润色。

**Tech Stack:** Python 3.13, pytest, FastAPI, SQLAlchemy

**Spec:** `docs/superpowers/specs/2026-09-07-tcm-graduation-project-upgrade-design.md`

## Global Constraints

- Python 3.13；用 `Mapped` / `mapped_column` 的 SQLAlchemy 2.0 风格（与现有 models 一致）
- 规则表数据独立成 JSON 文件，不硬编码在代码里（便于答辩讲解 + 扩展）
- 证型名称须与 `data/syndromes.json` 中的 `name` 字段一致
- 所有 print 用 ASCII（Windows GBK 控制台不认 emoji/中文符号）
- 接口要保持与现有 schemas 一致（Pydantic v2）

---

### Task 1: 证型规则库数据文件

**Files:**
- Create: `backend/data/rules/syndrome_rules.json`
- Test: `backend/tests/test_rules_loader.py`

**Interfaces:**
- Produces: `load_rules() -> list[dict]` 返回规则字典列表，每条含：
  `{"syndrome": str, "features": list[str], "weight": int, "formulas": list[str], "herbs": list[str]}`

**说明**：规则数据必须**严格对齐** `data/syndromes.json` 的证型名和 `data/formulas.json` 的方剂名——否则辨证结果与知识图谱/数据库对不上，答辩露馅。证型 11 个、方剂 12 个。这里为每个证型手动配置特征症状、权重、关联方剂、关联中药，全部从现有数据源验证命名一致性。

- [ ] **Step 1: 写规则库加载测试（先失败）**

```python
# backend/tests/test_rules_loader.py
import json, os
from pathlib import Path

BASE = Path(__file__).parent.parent

def test_load_rules_from_json():
    p = BASE / "data" / "rules" / "syndrome_rules.json"
    assert p.exists(), "规则文件不存在"
    rules = json.loads(p.read_text(encoding="utf-8"))
    assert isinstance(rules, list) and len(rules) > 0
    for r in rules:
        assert {"syndrome", "features", "weight", "formulas", "herbs"} <= set(r.keys())
        assert r["weight"] > 0
        assert isinstance(r["features"], list) and len(r["features"]) > 0
        assert isinstance(r["formulas"], list)
        assert isinstance(r["herbs"], list)

def test_syndrome_names_match_seed_data():
    """验证规则里的证型名与 data/syndromes.json 一致"""
    rules = json.loads((BASE / "data" / "rules" / "syndrome_rules.json").read_text(encoding="utf-8"))
    seed = json.loads((BASE.parent / "data" / "syndromes.json").read_text(encoding="utf-8"))
    seed_names = {s.get("name") for s in seed if isinstance(s, dict)}
    for r in rules:
        assert r["syndrome"] in seed_names, f"证型 {r['syndrome']} 不在 syndromes.json 中"

def test_formula_names_match_seed_data():
    """验证规则里的方剂名与 data/formulas.json 一致"""
    rules = json.loads((BASE / "data" / "rules" / "syndrome_rules.json").read_text(encoding="utf-8"))
    seed = json.loads((BASE.parent / "data" / "formulas.json").read_text(encoding="utf-8"))
    seed_names = {d.get("name") for d in seed if isinstance(d, dict)}
    for r in rules:
        for f in r["formulas"]:
            assert f in seed_names, f"方剂 {f} 不在 formulas.json 中"
```

- [ ] **Step 2: 运行确认失败**

Run: `python -m pytest backend/tests/test_rules_loader.py -v`
Expected: FAIL（文件不存在，AssertionError）

- [ ] **Step 3: 创建规则 JSON（证型名与 syndromes.json 严格一致）**

```json
[
  {
    "syndrome": "风寒表实证",
    "features": ["恶寒重", "发热轻", "无汗", "头身疼痛", "鼻塞流涕", "舌苔薄白", "脉浮紧"],
    "weight": 5,
    "formulas": ["麻黄汤"],
    "herbs": ["麻黄", "桂枝", "杏仁", "甘草"]
  },
  {
    "syndrome": "风寒表虚证",
    "features": ["发热轻", "恶风", "有汗", "鼻塞流涕", "舌苔薄白", "脉浮缓"],
    "weight": 5,
    "formulas": ["桂枝汤"],
    "herbs": ["桂枝", "白芍", "生姜", "大枣"]
  },
  {
    "syndrome": "风热表证",
    "features": ["发热重", "恶寒轻", "微汗", "咽喉肿痛", "咳嗽", "痰黄黏", "舌尖红", "脉浮数"],
    "weight": 5,
    "formulas": ["银翘散", "桑菊饮"],
    "herbs": ["金银花", "连翘", "桑叶", "菊花"]
  },
  {
    "syndrome": "脾胃气虚证",
    "features": ["腹胀纳少", "少气懒言", "面色萎黄", "大便溏薄", "神疲乏力", "舌淡", "脉缓弱"],
    "weight": 5,
    "formulas": ["四君子汤", "补中益气汤"],
    "herbs": ["人参", "白术", "茯苓", "甘草"]
  },
  {
    "syndrome": "血虚证",
    "features": ["面色苍白", "头晕目眩", "心悸", "失眠", "手足麻木", "舌淡", "脉细"],
    "weight": 5,
    "formulas": ["四物汤"],
    "herbs": ["当归", "川芎", "白芍", "熟地黄"]
  },
  {
    "syndrome": "气血两虚证",
    "features": ["面色苍白", "神疲乏力", "头晕目眩", "心悸气短", "舌淡", "脉细弱"],
    "weight": 5,
    "formulas": ["八珍汤", "归脾汤"],
    "herbs": ["人参", "白术", "当归", "熟地黄"]
  },
  {
    "syndrome": "肾阳虚证",
    "features": ["腰膝酸软", "畏寒肢冷", "夜尿频多", "精神不振", "舌淡胖", "脉沉迟"],
    "weight": 5,
    "formulas": ["金匮肾气丸"],
    "herbs": ["附子", "肉桂", "熟地黄", "山茱萸"]
  },
  {
    "syndrome": "肾阴虚证",
    "features": ["腰膝酸软", "头晕耳鸣", "盗汗", "五心烦热", "舌红少苔", "脉细数"],
    "weight": 5,
    "formulas": ["六味地黄丸"],
    "herbs": ["熟地黄", "山茱萸", "山药", "泽泻"]
  },
  {
    "syndrome": "肝气郁结证",
    "features": ["情志抑郁", "胸胁胀满", "善太息", "月经不调", "脉弦"],
    "weight": 5,
    "formulas": ["逍遥散"],
    "herbs": ["柴胡", "白芍", "当归", "薄荷"]
  },
  {
    "syndrome": "痰湿证",
    "features": ["咳嗽痰多", "痰白黏", "胸闷", "形体肥胖", "舌苔白腻", "脉滑"],
    "weight": 5,
    "formulas": ["二陈汤"],
    "herbs": ["半夏", "陈皮", "茯苓", "甘草"]
  },
  {
    "syndrome": "少阳证",
    "features": ["寒热往来", "口苦", "咽干", "目眩", "胸胁苦满", "脉弦"],
    "weight": 5,
    "formulas": ["小柴胡汤"],
    "herbs": ["柴胡", "黄芩", "半夏", "生姜"]
  }
]
```

- [ ] **Step 4: 运行确认通过**

Run: `python -m pytest backend/tests/test_rules_loader.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/data/rules/syndrome_rules.json backend/tests/test_rules_loader.py
git commit -m "feat: add syndrome rules data file"
```

---

### Task 2: 辨证引擎核心算法

**Files:**
- Create: `backend/algorithms/__init__.py`
- Create: `backend/algorithms/syndrome.py`
- Test: `backend/tests/test_syndrome_engine.py`

**Interfaces:**
- Consumes: `syndrome_rules.json`（Task 1）
- Produces:
  - `load_rules() -> list[dict]`：加载规则
  - `classify_symptoms(symptoms: list[str]) -> list[dict]`：返回按置信度排序的证型列表，每项含 `{"syndrome", "confidence", "matched", "formulas", "herbs"}`
  - `classify_symptoms(symptoms)` 最高置信度若为 0，返回空列表 `[]`（无法匹配）

- [ ] **Step 1: 写失败测试**

```python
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
```

- [ ] **Step 2: 运行确认失败**

Run: `python -m pytest backend/tests/test_syndrome_engine.py -v`
Expected: FAIL（`algorithms/syndrome.py` 不存在 → ImportError）

- [ ] **Step 3: 实现算法**

```python
# backend/algorithms/__init__.py
# -*- coding: utf-8 -*-
from .syndrome import load_rules, classify_symptoms

__all__ = ["load_rules", "classify_symptoms"]
```

```python
# backend/algorithms/syndrome.py
# -*- coding: utf-8 -*-
"""本地规则表辨证引擎 — 输入症状集，输出证型/方剂/中药及置信度。

纯本地、可解释，不依赖外部 API。
"""

import json
import os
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


def _match_score(features: set[str], rule_features: list[str]) -> int:
    """计算命中特征数量"""
    return sum(1 for f in rule_features if f in features)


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
```

- [ ] **Step 4: 运行确认通过**

Run: `python -m pytest backend/tests/test_syndrome_engine.py -v`
Expected: PASS（3 个用例全绿）

- [ ] **Step 5: Commit**

```bash
git add backend/algorithms/__init__.py backend/algorithms/syndrome.py backend/tests/test_syndrome_engine.py
git commit -m "feat: add local syndrome classification engine"
```

---

### Task 3: 辨证 API 路由

**Files:**
- Modify: `backend/schemas.py`
- Create: `backend/routers/syndrome.py`
- Modify: `backend/main.py`
- Test: `backend/tests/test_syndrome_api.py`

**Interfaces:**
- Consumes: `classify_symptoms()`（Task 2）
- Produces: `POST /api/syndrome/diagnose`（body `{"symptoms": ["畏寒"]}`），返回 `{"results": [{"syndrome","confidence","matched","formulas","herbs"}], "ai_note": str|null}`

- [ ] **Step 1: 写失败测试**

```python
# backend/tests/test_syndrome_api.py
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_diagnose_basic():
    r = client.post("/api/syndrome/diagnose", json={"symptoms": ["恶寒重", "发热轻", "无汗"]})
    assert r.status_code == 200
    data = r.json()
    assert "results" in data
    assert data["results"][0]["syndrome"] == "风寒表实证"

def test_diagnose_no_match():
    r = client.post("/api/syndrome/diagnose", json={"symptoms": ["xyz"]})
    assert r.status_code == 200
    assert r.json()["results"] == []
```

- [ ] **Step 2: 运行确认失败**

Run: `python -m pytest backend/tests/test_syndrome_api.py -v`
Expected: FAIL（404 No route / import）

- [ ] **Step 3: 添加 schemas + 路由**

在 `schemas.py` 末尾追加：

```python
# ═══ 本地辨证 ═══════════════════════════════════════

class SymptomDiagnoseRequest(BaseModel):
    symptoms: list[str] = Field(..., min_length=1, description="症状标签列表")


class SyndromeResult(BaseModel):
    syndrome: str
    confidence: float
    matched: list[str]
    formulas: list[str]
    herbs: list[str]


class SymptomDiagnoseResponse(BaseModel):
    results: list[SyndromeResult]
    ai_note: Optional[str] = None
```

创建 `backend/routers/syndrome.py`：

```python
# -*- coding: utf-8 -*-
"""本地辨证路由 — 纯规则匹配，不调外部 API"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas import SymptomDiagnoseRequest, SymptomDiagnoseResponse, SyndromeResult
from algorithms.syndrome import classify_symptoms

router = APIRouter()


@router.post("/diagnose", response_model=SymptomDiagnoseResponse)
def diagnose(body: SymptomDiagnoseRequest, db: Session = Depends(get_db)):
    """输入症状，用本地规则引擎匹配证型"""
    results = classify_symptoms(body.symptoms)
    # 当前为纯本地匹配，ai_note 预留（后续可接 DeepSeek 润色）
    return SymptomDiagnoseResponse(
        results=[SyndromeResult(**r) for r in results],
        ai_note=None,
    )
```

在 `main.py` 注册路由（在 `app.include_router(kg_router...)` 后追加）：

```python
from routers.syndrome import router as syndrome_router
app.include_router(syndrome_router, prefix="/api/syndrome", tags=["本地辨证"])
```

- [ ] **Step 4: 运行确认通过**

Run: `python -m pytest backend/tests/test_syndrome_api.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/schemas.py backend/routers/syndrome.py backend/main.py backend/tests/test_syndrome_api.py
git commit -m "feat: add syndrome diagnose REST endpoint"
```

---

### Task 4: 前端辨证页面

**Files:**
- Create: `frontend/src/api/syndrome.ts`
- Modify: `frontend/src/App.tsx`
- Modify: `frontend/src/components/Layout.tsx`
- Create: `frontend/src/pages/SyndromePage.tsx`

**Interfaces:**
- Consumes: `POST /api/syndrome/diagnose`
- Produces: 前端「辨证论治」页面，含症状选择 + 结果展示

- [ ] **Step 1: 写 API 客户端**

```typescript
// frontend/src/api/syndrome.ts
import client from './client';

export interface SyndromeResult {
  syndrome: string;
  confidence: number;
  matched: string[];
  formulas: string[];
  herbs: string[];
}

export interface DiagnoseResponse {
  results: SyndromeResult[];
  ai_note: string | null;
}

export async function diagnose(symptoms: string[]): Promise<DiagnoseResponse> {
  const res = await client.post('/syndrome/diagnose', { symptoms });
  return res.data;
}
```

- [ ] **Step 2: 创建辨证页面**

```tsx
// frontend/src/pages/SyndromePage.tsx
import { useState } from 'react';
import * as syndromeApi from '../api/syndrome';

const ALL_SYMPTOMS = [
  '恶寒重','发热轻','无汗','头身疼痛','鼻塞流涕','发热重','恶寒轻','微汗','咽喉肿痛','咳嗽',
  '痰黄黏','畏寒肢冷','腹胀纳少','腹痛喜温喜按','大便溏薄','胃脘灼痛','饥不欲食','口干咽燥',
  '情志抑郁','胸胁胀满','善太息','面色苍白','神疲乏力','头晕目眩','心悸气短','腰膝酸软',
  '夜尿频多','舌淡','舌红少苔','脉弦'
];

export default function SyndromePage() {
  const [selected, setSelected] = useState<string[]>([]);
  const [results, setResults] = useState<syndromeApi.SyndromeResult[]>([]);
  const [error, setError] = useState('');

  const toggle = (s: string) => {
    setSelected((prev) => prev.includes(s) ? prev.filter(x => x !== s) : [...prev, s]);
  };

  const run = async () => {
    setError('');
    try {
      const res = await syndromeApi.diagnose(selected);
      setResults(res.results);
    } catch (e: any) {
      setError(e.response?.data?.detail || '辨证失败');
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-10 space-y-6">
      <div className="text-center">
        <h1 className="text-3xl font-bold text-tcm-brown inline-block page-title">🩺 辨证论治</h1>
        <p className="text-sm text-tcm-brown-light mt-4">选择症状 → 本地智能辨证 → 推荐方剂</p>
      </div>

      <div className="flex flex-wrap gap-2 justify-center">
        {ALL_SYMPTOMS.map((s) => (
          <button
            key={s}
            onClick={() => toggle(s)}
            className={`px-3 py-1.5 rounded-full text-sm border transition-all ${
              selected.includes(s)
                ? 'bg-tcm-red text-white border-tcm-red shadow'
                : 'bg-tcm-card text-tcm-brown border-tcm-border hover:border-tcm-red'
            }`}
          >
            {s}
          </button>
        ))}
      </div>

      <div className="text-center">
        <button onClick={run} disabled={selected.length === 0} className="btn-primary px-8">
          开始辨证
        </button>
      </div>

      {error && <div className="text-center text-tcm-red">{error}</div>}

      {results.length === 0 && selected.length > 0 && !error && (
        <div className="text-center text-tcm-brown-light text-sm">未匹配到明确证型，请补充更多症状</div>
      )}

      <div className="space-y-3">
        {results.map((r) => (
          <div key={r.syndrome} className="tcm-card bg-tcm-card border border-tcm-border rounded-2xl p-5">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-lg font-bold text-tcm-brown">📌 {r.syndrome}</h3>
              <span className="text-xs px-2 py-1 rounded-full bg-tcm-red/10 text-tcm-red font-medium">
                置信度 {Math.round(r.confidence * 100)}%
              </span>
            </div>
            <p className="text-xs text-tcm-brown-light mb-2">命中症状：{r.matched.join('、')}</p>
            {r.formulas.length > 0 && (
              <p className="text-sm text-tcm-brown"><b>推荐方剂：</b>{r.formulas.join('、')}</p>
            )}
            {r.herbs.length > 0 && (
              <p className="text-sm text-tcm-brown mt-1"><b>常用中药：</b>{r.herbs.join('、')}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
```

- [ ] **Step 3: 注册路由 + 导航**

`App.tsx` 加 import 和 Route：

```tsx
import SyndromePage from './pages/SyndromePage';
// 在 <Route path="/graph" ... /> 后加：
<Route path="/syndrome" element={<SyndromePage />} />
```

`Layout.tsx` 的 `<nav>` 里再加一个链接（在知识图谱后）：

```tsx
<Link to="/syndrome" className={navClass('/syndrome')}>🩺 辨证论治</Link>
```

- [ ] **Step 4: 验证（浏览器 + 构建检查）**

Run: 前端 `npx tsc --noEmit`（应无报错）；浏览器访问 `http://localhost:5173/syndrome`
Expected: 页面显示症状tag，选几个点「开始辨证」，下方出现证型卡片

- [ ] **Step 5: Commit**

```bash
git add frontend/src/api/syndrome.ts frontend/src/pages/SyndromePage.tsx frontend/src/App.tsx frontend/src/components/Layout.tsx
git commit -m "feat: add syndrome diagnosis frontend page"
```

---

### Task 5: 扩充数据源方剂（确保辨证规则方剂可查、可入图谱）

**Files:**
- Modify: `data/formulas.json`（追加银翘散、桑菊饮）
- Test: `backend/tests/test_formulas_consistency.py`

**Interfaces:**
- Consumes: 无（独立数据补充）
- Produces: `data/formulas.json` 新增两个权威方剂条目，保证 Task 1 规则里引用的所有方剂在数据源/图谱中可查询

**背景**：辨证规则中「风热表证」引用了 `银翘散`/`桑菊饮`（真实存在的经典方剂），但当前 `data/formulas.json` 未收录，会导致辨证后无法关联到知识图谱里的方剂节点。本任务补齐数据源。

- [ ] **Step 1: 写一致性测试（先失败）**

```python
# backend/tests/test_formulas_consistency.py
import json
from pathlib import Path

BASE = Path(__file__).parent.parent

def test_all_rules_formulas_exist_in_source():
    """辨证规则引用的每个方剂，都必须存在于 formulas.json"""
    rules = json.loads((BASE / "data" / "rules" / "syndrome_rules.json").read_text(encoding="utf-8"))
    formulas = json.loads((BASE.parent / "data" / "formulas.json").read_text(encoding="utf-8"))
    formula_names = {d.get("name") for d in formulas}
    for r in rules:
        for f in r["formulas"]:
            assert f in formula_names, f"方剂 '{f}' 未在 formulas.json 中，辨证后将无法关联图谱"
```

- [ ] **Step 2: 运行确认失败**

Run: `python -m pytest backend/tests/test_formulas_consistency.py -v`
Expected: FAIL（银翘散/桑菊饮 不在 formulas.json）

- [ ] **Step 3: 往 `data/formulas.json` 末尾追加两个方剂**

在数组最后一个元素 `}` 之后、`]` 之前插入（注意 `,` 分隔）：

```json
  ,
  {
    "name": "银翘散",
    "pinyin": "yin qiao san",
    "category": "解表剂",
    "source": "《温病条辨》",
    "composition": [
      {"herb_name": "金银花", "amount": "9g", "role": "君"},
      {"herb_name": "连翘", "amount": "9g", "role": "君"},
      {"herb_name": "竹叶", "amount": "6g", "role": "臣"},
      {"herb_name": "荆芥", "amount": "6g", "role": "佐"},
      {"herb_name": "牛蒡子", "amount": "6g", "role": "佐"},
      {"herb_name": "薄荷", "amount": "6g", "role": "佐"},
      {"herb_name": "甘草", "amount": "3g", "role": "使"}
    ],
    "functions": ["辛凉透表", "清热解毒"],
    "indications": ["风热表证"],
    "symptoms": ["发热", "微恶风寒", "无汗或有汗不畅", "头痛口渴", "咳嗽咽痛", "舌尖红", "苔薄白或微黄", "脉浮数"],
    "usage": "水煎服，每日一剂，分两次温服。",
    "explanation": "方中重用金银花、连翘辛凉透邪、清热解毒，共为君药；竹叶清心除烦，为臣药；荆芥、牛蒡子、薄荷疏散风热，助君药透表，为佐药；甘草调和诸药，为使药。全方辛凉宣泄、清解表热，为治温病初起风热表证的代表方。",
    "contraindications": ["外感风寒者忌用", "脾胃虚寒者慎用"]
  },
  {
    "name": "桑菊饮",
    "pinyin": "sang ju yin",
    "category": "解表剂",
    "source": "《温病条辨》",
    "composition": [
      {"herb_name": "桑叶", "amount": "7.5g", "role": "君"},
      {"herb_name": "菊花", "amount": "3g", "role": "君"},
      {"herb_name": "杏仁", "amount": "6g", "role": "臣"},
      {"herb_name": "连翘", "amount": "5g", "role": "臣"},
      {"herb_name": "薄荷", "amount": "2.5g", "role": "佐"},
      {"herb_name": "桔梗", "amount": "6g", "role": "佐"},
      {"herb_name": "甘草", "amount": "2.5g", "role": "使"},
      {"herb_name": "芦根", "amount": "6g", "role": "使"}
    ],
    "functions": ["疏风清热", "宣肺止咳"],
    "indications": ["风热犯肺咳嗽"],
    "symptoms": ["咳嗽", "身热不甚", "口渴", "微渴", "舌红苔薄黄", "脉浮数"],
    "usage": "水煎服，每日一剂，分两次温服。",
    "explanation": "方中桑叶、菊花轻清宣透，疏散上焦风热，共为君药；杏仁宣降肺气、止咳平喘，连翘清热解毒，为臣药；薄荷助发散，桔梗宣肺，为佐药；芦根清热生津，甘草调和诸药，为使药。全方疏风清热、宣肺止咳，为治风热咳嗽的常用方。",
    "contraindications": ["风寒咳嗽者忌用"]
  }
```

- [ ] **Step 4: 运行确认通过**

Run: `python -m pytest backend/tests/test_formulas_consistency.py backend/tests/test_rules_loader.py -v`
Expected: 全部 PASS（风热表证方剂已齐）

- [ ] **Step 5: 重新灌知识图谱（把新方剂节点加入图谱）**

Run: `cd backend && python seed_kg.py`
Expected: `[OK] ... nodes created ... links created`，节点数比之前多（新增银翘散/桑菊饮 2 个方剂节点）

- [ ] **Step 6: Commit**

```bash
git add data/formulas.json backend/tests/test_formulas_consistency.py
git commit -m "feat: expand formula data source for syndrome rules"
```
