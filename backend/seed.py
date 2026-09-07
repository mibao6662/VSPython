# -*- coding: utf-8 -*-
"""数据库种子脚本 — 将 herbs.json 中的数据写入 herbs 表"""

import json
import os
import sys

# 确保可以从 backend/ 目录运行
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, init_db
from models.herb import Herb

HERBS_JSON = os.path.join(os.path.dirname(__file__), "..", "data", "herbs.json")


def seed_herbs():
    """从 herbs.json 读取数据并写入数据库（跳过已存在的记录）"""
    if not os.path.exists(HERBS_JSON):
        print(f"[ERROR] Data file not found: {HERBS_JSON}")
        return

    with open(HERBS_JSON, "r", encoding="utf-8") as f:
        herbs_data = json.load(f)

    init_db()
    db = SessionLocal()

    added = 0
    skipped = 0

    for entry in herbs_data:
        name = entry.get("name", "").strip()
        if not name:
            continue

        existing = db.query(Herb).filter(Herb.name == name).first()
        if existing:
            skipped += 1
            continue

        herb = Herb(
            name=name,
            properties=f"{entry.get('nature', '')}，{'、'.join(entry.get('taste', []))}",
            meridian_entry="归" + "、".join(entry.get("meridians", [])) + "经",
            functions="，".join(entry.get("functions", [])),
            typical_formulas=json.dumps([], ensure_ascii=False),  # 从 formulas.json 补充则修改此处
        )
        db.add(herb)
        added += 1

    db.commit()
    db.close()
    print(f"[OK] Herb seeding done: {added} added, {skipped} skipped (already exist)")


if __name__ == "__main__":
    seed_herbs()
