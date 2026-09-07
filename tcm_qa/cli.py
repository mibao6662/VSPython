# -*- coding: utf-8 -*-
"""CLI 显示工具 — 菜单、格式化输出、输入验证"""

import os
import sys
import time
from typing import List, Optional

from .models import Herb, Formula, Syndrome, Concept, Answer, Recommendation


# ─── ANSI 颜色支持 ─────────────────────────────────

def _supports_color() -> bool:
    """检测终端是否支持 ANSI 颜色。"""
    # Windows Terminal / ConPTY 环境
    if os.name == 'nt':
        if 'WT_SESSION' in os.environ:
            return True
        if os.environ.get('TERM_PROGRAM') == 'vscode':
            return True
        return False
    return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()


_COLORS = {
    'green': '\033[92m', 'yellow': '\033[93m', 'cyan': '\033[96m',
    'bold': '\033[1m', 'reset': '\033[0m', 'red': '\033[91m',
    'magenta': '\033[95m', 'blue': '\033[94m',
}


def color_text(text: str, code: str) -> str:
    """如果终端支持颜色，则包裹 ANSI 转义码。"""
    if _supports_color():
        return f"{_COLORS.get(code, '')}{text}{_COLORS['reset']}"
    return text


def cyan(text: str) -> str:
    return color_text(text, 'cyan')


def yellow(text: str) -> str:
    return color_text(text, 'yellow')


def green(text: str) -> str:
    return color_text(text, 'green')


def red(text: str) -> str:
    return color_text(text, 'red')


def bold(text: str) -> str:
    return color_text(text, 'bold')


# ─── 打印辅助函数 ──────────────────────────────────

def print_pause(text: str, delay: float = 0.01):
    """打印并短暂延迟，提升可读性。"""
    print(text)
    if delay > 0:
        time.sleep(delay)


def clear_screen():
    """清屏。"""
    os.system('cls' if os.name == 'nt' else 'clear')


# ─── 标题和分割 ─────────────────────────────────────

def print_header(title: str):
    """打印主标题。"""
    width = 54
    print()
    print(cyan("=" * width))
    print(cyan(f"{title:^{width - 4}}".center(width)))
    print(cyan("=" * width))
    print()


def print_section(title: str):
    """打印节标题。"""
    print()
    print(yellow("-" * 40))
    print(yellow(f"  {title}"))
    print(yellow("-" * 40))


def print_divider():
    """打印细分割线。"""
    print("-" * 50)


# ─── 菜单 ──────────────────────────────────────────

def show_main_menu() -> int:
    """显示主菜单，返回用户选择 (1-4)。"""
    print()
    print(bold("请选择功能："))
    print(f"  {cyan('1')}. 智能问答 — 查询草药、方剂、证型、中医概念")
    print(f"  {cyan('2')}. 方剂推荐 — 根据症状辨证并推荐方剂")
    print(f"  {cyan('3')}. 知识库概况")
    print(f"  {cyan('4')}. 退出系统")

    return _get_choice(1, 4)


def show_qa_menu() -> int:
    """显示问答子菜单。"""
    print()
    print(bold("输入您的中医药问题，或选择："))
    print(f"  {cyan('0')}. 返回主菜单")
    return _get_choice(0, 0)  # 0 only, but actual question input is free text


# ─── 输入验证 ──────────────────────────────────────

def get_user_input(prompt: str = "请输入：") -> str:
    """获取用户输入并去除首尾空白。"""
    try:
        text = input(f"\n{prompt} ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\n\n感谢使用，祝您健康！再见。")
        sys.exit(0)
    return text


def _get_choice(min_val: int, max_val: int) -> int:
    """获取用户数字选择并验证范围。"""
    while True:
        try:
            text = input(f"\n请选择 ({min_val}-{max_val})：").strip()
            if not text:
                continue
            choice = int(text)
            if min_val <= choice <= max_val:
                return choice
            print(f"请输入 {min_val} 到 {max_val} 之间的数字。")
        except ValueError:
            print("请输入有效的数字。")
        except (KeyboardInterrupt, EOFError):
            print("\n\n感谢使用，祝您健康！再见。")
            sys.exit(0)


def confirm(prompt: str = "确定吗？") -> bool:
    """询问 yes/no。"""
    while True:
        try:
            text = input(f"\n{prompt} (y/n)：").strip().lower()
            if text in ('y', 'yes', '是'):
                return True
            if text in ('n', 'no', '否'):
                return False
        except (KeyboardInterrupt, EOFError):
            print("\n")
            sys.exit(0)


# ─── 免责声明 ─────────────────────────────────────

def print_disclaimer():
    """打印医疗免责声明。"""
    print(yellow(
        "*** 免责声明：本系统仅供学习参考，所有内容不构成医疗建议。\n"
        "    具体用药请务必咨询执业中医师，切勿自行服药。 ***"
    ))
    print()


# ─── 格式化输出 ─────────────────────────────────────

def print_herb_info(herb: Herb):
    """格式化输出草药信息。"""
    print()
    print(green(f"【{herb.name}】（{herb.pinyin}）"))
    print(f"  分类：{herb.category}")
    print(f"  药性：{herb.nature}")
    print(f"  药味：{'、'.join(herb.taste)}")
    print(f"  归经：{'、'.join(herb.meridians)}")
    print(f"  功效：{'；'.join(herb.functions)}")
    print(f"  用量：{herb.dosage}")
    print(f"  禁忌：{'；'.join(herb.contraindications)}")
    print()
    print(f"  {herb.description}")
    print()


def print_formula_info(formula: Formula):
    """格式化输出方剂信息。"""
    print()
    print(green(f"【{formula.name}】（{formula.pinyin}）"))
    print(f"  分类：{formula.category}")
    print(f"  出处：{formula.source}")
    print(f"  功效：{'；'.join(formula.functions)}")
    print(f"  主治：{'、'.join(formula.indications)}")
    print(f"  适应症状：{'、'.join(formula.symptoms)}")
    print()
    print(f"  [药物组成]")
    for ing in formula.composition:
        print(f"    * {ing.herb_name} {ing.amount}（{ing.role}）")
    print()
    print(f"  [用法] {formula.usage}")
    print()
    print(f"  [方解] {formula.explanation}")
    print()


def print_syndrome_info(syndrome: Syndrome):
    """格式化输出证型信息。"""
    print()
    print(green(f"【{syndrome.name}】"))
    print(f"  分类：{syndrome.category}    治则：{syndrome.principle}")
    print(f"  舌象：{syndrome.tongue}")
    print(f"  脉象：{syndrome.pulse}")
    print(f"  主要症状：{'、'.join(syndrome.key_symptoms)}")
    print(f"  次要症状：{'、'.join(syndrome.secondary_symptoms)}")
    print(f"  相关方剂：{'、'.join(syndrome.related_formulas)}")
    print()
    print(f"  {syndrome.description}")
    print()


def print_concept_info(concept: Concept):
    """格式化输出中医概念。"""
    print()
    print(green(f"【{concept.name}】"))
    print(f"  分类：{concept.category}")
    print()
    print(f"  {concept.content}")
    print()


def print_answer(ans: Answer):
    """输出问答结果。"""
    print()
    if ans.confidence > 0.8:
        print(ans.content)
    elif ans.confidence > 0.3:
        print(yellow(ans.content))
    else:
        print(ans.content)
    print()


def print_recommendation(rec: Recommendation):
    """输出方剂推荐结果。"""
    print()
    print(rec.explanation)
    print()


def print_kb_summary(kb):
    """打印知识库概况。"""
    print()
    print(bold("知识库概况"))
    print(f"  草药：{len(kb.herbs)} 种")
    print(f"  方剂：{len(kb.formulas)} 首")
    print(f"  证型：{len(kb.syndromes)} 种")
    print(f"  概念：{len(kb.concepts)} 条")
    print(f"  症状映射：{len(kb.symptom_map)} 条")
    print()

    print(bold("草药分类"))
    cats = {}
    for h in kb.herbs:
        cats.setdefault(h.category, []).append(h.name)
    for cat, herbs in sorted(cats.items()):
        print(f"  [{cat}] {'、'.join(herbs)}")
    print()

    print(bold("方剂分类"))
    cats2 = {}
    for f in kb.formulas:
        cats2.setdefault(f.category, []).append(f.name)
    for cat, formulas in sorted(cats2.items()):
        print(f"  [{cat}] {'、'.join(formulas)}")
    print()

    print(bold("证型列表"))
    for s in kb.syndromes:
        print(f"  [{s.category}] {s.name} — {s.principle}")
    print()


def print_help():
    """打印使用帮助。"""
    print()
    print(bold("=== 使用帮助 ==="))
    print()
    print("[智能问答] 可以这样提问：")
    print("  - 人参有什么功效？")
    print("  - 四君子汤由哪些药组成？")
    print("  - 什么是阴阳？")
    print("  - 脾胃气虚证有什么表现？")
    print("  - 黄连的用法和禁忌？")
    print()
    print("[方剂推荐] 请描述您的症状（用逗号分隔）：")
    print("  - 食欲不振，倦怠乏力，腹胀便溏")
    print("  - 头晕眼花，心悸失眠，面色苍白")
    print("  - 胸胁胀痛，情绪抑郁，善太息")
    print()
    print("[提示]")
    print("  - 在问答模式输入 '帮助' 查看此帮助")
    print("  - 输入 '列表' 查看所有可查询的实体")
    print("  - 输入 '返回' 回到主菜单")
    print("  - 输入 '退出' 直接退出程序")
    print()


def print_entity_list(kb):
    """打印知识库中所有实体名称。"""
    print()
    print(bold("=== 可查询实体列表 ==="))
    print()
    print(f"[草药] ({len(kb.herbs)} 种)")
    for h in kb.herbs:
        print(f"  {h.name}（{h.pinyin}）— {h.category}")
    print()
    print(f"[方剂] ({len(kb.formulas)} 首)")
    for f in kb.formulas:
        print(f"  {f.name}（{f.pinyin}）— {f.category}")
    print()
    print(f"[证型] ({len(kb.syndromes)} 种)")
    for s in kb.syndromes:
        print(f"  {s.name} — {s.principle}")
    print()
    print(f"[理论概念] ({len(kb.concepts)} 条)")
    for c in kb.concepts:
        print(f"  {c.name} — {c.category}")
    print()
