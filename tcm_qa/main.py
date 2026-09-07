# -*- coding: utf-8 -*-
"""中医药智能问答和方剂推荐系统 — 主入口"""

import sys
from typing import Optional

from .knowledge_base import KnowledgeBase
from .qa_engine import QAEngine
from .recommendation import RecommendationEngine
from . import cli


def main():
    """主入口函数。"""
    # 加载知识库
    try:
        kb = KnowledgeBase()
    except FileNotFoundError as e:
        print(f"错误：无法加载知识库数据文件。\n{e}")
        print("请确保 data/ 目录与程序在同一路径下。")
        sys.exit(1)
    except Exception as e:
        print(f"错误：加载知识库时发生异常。\n{e}")
        sys.exit(1)

    # 初始化引擎
    qa = QAEngine(kb)
    rec = RecommendationEngine(kb)

    # 主循环
    cli.print_header("中医药智能问答和方剂推荐系统")
    cli.print_disclaimer()

    while True:
        choice = cli.show_main_menu()

        if choice == 1:
            _qa_loop(qa, kb)
        elif choice == 2:
            _recommendation_loop(rec)
        elif choice == 3:
            cli.print_kb_summary(kb)
            cli.get_user_input("按 Enter 返回主菜单...")
        elif choice == 4:
            print("\n感谢使用中医药智能问答和方剂推荐系统！")
            print("祝您身体健康！再见。\n")
            break


# ─── 问答子循环 ──────────────────────────────────────

def _qa_loop(qa: QAEngine, kb: KnowledgeBase):
    """交互式问答循环。"""
    cli.print_header("智能问答")
    print("输入您的中医药问题，输入 '帮助' 查看用法，输入 '返回' 回到主菜单。")
    print("示例：人参有什么功效？ | 四君子汤的组成？ | 什么是阴阳？")

    while True:
        question = cli.get_user_input("请输入问题：")

        if not question:
            continue

        # 特殊命令
        cmd = question.strip().lower()
        if cmd in ('返回', 'back', 'b'):
            break
        if cmd in ('退出', 'exit', 'quit', 'q'):
            print("\n感谢使用，再见！\n")
            sys.exit(0)
        if cmd in ('帮助', 'help', 'h', '?'):
            cli.print_help()
            continue
        if cmd in ('列表', 'list', 'l'):
            cli.print_entity_list(kb)
            continue

        # 正常问答
        ans = qa.ask(question)
        cli.print_answer(ans)


# ─── 推荐子循环 ──────────────────────────────────────

def _recommendation_loop(rec: RecommendationEngine):
    """交互式方剂推荐循环。"""
    cli.print_header("方剂推荐")
    print("请描述您的症状，多个症状之间用逗号、顿号或空格分隔。")
    print("示例：食欲不振，倦怠乏力，大便稀溏，面色萎黄")
    print("输入 '返回' 回到主菜单。")

    while True:
        symptoms = cli.get_user_input("请输入症状：")

        if not symptoms:
            continue

        # 特殊命令
        cmd = symptoms.strip().lower()
        if cmd in ('返回', 'back', 'b'):
            break
        if cmd in ('退出', 'exit', 'quit', 'q'):
            print("\n感谢使用，再见！\n")
            sys.exit(0)
        if cmd in ('帮助', 'help', 'h', '?'):
            print()
            print("请用通俗的语言描述您的主要不适症状。")
            print("可以包括：全身症状、头面部症状、消化系统、呼吸系统、")
            print("          情志状态、寒热感觉、出汗情况等。")
            print("如有舌象和脉象信息也可以一并提供。")
            print()
            continue

        # 执行推荐
        print("\n正在分析您的症状...")
        result = rec.recommend(symptoms)
        cli.print_recommendation(result)

        # 询问是否继续
        if not cli.confirm("是否继续分析其他症状？"):
            break


if __name__ == "__main__":
    main()
