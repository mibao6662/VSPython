# -*- coding: utf-8 -*-
"""知识图谱种子脚本 — 从 JSON 数据构建 症状→证型→方剂→中药 关系图谱"""

import json
import os
import sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, init_db
from models.knowledge import KgNode, KgLink

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def load_json(name: str):
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        print(f"  [WARN] {name} not found, skipping")
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def seed_knowledge_graph():
    """从 herbs.json / formulas.json / syndromes.json / symptom_syndrome_map.json 构建图谱"""
    init_db()
    db = SessionLocal()

    # 清除旧数据
    db.query(KgLink).delete()
    db.query(KgNode).delete()
    db.commit()

    node_map: dict[str, int] = {}   # name → node_id
    added = OrderedDict()           # 保持插入顺序 (name, label)

    # ── 1. 中药节点 ────────────────────────────────────
    herbs = load_json("herbs.json") or []
    for h in herbs:
        name = h["name"]
        if name not in added:
            added[name] = "herb"

    # ── 2. 方剂节点 ────────────────────────────────────
    formulas = load_json("formulas.json") or []
    for f in formulas:
        name = f["name"]
        if name not in added:
            added[name] = "formula"

    # ── 3. 证型节点 ────────────────────────────────────
    syndromes = load_json("syndromes.json") or []
    for s in syndromes:
        name = s["name"]
        if name not in added:
            added[name] = "disease"

    # ── 4. 症状节点 ────────────────────────────────────
    ssm = load_json("symptom_syndrome_map.json") or {}
    for symptom in ssm.keys():
        if symptom not in added:
            added[symptom] = "symptom"

    # ── 4.5 补全方剂组成的 herb 节点 ──────────────────
    # formulas.json 组成引用了 herbs.json 未收录的药（如生姜/大枣/杏仁），
    # 若不为它们建节点，seed 会跳过这些「组成药方」边 → 方剂组成残缺。
    # 只补节点、不改 herbs.json，避免影响 herbs 表/训练集规模。
    for formula in formulas:
        for ing in formula.get("composition", []):
            name = ing.get("herb_name")
            if name and name not in added:
                added[name] = "herb"

    # ── 批量插入节点 ────────────────────────────────────
    for name, label in added.items():
        node = KgNode(name=name, label=label)
        db.add(node)
        db.flush()   # 获取 id
        node_map[name] = node.id
    db.commit()
    print(f"[OK] {len(node_map)} nodes created (herb={sum(1 for v in added.values() if v=='herb')} "
          f"formula={sum(1 for v in added.values() if v=='formula')} "
          f"disease={sum(1 for v in added.values() if v=='disease')} "
          f"symptom={sum(1 for v in added.values() if v=='symptom')})")

    # ── 构建关系 ────────────────────────────────────────
    links_added = 0

    # 关系 1: 症状 → 证型（symptom_syndrome_map）
    for symptom, syndrome_list in ssm.items():
        src = node_map.get(symptom)
        if not src:
            continue
        for syn in syndrome_list:
            tgt = node_map.get(syn)
            if tgt:
                db.add(KgLink(source_id=src, target_id=tgt, relation_type="表现为"))
                links_added += 1

    # 关系 2: 证型 → 方剂（syndromes.relate_formulas）
    for syn in syndromes:
        src = node_map.get(syn["name"])
        if not src:
            continue
        for formula_name in syn.get("related_formulas", []):
            tgt = node_map.get(formula_name)
            if tgt:
                db.add(KgLink(source_id=src, target_id=tgt, relation_type="对应方剂"))
                links_added += 1

    # 关系 3: 方剂 → 中药（formulas.composition）
    for formula in formulas:
        src = node_map.get(formula["name"])
        if not src:
            continue
        for ing in formula.get("composition", []):
            herb_name = ing["herb_name"]
            tgt = node_map.get(herb_name)
            if tgt:
                db.add(KgLink(source_id=tgt, target_id=src, relation_type=f"组成药方（{ing.get('role', '')}）"))
                links_added += 1

    db.commit()
    db.close()
    print(f"[OK] {links_added} links created")
    print("[OK] Knowledge graph seeding complete!")


if __name__ == "__main__":
    seed_knowledge_graph()
