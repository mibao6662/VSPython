# -*- coding: utf-8 -*-
"""知识图谱图算法单元测试 — 纯计算层，不依赖数据库"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from algorithms.graph_algo import (
    build_formula_herbs,
    clear_caches,
    compute_stats,
    get_similar_formulas,
    get_stats,
    jaccard,
    load_graph,
    rank_similar,
    _jaccard_frozen,
)


# ═══════════════════════════════════════════════════════════
# 测试工具 — 用 (名称, label) 与有向边构造轻量图
# ═══════════════════════════════════════════════════════════

def _make_graph(labels, edges):
    """labels: dict[id, (name, label)]; edges: [(src_id, tgt_id, rel)]"""
    return {i: (name, lab) for i, (name, lab) in labels.items()}, list(edges)


def _formula_graph():
    """构造 4 个方剂 + 若干中药/关系，模拟真实图谱边结构。

    关系种类同时混入「表现为/对应方剂」，验证只有 herb→formula「组成药方」进入组成。
    """
    labels = {
        1: ("人参", "herb"), 2: ("白术", "herb"), 3: ("茯苓", "herb"),
        4: ("甘草", "herb"), 5: ("当归", "herb"), 6: ("川芎", "herb"),
        7: ("白芍", "herb"), 8: ("熟地黄", "herb"),
        9: ("四君子汤", "formula"), 10: ("四物汤", "formula"),
        11: ("八珍汤", "formula"), 12: ("脾气虚证", "disease"),
        13: ("纳呆", "symptom"),
    }
    edges = [
        # 四君子汤 = 人参/白术/茯苓/甘草
        (1, 9, "组成药方（君）"), (2, 9, "组成药方（臣）"),
        (3, 9, "组成药方（佐）"), (4, 9, "组成药方（使）"),
        # 四物汤 = 当归/川芎/白芍/熟地黄
        (5, 10, "组成药方（君）"), (6, 10, "组成药方（臣）"),
        (7, 10, "组成药方（佐）"), (8, 10, "组成药方（使）"),
        # 八珍汤 = 四君子 + 四物
        (1, 11, "组成药方（君）"), (2, 11, "组成药方（臣）"),
        (3, 11, "组成药方（佐）"), (4, 11, "组成药方（使）"),
        (5, 11, "组成药方（君）"), (6, 11, "组成药方（臣）"),
        (7, 11, "组成药方（佐）"), (8, 11, "组成药方（使）"),
        # 与方剂无关的关系：病→症、证→方
        (12, 13, "表现为"),
        (12, 9, "对应方剂"),
    ]
    return labels, edges


# ═══════════════════════════════════════════════════════════
# Jaccard 相似度
# ═══════════════════════════════════════════════════════════

def test_jaccard_basic_and_symmetric():
    a = {"人参", "白术", "茯苓", "甘草"}
    b = {"人参", "白术", "茯苓", "甘草", "当归", "川芎", "白芍", "熟地黄"}
    assert jaccard(a, b) == 4 / 8
    assert jaccard(b, a) == jaccard(a, b)  # 对称


def test_jaccard_empty_and_disjoint():
    assert jaccard(set(), {"人参"}) == 0.0
    assert jaccard({"人参"}, set()) == 0.0
    assert jaccard({"人参"}, {"当归"}) == 0.0


def test_jaccard_cache_reuse():
    """命中缓存风格：相同集合对不重复计算"""
    clear_caches()
    _jaccard_frozen(frozenset({"人参"}), frozenset({"人参", "白术"}))
    before = _jaccard_frozen.cache_info().hits
    jaccard(["人参"], ["人参", "白术"])
    assert _jaccard_frozen.cache_info().hits == before + 1


# ═══════════════════════════════════════════════════════════
# 功能 1 — 图谱统计
# ═══════════════════════════════════════════════════════════

def test_compute_stats_counts():
    labels, edges = _formula_graph()
    stats = compute_stats(_make_graph(labels, edges)[0], edges)
    assert stats["node_counts"] == {
        "herb": 8, "formula": 3, "disease": 1, "symptom": 1,
    }
    # 组成药方按子类各自计数（君/臣/佐/使）
    assert stats["relation_counts"]["组成药方（君）"] == 4
    assert stats["relation_counts"]["表现为"] == 1
    assert stats["relation_counts"]["对应方剂"] == 1
    assert stats["total_nodes"] == 13
    assert stats["total_links"] == 18


def test_compute_stats_degree_centrality_top():
    """星型中心节点度数最高且排最前，centrality = 度/(N-1)"""
    labels = {
        1: ("hub", "herb"),
        2: ("a", "symptom"), 3: ("b", "symptom"), 4: ("c", "symptom"),
    }
    edges = [(1, 2, "表现为"), (1, 3, "表现为"), (1, 4, "表现为")]
    stats = compute_stats(_make_graph(labels, edges)[0], edges)
    top = stats["top_degree"]
    assert top[0]["name"] == "hub"
    assert top[0]["degree"] == 3
    assert top[0]["centrality"] == round(3 / (4 - 1), 4)  # 1.0
    assert all("degree" in item and "centrality" in item for item in top)


# ═══════════════════════════════════════════════════════════
# 功能 2 — 相似方剂推荐
# ═══════════════════════════════════════════════════════════

def test_build_formula_herbs_filters_relations():
    """只收集 herb→formula 的「组成药方」边；表现为/对应方剂不影响组成"""
    labels, edges = _formula_graph()
    comps = build_formula_herbs(*_make_graph(labels, edges))
    assert comps["四君子汤"] == frozenset({"人参", "白术", "茯苓", "甘草"})
    assert comps["八珍汤"] == frozenset(
        {"人参", "白术", "茯苓", "甘草", "当归", "川芎", "白芍", "熟地黄"}
    )
    # 证型/症状节点不应被当作方剂收录
    assert "脾气虚证" not in comps
    assert "纳呆" not in comps


def test_rank_similar_canonical():
    """四君子汤 最相似应为 八珍汤（Jaccard 4/8=0.5），而非四物汤（0）"""
    labels, edges = _formula_graph()
    comps = build_formula_herbs(*_make_graph(labels, edges))
    result = rank_similar(comps, "四君子汤", top_k=2)
    assert result and result[0]["name"] == "八珍汤"
    assert result[0]["similarity"] == 0.5
    assert set(result[0]["shared_herbs"]) == {"人参", "白术", "茯苓", "甘草"}


def test_rank_similar_excludes_self_and_zero():
    labels, edges = _formula_graph()
    comps = build_formula_herbs(*_make_graph(labels, edges))
    # 四物汤与四君子汤无共同组成 → 不出现在四君子汤结果里
    names = [r["name"] for r in rank_similar(comps, "四君子汤", top_k=10)]
    assert "四物汤" not in names
    # 结果按相似度降序
    sims = [r["similarity"] for r in rank_similar(comps, "八珍汤", top_k=10)]
    assert sims == sorted(sims, reverse=True)


def test_rank_similar_unknown_formula_returns_empty():
    comps = {"四君子汤": frozenset({"人参", "白术", "茯苓", "甘草"})}
    assert rank_similar(comps, "不存在方剂") == []


# ═══════════════════════════════════════════════════════════
# DB → 轻量结构 读取层（用内存 SQLite，验证真实加载路径）
# ═══════════════════════════════════════════════════════════

def _seed_sqlite_graph():
    """建一个内存 SQLite 图（2 方剂 + 8 中药 + 组成边），返回会话"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from database import Base
    from models.knowledge import KgNode, KgLink

    engine = create_engine("sqlite://")  # 内存库
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    herbs = ["人参", "白术", "茯苓", "甘草", "当归", "川芎", "白芍", "熟地黄"]
    db.add_all([KgNode(name=n, label="herb") for n in herbs])
    db.add_all([KgNode(name="四君子汤", label="formula"), KgNode(name="八珍汤", label="formula")])
    db.commit()

    ids = {node.name: node.id for node in db.query(KgNode).all()}

    def link(src: str, tgt: str, rel: str):
        db.add(KgLink(source_id=ids[src], target_id=ids[tgt], relation_type=rel))

    for h in ["人参", "白术", "茯苓", "甘草"]:          # 四君子汤
        link(h, "四君子汤", "组成药方（君）")
    for h in herbs:                                     # 八珍汤 = 四君子 + 四物
        link(h, "八珍汤", "组成药方（臣）")
    db.commit()
    return db


def test_db_read_layer_load_stats_and_similar():
    """覆盖 load_graph/get_stats/get_similar_formulas 的真实 DB 读取路径"""
    clear_caches()
    db = _seed_sqlite_graph()
    try:
        nodes, edges = load_graph(db)
        assert len(nodes) == 10 and len(edges) == 12
        assert nodes[1] == ("人参", "herb") or any(
            n[0] == "人参" and n[1] == "herb" for n in nodes.values()
        )

        stats = get_stats(db)
        assert stats["node_counts"]["formula"] == 2
        assert stats["node_counts"]["herb"] == 8
        assert stats["total_nodes"] == 10
        assert stats["total_links"] == 12

        res = get_similar_formulas(db, "四君子汤", top_k=1)
        assert res is not None
        assert res["results"][0]["name"] == "八珍汤"
        assert res["results"][0]["similarity"] == 0.5
    finally:
        db.close()
        clear_caches()


def test_compute_stats_ignores_dangling_edge():
    """悬空边（端点不在 nodes）不应 KeyError，度数只统计已存在节点"""
    labels = {1: ("人参", "herb"), 2: ("甘草", "herb")}
    edges = [(1, 2, "组成药方（君）"), (99, 1, "表现为")]  # 99 号节点不存在
    stats = compute_stats(_make_graph(labels, edges)[0], edges)
    degree_names = [d["name"] for d in stats["top_degree"]]
    assert degree_names == ["人参", "甘草"]
    assert stats["total_links"] == 2  # 关系数照常统计
