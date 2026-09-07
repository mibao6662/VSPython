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
