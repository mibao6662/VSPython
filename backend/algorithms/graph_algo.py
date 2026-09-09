# -*- coding: utf-8 -*-
"""知识图谱图算法 — 图谱统计 + 相似方剂推荐。

- 功能 1 图谱统计：节点数（按 label）、关系数（按 relation_type）、度中心度 Top-K。
- 功能 2 相似方剂推荐：方剂中药组成向量 → Jaccard 相似度 → Top-K。
- 纯本地、可解释，不依赖外部 API；数据来自 MySQL `kg_nodes`/`kg_links`。

「命中缓存」约定：
- 模块级 `_stats_cache`：图谱统计结果按需算一次。
- 模块级 `_formula_herb_cache`：方剂名 → 中药组成集合。
- `@lru_cache` 的 `_jaccard_frozen`：同一对集合的相似度只算一次。
"""

from functools import lru_cache
from typing import Iterable, Optional

from sqlalchemy.orm import Session

from models.knowledge import KgNode, KgLink

# 度中心度 Top 展示条数
DEGREE_TOP_N = 10

# 组成药方关系前缀（君/臣/佐/使 归并为同一类）
COMPOSITION_PREFIX = "组成药方"

# ── 模块级缓存 ──────────────────────────────────────────
_stats_cache: Optional[dict] = None
_formula_herb_cache: Optional[dict[str, frozenset[str]]] = None


def clear_caches() -> None:
    """清空模块级缓存（数据变更/测试隔离时调用）"""
    global _stats_cache, _formula_herb_cache
    _stats_cache = None
    _formula_herb_cache = None
    _jaccard_frozen.cache_clear()


# ═══════════════════════════════════════════════════════════
# 数据读取（DB → 轻量纯结构，供纯计算函数使用）
# ═══════════════════════════════════════════════════════════

def load_graph(db: Session) -> tuple[dict[int, tuple[str, str]], list[tuple[int, int, str]]]:
    """读取图谱为轻量结构，避免在纯计算层持有 ORM 对象。

    Returns:
        nodes: {节点id: (名称, label)}
        edges: [(source_id, target_id, relation_type)]
    """
    nodes = {n.id: (n.name, n.label) for n in db.query(KgNode).all()}
    edges = [
        (link.source_id, link.target_id, link.relation_type)
        for link in db.query(KgLink).all()
    ]
    return nodes, edges


# ═══════════════════════════════════════════════════════════
# 功能 1 — 图谱统计（纯计算，便于单测）
# ═══════════════════════════════════════════════════════════

def compute_stats(
    nodes: dict[int, tuple[str, str]],
    edges: list[tuple[int, int, str]],
    top_n: int = DEGREE_TOP_N,
) -> dict:
    """统计节点数（按 label）、关系数（按 relation_type）与度中心度 Top-N。

    Args:
        nodes: {节点id: (名称, label)}
        edges: [(source_id, target_id, relation_type)]
        top_n: 度中心度返回条数

    Returns:
        {
          "node_counts": {label: 数量},
          "relation_counts": {relation_type: 数量},
          "total_nodes": int,
          "total_links": int,
          "top_degree": [{"name", "label", "degree", "centrality"}]
        }
    """
    node_counts: dict[str, int] = {}
    for _nid, (_name, label) in nodes.items():
        node_counts[label] = node_counts.get(label, 0) + 1

    relation_counts: dict[str, int] = {}
    for _s, _t, rel in edges:
        relation_counts[rel] = relation_counts.get(rel, 0) + 1

    # 度中心度：无向度（出度 + 入度），归一化为 度数/(节点数-1)
    # 防御：悬空边（端点不在 nodes 中）不参与计数，避免 KeyError → 500
    degree: dict[int, int] = {}
    for src, tgt, _rel in edges:
        if src in nodes:
            degree[src] = degree.get(src, 0) + 1
        if tgt in nodes:
            degree[tgt] = degree.get(tgt, 0) + 1

    total_nodes = len(nodes)
    denominator = max(total_nodes - 1, 1)
    ranked = sorted(
        degree.items(),
        key=lambda kv: (-kv[1], nodes[kv[0]][0]),  # 度数降序，同名稳定
    )
    top_degree = [
        {
            "name": nodes[nid][0],
            "label": nodes[nid][1],
            "degree": d,
            "centrality": round(d / denominator, 4),
        }
        for nid, d in ranked[:top_n]
    ]

    return {
        "node_counts": node_counts,
        "relation_counts": relation_counts,
        "total_nodes": total_nodes,
        "total_links": len(edges),
        "top_degree": top_degree,
    }


def get_stats(db: Session) -> dict:
    """图谱统计（带模块级缓存）"""
    global _stats_cache
    if _stats_cache is None:
        nodes, edges = load_graph(db)
        _stats_cache = compute_stats(nodes, edges)
    return _stats_cache


# ═══════════════════════════════════════════════════════════
# 功能 2 — 相似方剂推荐（纯计算）
# ═══════════════════════════════════════════════════════════

def build_formula_herbs(
    nodes: dict[int, tuple[str, str]],
    edges: list[tuple[int, int, str]],
) -> dict[str, frozenset[str]]:
    """提取每个方剂的中药组成集合。

    组成关系方向：`source=herb → target=formula`，relation_type 以「组成药方」开头。
    只计入 source 为 herb、target 为 formula 的边；其它关系（表现为/对应方剂）不影响组成。

    Returns:
        {方剂名: frozenset(中药名集合)}；无 herb 组成的方剂不出现。
    """
    labels: dict[int, str] = {}
    names: dict[int, str] = {}
    for nid, (name, label) in nodes.items():
        labels[nid] = label
        names[nid] = name

    formula_ids = {i for i, lab in labels.items() if lab == "formula"}
    herb_ids = {i for i, lab in labels.items() if lab == "herb"}

    comps: dict[str, set[str]] = {}
    for src, tgt, rel in edges:
        if (
            tgt in formula_ids
            and src in herb_ids
            and rel.startswith(COMPOSITION_PREFIX)
        ):
            comps.setdefault(names[tgt], set()).add(names[src])

    return {name: frozenset(hs) for name, hs in comps.items()}


@lru_cache(maxsize=None)
def _jaccard_frozen(a: frozenset[str], b: frozenset[str]) -> float:
    """Jaccard 相似度：共同元素数 / 总元素数（lru_cache 复用已算对）"""
    if not a or not b:
        return 0.0
    # 两个非空集合的并集必 ≥ 1
    return round(len(a & b) / len(a | b), 4)


def jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    """公开 Jaccard 接口，内部走 lru_cache（frozenset 可哈希）"""
    return _jaccard_frozen(frozenset(a), frozenset(b))


def rank_similar(
    comps: dict[str, frozenset[str]],
    formula_name: str,
    top_k: int = 5,
) -> list[dict]:
    """对给定方剂返回最相似的 Top-K 方剂（不含自身、相似度 > 0）。

    Args:
        comps: 全部方剂的组成集合（build_formula_herbs 的返回）
        formula_name: 查询方剂名
        top_k: 返回条数

    Returns:
        [{"name", "similarity", "shared_herbs"}]，按 similarity 降序、同名稳定；
        方剂不存在或无组成数据时返回 []。
    """
    query = comps.get(formula_name)
    if not query:
        return []

    scored = []
    for name, herbs in comps.items():
        if name == formula_name:
            continue
        sim = _jaccard_frozen(query, herbs)
        if sim <= 0:
            continue
        scored.append(
            {
                "name": name,
                "similarity": sim,
                "shared_herbs": sorted(query & herbs),
            }
        )

    scored.sort(key=lambda x: (-x["similarity"], x["name"]))
    return scored[:top_k]


def _compositions(db: Session) -> dict[str, frozenset[str]]:
    """全量方剂-中药组成表（带模块级缓存）"""
    global _formula_herb_cache
    if _formula_herb_cache is None:
        nodes, edges = load_graph(db)
        _formula_herb_cache = build_formula_herbs(nodes, edges)
    return _formula_herb_cache


def get_similar_formulas(
    db: Session, formula_name: str, top_k: int = 5
) -> Optional[dict]:
    """相似方剂推荐（带缓存）。方剂不存在或无组成数据时返回 None。"""
    comps = _compositions(db)
    if formula_name not in comps:
        return None
    results = rank_similar(comps, formula_name, top_k)
    return {
        "formula": formula_name,
        "top_k": top_k,
        "results": results,
    }
