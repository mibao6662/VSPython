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
