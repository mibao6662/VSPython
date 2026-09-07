# -*- coding: utf-8 -*-
"""文本处理工具函数"""

import re
from typing import List, Tuple, Set, Optional
from difflib import SequenceMatcher


def normalize_text(text: str) -> str:
    """规范化中文文本：去除多余空白、统一标点符号"""
    text = text.strip()
    # 统一中文和英文标点
    text = text.replace("，", ",").replace("。", ".").replace("？", "?")
    text = text.replace("！", "!").replace("；", ";").replace("：", ":")
    return text


def fuzzy_match(query: str, candidates: List[str], threshold: float = 0.6) -> List[Tuple[str, float]]:
    """使用 difflib.SequenceMatcher 进行模糊匹配。

    Args:
        query: 查询字符串
        candidates: 候选字符串列表
        threshold: 相似度阈值 (0.0-1.0)

    Returns:
        [(候选字符串, 相似度得分), ...], 按得分降序排列
    """
    results = []
    for candidate in candidates:
        score = SequenceMatcher(None, query, candidate).ratio()
        if score >= threshold:
            results.append((candidate, score))
    return sorted(results, key=lambda x: x[1], reverse=True)


def fuzzy_find_best(query: str, candidates: List[str], threshold: float = 0.6) -> Optional[Tuple[str, float]]:
    """模糊匹配并返回最佳结果"""
    matches = fuzzy_match(query, candidates, threshold)
    return matches[0] if matches else None


def extract_chinese_keywords(text: str, keywords: Set[str]) -> List[str]:
    """贪心最长匹配算法提取中文关键词。

    由于中文没有空格分隔词语，需要用词典匹配方法分词。
    算法：从每个位置开始，尝试匹配最长的已知关键词。

    Args:
        text: 待分析文本
        keywords: 已知关键词集合

    Returns:
        提取到的关键词列表（按出现顺序，已去重）
    """
    found = []
    sorted_keywords = sorted(keywords, key=len, reverse=True)
    i = 0
    while i < len(text):
        matched = False
        for kw in sorted_keywords:
            if text[i:i + len(kw)] == kw:
                found.append(kw)
                i += len(kw)
                matched = True
                break
        if not matched:
            i += 1
    # 去重保留顺序
    seen = set()
    return [w for w in found if not (w in seen or seen.add(w))]


def parse_symptom_input(user_input: str) -> List[str]:
    """解析用户输入的症状描述，分割为单个症状。

    支持的分隔符：中文逗号、英文逗号、顿号、分号、换行
    同时处理"和"、"与"、"、"等连接词
    """
    # 统一换行
    text = user_input.replace("\r\n", "\n").replace("\r", "\n")
    # 用多种分隔符切割
    parts = re.split(r'[，,、；;。.\n]+', text)
    # 进一步处理 "和" "与" 连接的短语
    symptoms = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # 如果包含"和"或"与"，可能连接了两个症状
        sub_parts = re.split(r'[和与]', part)
        for sp in sub_parts:
            sp = sp.strip()
            if sp and len(sp) >= 2:  # 至少两个字符才算症状
                symptoms.append(sp)
    return symptoms


def compute_symptom_coverage(user_symptoms: List[str], formula_symptoms: List[str],
                             threshold: float = 0.5) -> float:
    """计算用户症状对方剂/证型症状的覆盖率。

    Args:
        user_symptoms: 用户输入的症状列表
        formula_symptoms: 方剂或证型的症状列表
        threshold: 模糊匹配阈值

    Returns:
        覆盖率 (0.0-1.0)
    """
    if not formula_symptoms:
        return 0.0
    matched = 0
    for fs in formula_symptoms:
        # 检查是否有用户症状能匹配
        for us in user_symptoms:
            if us == fs or SequenceMatcher(None, us, fs).ratio() >= threshold:
                matched += 1
                break
    return matched / len(formula_symptoms)
