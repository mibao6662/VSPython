# -*- coding: utf-8 -*-
"""生成中医药智能问诊与学习平台 答辩PPT

架构基线：本地为主、AI 为辅（本地规则引擎推理，大模型只做自然语言表达）。
所有数字均与当前代码实现一致，请勿夸大。
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ── 主题色 ──────────────────────────────────────────
TCM_RED    = RGBColor(0xC4, 0x3D, 0x3D)
TCM_BROWN  = RGBColor(0x3C, 0x24, 0x15)
TCM_LIGHT  = RGBColor(0x8B, 0x73, 0x55)
TCM_GOLD   = RGBColor(0xB8, 0x86, 0x0B)
TCM_BG     = RGBColor(0xF5, 0xF0, 0xE8)
TCM_CARD   = RGBColor(0xFA, 0xF7, 0xF0)
TCM_GREEN  = RGBColor(0x5A, 0x7A, 0x5A)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
BLACK      = RGBColor(0x33, 0x33, 0x33)

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
W = prs.slide_width
H = prs.slide_height
TOTAL = 17

# ── 辅助函数 ─────────────────────────────────────────
def add_bg(slide, color=TCM_BG):
    bg = slide.background; fill = bg.fill; fill.solid(); fill.fore_color.rgb = color

def add_rect(slide, left, top, width, height, color, alpha=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid(); shape.fill.fore_color.rgb = color; shape.line.fill.background()
    return shape

def add_text_box(slide, left, top, width, height, text, font_size=18, color=TCM_BROWN, bold=False, align=PP_ALIGN.LEFT, font_name='Microsoft YaHei'):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = text; p.font.size = Pt(font_size)
    p.font.color.rgb = color; p.font.bold = bold; p.font.name = font_name; p.alignment = align
    return txBox

def add_multi_text(slide, left, top, width, height, lines, default_size=16, default_color=TCM_BROWN):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame; tf.word_wrap = True
    for i, item in enumerate(lines):
        if isinstance(item, str): text, size, color, bold = item, default_size, default_color, False
        else: text = item[0]; size = item[1] if len(item)>1 else default_size; color = item[2] if len(item)>2 else default_color; bold = item[3] if len(item)>3 else False
        p = tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text = text; p.font.size = Pt(size); p.font.color.rgb = color; p.font.bold = bold; p.font.name = 'Microsoft YaHei'; p.space_after = Pt(6)
    return txBox

def add_table(slide, left, top, width, height, rows, cols, data, col_widths=None):
    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = data[r][c] if r<len(data) and c<len(data[r]) else ''
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(13); paragraph.font.name = 'Microsoft YaHei'; paragraph.font.color.rgb = TCM_BROWN
                if r==0: paragraph.font.bold = True; paragraph.font.color.rgb = WHITE; paragraph.font.size = Pt(14)
            if r==0: cell.fill.solid(); cell.fill.fore_color.rgb = TCM_RED
            else: cell.fill.solid(); cell.fill.fore_color.rgb = TCM_CARD
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    if col_widths:
        for i, w in enumerate(col_widths): table.columns[i].width = w
    return table_shape

def add_page_number(slide, num):
    add_text_box(slide, Inches(12), Inches(7.0), Inches(1.2), Inches(0.4), f'{num}/{TOTAL}', font_size=10, color=TCM_LIGHT, align=PP_ALIGN.RIGHT)

def add_bottom_bar(slide):
    add_rect(slide, Inches(0), Inches(7.2), W, Inches(0.3), TCM_RED)

def add_title_bar(slide, title, subtitle=None):
    add_rect(slide, Inches(0), Inches(0), W, Inches(1.1), TCM_BROWN)
    add_text_box(slide, Inches(0.8), Inches(0.15), Inches(10), Inches(0.7), title, font_size=30, color=WHITE, bold=True)
    if subtitle: add_text_box(slide, Inches(0.8), Inches(0.75), Inches(10), Inches(0.35), subtitle, font_size=14, color=TCM_GOLD)

def new_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide); add_bottom_bar(slide)
    return slide

def add_card(slide, left, top, width, height, title, lines, title_color=TCM_RED):
    """卡片：标题 + 若干行正文"""
    add_rect(slide, left, top, width, height, TCM_CARD)
    add_rect(slide, left, top, Inches(0.06), height, title_color)
    add_text_box(slide, left + Inches(0.25), top + Inches(0.15), width - Inches(0.4), Inches(0.4),
                 title, font_size=17, color=TCM_BROWN, bold=True)
    add_multi_text(slide, left + Inches(0.25), top + Inches(0.62), width - Inches(0.4), height - Inches(0.75),
                   lines, default_size=13, default_color=TCM_BROWN)


# ═══════════════════════════════════════════════
# PAGE 1: 封面
# ═══════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, TCM_BROWN)
add_rect(slide, Inches(2), Inches(1.8), Inches(9.333), Inches(0.04), TCM_GOLD)
add_rect(slide, Inches(2), Inches(5.5), Inches(9.333), Inches(0.04), TCM_GOLD)
add_text_box(slide, Inches(2), Inches(2.1), Inches(9.3), Inches(1.2), '中医药智能问诊与学习平台', font_size=42, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(3.35), Inches(9.3), Inches(0.6), '本地算法推理  ·  大模型只做表达', font_size=22, color=TCM_GOLD, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(4.2), Inches(9.3), Inches(0.8), '辨证论治  ·  智能问诊  ·  知识图谱  ·  草药识别  ·  学习中心', font_size=17, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(5.8), Inches(9.3), Inches(0.8), '答辩人：XXX    指导教师：XXX', font_size=16, color=TCM_LIGHT, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
# PAGE 2: 项目分工与开发流程
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '项目分工与开发流程', 'Project Division & Workflow')
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.6), Inches(5.4), '项目分工', [
    ('■ 独立完成，无团队分工', 15, TCM_BROWN, True),
    ('', 6, TCM_BROWN),
    ('• 需求分析与系统架构设计', 13, TCM_BROWN),
    ('• 后端：数据库设计、算法实现、API 开发', 13, TCM_BROWN),
    ('• 前端：页面开发、可视化、交互实现', 13, TCM_BROWN),
    ('• 测试：单元测试、接口验收、缺陷修复', 13, TCM_BROWN),
    ('• 文档：设计规格、测试报告、论文与答辩材料', 13, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 全程按「设计 → 实现 → 审查 → 修复」推进', 14, TCM_RED, True),
])

add_card(slide, Inches(6.9), Inches(1.4), Inches(5.6), Inches(5.4), '开发流程', [
    ('1. 需求分析与架构设计', 14, TCM_BROWN, True),
    ('    确定「本地为主、AI 为辅」的技术路线', 12, TCM_LIGHT),
    ('2. 数据层与算法层', 14, TCM_BROWN, True),
    ('    数据库设计、规则表辨证引擎、图算法', 12, TCM_LIGHT),
    ('3. 接口层与前端', 14, TCM_BROWN, True),
    ('    19 个 RESTful 接口、7 个页面', 12, TCM_LIGHT),
    ('4. 联调与测试', 14, TCM_BROWN, True),
    ('    58 项单元测试、接口验收、缺陷修复', 12, TCM_LIGHT),
    ('5. 文档与答辩准备', 14, TCM_BROWN, True),
    ('    论文、测试报告、部署文档、答辩材料', 12, TCM_LIGHT),
], title_color=TCM_GOLD)
add_page_number(slide, 2)


# ═══════════════════════════════════════════════
# PAGE 3: 系统总体架构 ★ 核心基调
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '系统总体架构', 'System Architecture — 本地为主，AI 为辅')

# 三层结构
add_rect(slide, Inches(0.8), Inches(1.35), Inches(7.6), Inches(1.25), TCM_CARD)
add_text_box(slide, Inches(1.0), Inches(1.45), Inches(7.2), Inches(0.35), '表现层  ·  React 19 + TypeScript + Tailwind + ECharts', font_size=15, color=TCM_BROWN, bold=True)
add_text_box(slide, Inches(1.0), Inches(1.85), Inches(7.2), Inches(0.6), '问诊  ·  辨证论治  ·  知识图谱  ·  草药识别  ·  学习中心  ·  数据大屏', font_size=12, color=TCM_LIGHT)

add_rect(slide, Inches(0.8), Inches(2.75), Inches(7.6), Inches(1.9), TCM_CARD)
add_text_box(slide, Inches(1.0), Inches(2.85), Inches(7.2), Inches(0.35), '应用层  ·  Python 3.13 + FastAPI', font_size=15, color=TCM_BROWN, bold=True)
add_multi_text(slide, Inches(1.0), Inches(3.25), Inches(7.2), Inches(1.3), [
    ('路由层 routers/   接口定义、鉴权、参数校验', 12, TCM_BROWN),
    ('算法层 algorithms/  ★ 辨证引擎、图算法（纯本地，不依赖网络）', 12, TCM_RED, True),
    ('模型层 models/     SQLAlchemy ORM，8 张业务表', 12, TCM_BROWN),
])

add_rect(slide, Inches(0.8), Inches(4.8), Inches(7.6), Inches(1.0), TCM_CARD)
add_text_box(slide, Inches(1.0), Inches(4.9), Inches(7.2), Inches(0.35), '数据层', font_size=15, color=TCM_BROWN, bold=True)
add_text_box(slide, Inches(1.0), Inches(5.3), Inches(7.2), Inches(0.4), 'MySQL 8.4（8 张表）        外部服务：DeepSeek API（仅表达与兜底）', font_size=12, color=TCM_LIGHT)

# 右侧核心原则
add_rect(slide, Inches(8.7), Inches(1.35), Inches(3.8), Inches(4.45), TCM_RED)
add_text_box(slide, Inches(8.95), Inches(1.55), Inches(3.4), Inches(0.5), '核心设计原则', font_size=18, color=WHITE, bold=True)
add_multi_text(slide, Inches(8.95), Inches(2.15), Inches(3.4), Inches(3.5), [
    ('本地推理', 16, TCM_GOLD, True),
    ('辨证、图算法、图像识别', 12, WHITE),
    ('全部由本地算法完成', 12, WHITE),
    ('', 8, WHITE),
    ('AI 只做表达', 16, TCM_GOLD, True),
    ('大模型负责语言翻译与组织', 12, WHITE),
    ('不参与任何诊断推理', 12, WHITE),
    ('', 8, WHITE),
    ('由此得到', 16, TCM_GOLD, True),
    ('✓ 可解释：结论可追溯到规则', 12, WHITE),
    ('✓ 可离线：断网仍可用', 12, WHITE),
], default_size=12)
add_page_number(slide, 3)


# ═══════════════════════════════════════════════
# PAGE 4: 技术栈
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '技术栈一览', 'Technology Stack')
add_table(slide, Inches(0.8), Inches(1.5), Inches(11.7), Inches(4.6), 6, 3, [
    ['层次', '技术选型', '选型理由'],
    ['前端', 'React 19 + TypeScript 6 + Vite 8', '组件化开发；静态类型检查在编译期发现错误'],
    ['样式/可视化', 'Tailwind CSS 4 + ECharts 6', '中式视觉主题；ECharts 原生支持力导向图'],
    ['后端', 'Python 3.13 + FastAPI + SQLAlchemy 2.0', '异步高性能；自动生成 API 文档；ORM 屏蔽数据库差异'],
    ['数据库', 'MySQL 8.4（utf8mb4）', '并发写入与远程部署优于 SQLite；中文友好'],
    ['AI / 算法', 'DeepSeek flash + flash-vision-exp；PyTorch MobileNetV3', '对话模型与视觉模型分离配置；轻量 CNN 可 CPU 推理'],
], col_widths=[Inches(1.9), Inches(4.6), Inches(5.2)])
add_page_number(slide, 4)


# ═══════════════════════════════════════════════
# PAGE 5: 五大功能模块总览
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '五大功能模块', 'Functional Modules')
mods = [
    ('本地辨证引擎', '规则表驱动的症状→证型推理\n纯本地、可解释、可离线', TCM_RED),
    ('AI 模拟问诊', '多轮望闻问切对话\n结论由本地引擎产出，AI 只表达', TCM_GOLD),
    ('知识图谱', '症状-证型-方剂-中药关系网络\n含图谱统计与相似方剂推荐', TCM_GREEN),
    ('草药识别', '本地 CNN + 置信度门控\n视觉大模型兜底', TCM_LIGHT),
    ('学习中心 · 数据大屏', '收藏 / 学习轨迹 / 个人统计\n平台数据可视化', TCM_RED),
]
for i, (name, desc, color) in enumerate(mods):
    left = Inches(0.8 + (i % 3) * 4.0)
    top = Inches(1.5 + (i // 3) * 2.6)
    add_rect(slide, left, top, Inches(3.7), Inches(2.2), TCM_CARD)
    add_rect(slide, left, top, Inches(3.7), Inches(0.08), color)
    add_text_box(slide, left + Inches(0.3), top + Inches(0.3), Inches(3.2), Inches(0.5), name, font_size=18, color=TCM_BROWN, bold=True)
    add_text_box(slide, left + Inches(0.3), top + Inches(0.95), Inches(3.2), Inches(1.0), desc, font_size=12, color=TCM_LIGHT)
add_text_box(slide, Inches(0.8), Inches(6.4), Inches(11.7), Inches(0.5),
             '其中「本地辨证引擎」是整个系统的算法核心——它同时服务于独立辨证页与 AI 问诊模块。', font_size=13, color=TCM_RED, bold=True)
add_page_number(slide, 5)


# ═══════════════════════════════════════════════
# PAGE 6: 本地辨证引擎 ★ 算法
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '本地辨证引擎', 'Rule-based Syndrome Differentiation Engine ★'),
add_card(slide, Inches(0.8), Inches(1.4), Inches(6.2), Inches(2.5), '数据规模', [
    ('• 11 条辨证规则，对应 11 个证型', 13, TCM_BROWN),
    ('• 规则共含 70 条特征条目，去重后导出', 13, TCM_BROWN),
    ('  60 项标准症状词表（供症状抽取约束）', 13, TCM_RED, True),
    ('• 用于示例：风寒表实证 = 恶寒重 / 发热轻 / 无汗 /', 12, TCM_LIGHT),
    ('  头身疼痛 / 鼻塞流涕 / 舌苔薄白 / 脉浮紧（7 条特征）', 12, TCM_LIGHT),
])
add_card(slide, Inches(7.3), Inches(1.4), Inches(5.2), Inches(2.5), '算法', [
    ('命中症状集合 M = 输入症状 ∩ 规则特征', 13, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('置信度 conf = |M| / |规则特征总数|', 14, TCM_RED, True),
    ('', 6, TCM_BROWN),
    ('按置信度降序输出，附带命中症状、', 13, TCM_BROWN),
    ('推荐方剂与常用中药。', 13, TCM_BROWN),
], title_color=TCM_GOLD)
add_card(slide, Inches(0.8), Inches(4.15), Inches(11.7), Inches(2.5), '设计取舍：为什么用规则表而不是机器学习？', [
    ('■ 教学场景对「可解释性」的要求远高于对精度的要求 —— 学生需要知道「为什么是这个证型」，而不是「模型觉得是」。', 13, TCM_BROWN),
    ('■ 规则表匹配的每条结论都能追溯：哪几个症状命中了哪条规则、置信度怎么算出来的。', 13, TCM_BROWN),
    ('■ 纯本地实现，不依赖网络与大模型，断网可用——这是「本地为主」架构的基础。', 13, TCM_BROWN),
    ('■ 扩展点：规则表已定义 weight 权重字段，当前采用等权匹配；后续可实现加权评分以提升准确度。', 12, TCM_LIGHT),
], title_color=TCM_GREEN)
add_page_number(slide, 6)


# ═══════════════════════════════════════════════
# PAGE 7: AI 问诊三段式流程 ★ 核心
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, 'AI 问诊：三段式流程', 'LLM extracts  →  Local engine reasons  →  LLM expresses ★')
stages = [
    ('① 抽取', '为什么是 LLM？', ['患者说「怕冷、不出汗」', '需映射为标准术语', '「恶寒重、无汗」', '', '★ 本质是翻译，不是推理', '★ 输出硬约束在 60 词表内'], TCM_LIGHT),
    ('② 推理', '为什么在本地？', ['规则引擎做证型匹配', '计算置信度', '选择推荐方剂', '', '★ 诊断判定权在算法', '★ 可解释、可离线'], TCM_RED),
    ('③ 表达', '为什么又回到 LLM？', ['把本地结论写入系统提示词', '并明确禁止模型自行诊断', '模型组织成自然语言报告', '', '★ 只做语言组织', '★ 结论完全来自 ②'], TCM_GOLD),
]
for i, (title, sub, lines, color) in enumerate(stages):
    left = Inches(0.8 + i * 4.0)
    add_rect(slide, left, Inches(1.4), Inches(3.7), Inches(3.5), TCM_CARD)
    add_rect(slide, left, Inches(1.4), Inches(3.7), Inches(0.6), color)
    add_text_box(slide, left + Inches(0.25), Inches(1.5), Inches(3.2), Inches(0.4), title, font_size=18, color=WHITE, bold=True)
    add_text_box(slide, left + Inches(0.25), Inches(2.1), Inches(3.2), Inches(0.35), sub, font_size=13, color=color, bold=True)
    add_multi_text(slide, left + Inches(0.25), Inches(2.55), Inches(3.2), Inches(2.2), [(t, 12, TCM_BROWN) for t in lines])
add_rect(slide, Inches(0.8), Inches(5.15), Inches(11.7), Inches(1.5), TCM_CARD)
add_text_box(slide, Inches(1.05), Inches(5.3), Inches(11.2), Inches(0.35), 'SSE 事件顺序：syndrome  →  content …  →  done', font_size=15, color=TCM_RED, bold=True)
add_multi_text(slide, Inches(1.05), Inches(5.72), Inches(11.2), Inches(0.85), [
    ('抽取必须串行前置：本地结论要写进本轮提示词，模型才可能依据它表达，因此不能与内容流并发。', 12, TCM_BROWN),
    ('前端侧栏在回答正文出现之前就先更新 —— 这个先后顺序本身就是「本地为主」的直观证据。', 12, TCM_BROWN),
])
add_page_number(slide, 7)


# ═══════════════════════════════════════════════
# PAGE 8: 问诊效果实证 ★
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '问诊效果实证', 'Evidence: the local engine reasons, the model expresses ★')
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), '多轮问诊过程（真实运行记录）', [
    ('患者输入（口语）', 13, TCM_RED, True),
    ('「怕冷得厉害，一点汗都不出，', 12, TCM_BROWN),
    ('  浑身骨头疼，还鼻塞流鼻涕」', 12, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('① 抽取为标准症状', 13, TCM_RED, True),
    ('恶寒重 / 无汗 / 头身疼痛 / 鼻塞流涕', 12, TCM_BROWN),
    ('  全部命中 60 词表，无词表外标签', 11, TCM_LIGHT),
    ('', 6, TCM_BROWN),
    ('② 本地引擎判定（随症状累积推进）', 13, TCM_RED, True),
    ('第1轮  风寒表实证  置信度 0.57', 12, TCM_BROWN),
    ('第2轮  ＋口不渴、苔薄白 → 0.71', 12, TCM_BROWN),
    ('第3轮  ＋脉浮紧 → 0.86', 12, TCM_BROWN),
    ('推荐方剂：麻黄汤', 13, TCM_GREEN, True),
])
add_card(slide, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.2), '结论来源的对照验证', [
    ('③ 报告中的【经典推荐方剂】', 13, TCM_RED, True),
    ('= 麻黄汤（麻黄/桂枝/杏仁/炙甘草）', 13, TCM_GREEN, True),
    ('与本地引擎的中药列表完全一致', 12, TCM_LIGHT),
    ('', 10, TCM_BROWN),
    ('★ 关键对照', 15, TCM_RED, True),
    ('本地排序第二（置信度 0.17）、但', 13, TCM_BROWN),
    ('未被本地引擎选中的「桂枝汤」', 13, TCM_BROWN),
    ('在报告中完全没有出现。', 13, TCM_BROWN),
    ('', 10, TCM_BROWN),
    ('若模型仍在自行诊断，报告中不必然', 13, TCM_BROWN),
    ('出现这一对照。因此该结果支持判定：', 13, TCM_BROWN),
    ('报告的临床结论由本地引擎产出，', 13, TCM_RED, True),
    ('模型仅负责表达。', 13, TCM_RED, True),
], title_color=TCM_GOLD)
add_page_number(slide, 8)


# ═══════════════════════════════════════════════
# PAGE 9: 草药识别与置信度门控
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '草药识别：置信度门控', 'Herb Recognition with Confidence Gating')
add_card(slide, Inches(0.8), Inches(1.4), Inches(6.2), Inches(2.6), '识别流程（多级兜底）', [
    ('① 用户手动指定药名', 13, TCM_BROWN),
    ('② 本地 CNN 模型识别 —— 置信度 ≥ 0.85 才采纳', 13, TCM_RED, True),
    ('③ 图像感知哈希缓存匹配（同一张图秒返回）', 13, TCM_BROWN),
    ('④ 视觉大模型兜底识别', 13, TCM_BROWN),
    ('⑤ 全部失败 → 提示手动输入', 13, TCM_BROWN),
])
add_card(slide, Inches(7.3), Inches(1.4), Inches(5.2), Inches(2.6), '遇到的问题与解法', [
    ('■ 问题：合成数据训练的模型，在真实', 13, TCM_BROWN),
    ('  照片上会「高置信度地判错」—— 实测', 13, TCM_BROWN),
    ('  4 张真图置信度均 > 0.88 但全部判错。', 13, TCM_BROWN),
    ('■ 解法一：置信度门控 —— 宁可说', 13, TCM_RED, True),
    ('  「不确定」，不给自信的错误答案。', 13, TCM_RED, True),
    ('■ 解法二：用真实照片做热身微调。', 13, TCM_BROWN),
], title_color=TCM_GOLD)
add_card(slide, Inches(0.8), Inches(4.25), Inches(11.7), Inches(2.4), '当前能力边界（如实说明）', [
    ('■ 演示用 4 类（人参、当归、甘草、黄连）：用真实照片微调后置信度 0.93～1.00，识别全部正确。', 13, TCM_GREEN),
    ('■ 更广的类别：本地模型尚不可靠，由置信度门控拦截后转视觉大模型兜底。', 13, TCM_BROWN),
    ('■ 覆盖 20 类以上的真实数据集完整重训仍在进行中 —— 这是下一步工作，不在本次成果中夸大。', 13, TCM_RED),
    ('■ 附带修复：视觉模型返回的「无法识别」等拒语曾被当作药名写库，已加拒语黑名单过滤。', 12, TCM_LIGHT),
], title_color=TCM_RED)
add_page_number(slide, 9)


# ═══════════════════════════════════════════════
# PAGE 10: 知识图谱与图算法 ★
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '知识图谱与图算法', 'Knowledge Graph & Graph Algorithms ★')
add_card(slide, Inches(0.8), Inches(1.4), Inches(4.0), Inches(2.5), '图谱构建', [
    ('• 数据源：4 个 JSON 数据集', 12, TCM_BROWN),
    ('  （中药/方剂/证型/症状映射）', 11, TCM_LIGHT),
    ('• seed_kg.py 一键构建，非手工录入', 12, TCM_BROWN),
    ('• 规模：122 节点 / 175 关系', 13, TCM_GREEN, True),
    ('  中药43 / 方剂14 / 证型11 / 症状54', 11, TCM_LIGHT),
])
add_card(slide, Inches(5.0), Inches(1.4), Inches(3.5), Inches(2.5), '算法一：图谱统计', [
    ('• 节点/关系按类型计数', 12, TCM_BROWN),
    ('• 度中心度 Top-K', 12, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('C = 度数 / (节点数−1)', 12, TCM_RED, True),
    ('', 6, TCM_BROWN),
    ('用于识别核心实体', 11, TCM_LIGHT),
], title_color=TCM_GREEN)
add_card(slide, Inches(8.7), Inches(1.4), Inches(3.8), Inches(2.5), '算法二：相似方剂推荐', [
    ('方剂 → 组成中药集合', 12, TCM_BROWN),
    ('', 4, TCM_BROWN),
    ('J = |A∩B| / |A∪B|', 13, TCM_RED, True),
    ('', 4, TCM_BROWN),
    ('按相似度返回 Top-K', 12, TCM_BROWN),
    ('三级缓存：组成表 / lru_cache', 11, TCM_LIGHT),
], title_color=TCM_GOLD)
add_card(slide, Inches(0.8), Inches(4.15), Inches(11.7), Inches(2.5), '实测结果与领域验证', [
    ('■ 六味地黄丸 → 金匮肾气丸 0.75（最高）；八珍汤 0.17；二陈汤 0.11', 13, TCM_BROWN),
    ('   验证：金匮肾气丸即六味地黄丸加桂枝、附子 —— 相似度最高符合中医常识。', 12, TCM_GREEN),
    ('■ 四君子汤 → 八珍汤 0.50（八珍汤为四君子汤与四物汤合方，含其全部四味药）', 13, TCM_BROWN),
    ('■ 桑菊饮 → 银翘散 0.25（同属辛凉解表剂，共有连翘、薄荷、甘草）', 13, TCM_BROWN),
    ('■ 构建时发现并修复：方剂组成引用的药味未建节点，导致「组成药方」关系被跳过（桑菊饮只剩甘草一味），', 12, TCM_RED),
    ('   修法为补建节点而不改动原数据集。修复后节点 99→122、关系 143→175。', 12, TCM_RED),
], title_color=TCM_GREEN)
add_page_number(slide, 10)


# ═══════════════════════════════════════════════
# PAGE 11: 学习中心与数据大屏
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '学习中心与数据大屏', 'Learning Center & Data Dashboard')
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.7), Inches(2.7), '学习中心', [
    ('★ 我的收藏', 14, TCM_RED, True),
    ('  收藏证型 / 方剂 / 中药（联合唯一约束防重复）', 12, TCM_BROWN),
    ('', 4, TCM_BROWN),
    ('★ 学习轨迹', 14, TCM_RED, True),
    ('  记录问诊 / 辨证 / 识别 / 收藏等行为', 12, TCM_BROWN),
    ('', 4, TCM_BROWN),
    ('★ 个人统计', 14, TCM_RED, True),
    ('  各类学习行为的累计次数', 12, TCM_BROWN),
])
add_card(slide, Inches(6.8), Inches(1.4), Inches(5.7), Inches(2.7), '数据大屏', [
    ('★ 总览指标', 14, TCM_GOLD, True),
    ('  用户数 / 会话数 / 各类行为次数 / 图谱规模', 12, TCM_BROWN),
    ('', 4, TCM_BROWN),
    ('★ 近 7 天学习趋势', 14, TCM_GOLD, True),
    ('  ECharts 折线图，配色经色觉障碍分离度校验', 12, TCM_BROWN),
    ('', 4, TCM_BROWN),
    ('★ 热门排行', 14, TCM_GOLD, True),
    ('  热门方剂 / 中药 / 证型', 12, TCM_BROWN),
], title_color=TCM_GOLD)
add_card(slide, Inches(0.8), Inches(4.35), Inches(11.7), Inches(2.3), '实现要点', [
    ('■ 采用行为埋点：在问诊、辨证、识别、收藏动作发生时写入一条轨迹记录。', 13, TCM_BROWN),
    ('■ 个人统计与数据大屏均由轨迹表实时聚合得出，不单独维护统计表 —— 避免双写导致的数据不一致。', 13, TCM_BROWN),
    ('■ 已知边界：统计只记录登录用户的行为，未登录操作不计入大屏。', 12, TCM_LIGHT),
], title_color=TCM_GREEN)
add_page_number(slide, 11)


# ═══════════════════════════════════════════════
# PAGE 12: 数据库设计
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '数据库设计', 'Database Design — MySQL 8.4, 8 tables')
add_table(slide, Inches(0.8), Inches(1.45), Inches(8.4), Inches(4.9), 9, 2, [
    ['数据表', '用途'],
    ['users', '用户（学号/邮箱、bcrypt 密码哈希）'],
    ['chat_sessions', '问诊会话'],
    ['chat_messages', '消息明细（含模型思维链字段）'],
    ['herbs', '草药字典（四气五味/归经/功效 + 图片哈希指纹）'],
    ['kg_nodes / kg_links', '知识图谱节点与关系'],
    ['favorites', '学习中心·收藏（联合唯一约束：用户+类型+名称）'],
    ['learning_traces', '学习轨迹埋点（驱动个人统计与数据大屏）'],
], col_widths=[Inches(2.6), Inches(5.8)])
add_card(slide, Inches(9.4), Inches(1.45), Inches(3.1), Inches(4.9), '设计要点', [
    ('■ MySQL 8.4 + utf8mb4', 12, TCM_BROWN, True),
    ('', 4, TCM_BROWN),
    ('■ 建表自动化', 12, TCM_RED, True),
    ('  启动时 create_all 自动', 11, TCM_BROWN),
    ('  创建缺失的表，无需', 11, TCM_BROWN),
    ('  手写 DDL', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 数据一致性', 12, TCM_RED, True),
    ('  收藏表联合唯一约束', 11, TCM_BROWN),
    ('  防重复收藏', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 迁移经验', 12, TCM_RED, True),
    ('  密码含 @ 须 URL', 11, TCM_BROWN),
    ('  编码为 %40', 11, TCM_BROWN),
], title_color=TCM_GOLD)
add_page_number(slide, 12)


# ═══════════════════════════════════════════════
# PAGE 13: API 接口设计
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, 'API 接口设计', 'RESTful API — 19 endpoints')
add_table(slide, Inches(0.8), Inches(1.45), Inches(11.7), Inches(4.3), 8, 3, [
    ['分组', '接口', '鉴权'],
    ['用户', '/api/auth/register、/api/auth/login', '公开'],
    ['问诊', '/api/chat/session、/sessions、/session/{id}/messages、/message', '需登录（message 为 SSE 流式）'],
    ['辨证', '/api/syndrome/diagnose', '公开（登录则记录轨迹）'],
    ['图谱', '/api/kg/graph、/kg/stats、/kg/similar-formula/{name}', '公开'],
    ['识别', '/api/herb/recognize', '公开（登录则记录轨迹）'],
    ['学习', '/api/favorites、/favorites/toggle、/favorites/{id}、/traces、/me/stats', '需登录'],
    ['大屏', '/api/dashboard', '公开'],
], col_widths=[Inches(1.3), Inches(7.4), Inches(3.0)])
add_text_box(slide, Inches(0.8), Inches(5.95), Inches(11.7), Inches(0.8),
             '设计说明：辨证与识别接口采用「可选登录」——未登录可正常使用，登录后自动记录学习轨迹；收藏与轨迹涉及个人数据，强制校验身份，且所有查询以当前用户 ID 限定范围以防止越权访问。',
             font_size=12, color=TCM_LIGHT)
add_page_number(slide, 13)


# ═══════════════════════════════════════════════
# PAGE 14: 前端设计
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '前端设计', 'Frontend Design')
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.7), Inches(2.6), '视觉设计', [
    ('■ 中式传统风格：暖米色底 + CSS 水墨纹理背景', 12, TCM_BROWN),
    ('■ 朱砂红作强调色，深棕用于主文字', 12, TCM_BROWN),
    ('■ 字体选用思源宋体', 12, TCM_BROWN),
    ('■ 图表配色经色觉障碍分离度校验，', 12, TCM_GREEN),
    ('  保证色觉异常用户可区分', 12, TCM_GREEN),
])
add_card(slide, Inches(6.8), Inches(1.4), Inches(5.7), Inches(2.6), '7 个页面', [
    ('登录  ·  模拟问诊  ·  辨证论治', 13, TCM_BROWN),
    ('知识图谱  ·  草药识别', 13, TCM_BROWN),
    ('学习中心  ·  数据大屏', 13, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('React 19 + TypeScript 6 严格模式，', 12, TCM_LIGHT),
    ('零类型错误通过编译', 12, TCM_LIGHT),
], title_color=TCM_GOLD)
add_card(slide, Inches(0.8), Inches(4.25), Inches(11.7), Inches(2.4), '关键实现', [
    ('■ 请求拦截器：统一注入 JWT；收到 401 自动清除令牌并跳转登录页。', 13, TCM_BROWN),
    ('■ 流式响应解析：用 fetch + ReadableStream 逐块读取 SSE 并逐行解析，实现打字机效果；', 13, TCM_BROWN),
    ('  并用 useRef 持有最新状态，规避 React 闭包捕获旧值导致文本丢失的问题。', 12, TCM_LIGHT),
    ('■ 问诊页三栏布局：会话列表 + 对话区 + 实时辨证提示栏（只展示、不计算，内容全部来自后端推送）。', 13, TCM_BROWN),
], title_color=TCM_GREEN)
add_page_number(slide, 14)


# ═══════════════════════════════════════════════
# PAGE 15: 测试与工程质量
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '测试与工程质量', 'Testing & Engineering Quality')
add_table(slide, Inches(0.8), Inches(1.4), Inches(6.2), Inches(2.4), 5, 2, [
    ['测试层次', '结果'],
    ['后端单元测试', '58 项全部通过（13 个测试文件）'],
    ['接口验收测试', '19 个接口，功能与异常分支全部通过'],
    ['前端类型检查', 'TypeScript 严格模式，0 错误'],
    ['界面人工验收', '7 个页面无异常'],
], col_widths=[Inches(2.4), Inches(3.8)])
add_card(slide, Inches(7.3), Inches(1.4), Inches(5.2), Inches(2.4), '覆盖重点', [
    ('■ 算法边界：空输入、无匹配、空集、', 12, TCM_BROWN),
    ('  零相似度、悬空引用', 12, TCM_BROWN),
    ('■ 鉴权与越权：401 / 403 / 404 / 422', 12, TCM_BROWN),
    ('■ 集成路径：SSE 事件顺序、抽取失败降级', 12, TCM_BROWN),
], title_color=TCM_GOLD)
add_card(slide, Inches(0.8), Inches(4.0), Inches(11.7), Inches(2.65), '测试中发现并修复的真实缺陷（举例）', [
    ('① 图谱存在「悬空边」时，统计接口抛异常返回 500 → 统计时跳过不存在的端点。', 13, TCM_BROWN),
    ('② 方剂组成数据不完整导致相似推荐失真（桑菊饮只剩甘草）→ 补建缺失节点，修复后推荐结果符合中医常识。', 13, TCM_BROWN),
    ('③ 收藏切换接口存在检查-插入竞态，快速重复点击触发唯一约束冲突 → 捕获冲突并回滚，按「取消收藏」语义返回。', 13, TCM_BROWN),
    ('④ 测试数据曾误写入生产数据库：流式落库走模块级会话工厂、绕过依赖注入 → 加全局测试守卫，', 13, TCM_RED),
    ('   忘记替换的测试会立刻报错，而非静默写库。', 12, TCM_RED),
], title_color=TCM_RED)
add_page_number(slide, 15)


# ═══════════════════════════════════════════════
# PAGE 16: 项目亮点与创新
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '项目亮点与创新', 'Highlights & Innovation')
highlights = [
    ('① 架构：本地推理 + AI 表达', '辨证、图算法、识别由本地算法完成，大模型只做\n语言翻译与组织。可解释、可离线，\n而非把一切交给大模型黑盒。', TCM_RED),
    ('② 置信度门控', '模型在真实图片上会「高置信度地判错」，\n因此设阈值 0.85：宁可说「不确定」，\n也不给一个自信的错误答案。', TCM_GOLD),
    ('③ 相似方剂推荐算法', 'Jaccard 相似度 + 三级缓存，\n结果经中医常识验证\n（六味地黄丸 ↔ 金匮肾气丸 0.75）。', TCM_GREEN),
    ('④ 完整辨证链路', '症状 → 证型 → 方剂 → 中药\n四层关系全打通，\n既可独立辨证也可融入问诊对话。', TCM_LIGHT),
    ('⑤ 学习闭环', '行为埋点驱动个人统计与数据大屏，\n把「用了什么」沉淀为可分析的数据。', TCM_RED),
    ('⑥ 边界诚实', '对识别率覆盖范围、真实数据集未到位\n等限制如实标注，不夸大成果。', TCM_GREEN),
]
for i, (name, desc, color) in enumerate(highlights):
    left = Inches(0.8 + (i % 3) * 4.0)
    top = Inches(1.4 + (i // 3) * 2.7)
    add_rect(slide, left, top, Inches(3.7), Inches(2.4), TCM_CARD)
    add_rect(slide, left, top, Inches(0.06), Inches(2.4), color)
    add_text_box(slide, left + Inches(0.25), top + Inches(0.22), Inches(3.3), Inches(0.6), name, font_size=15, color=TCM_BROWN, bold=True)
    add_text_box(slide, left + Inches(0.25), top + Inches(1.0), Inches(3.3), Inches(1.3), desc, font_size=11, color=TCM_LIGHT)
add_page_number(slide, 16)


# ═══════════════════════════════════════════════
# PAGE 17: 总结与展望
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '总结与展望', 'Conclusion & Future Work')
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), '工作总结', [
    ('■ 完成前后端分离的完整系统', 13, TCM_BROWN, True),
    ('  5 个功能模块、19 个接口、8 张表、7 个页面', 12, TCM_LIGHT),
    ('', 6, TCM_BROWN),
    ('■ 实现本地规则表辨证引擎', 13, TCM_BROWN, True),
    ('  11 条规则 / 60 项标准症状词表，可解释、可离线', 12, TCM_LIGHT),
    ('', 6, TCM_BROWN),
    ('■ 构建知识图谱并实现两类图算法', 13, TCM_BROWN, True),
    ('  122 节点 / 175 关系；图谱统计 + 相似方剂推荐', 12, TCM_LIGHT),
    ('', 6, TCM_BROWN),
    ('■ 打通问诊与辨证，使「AI 只做表达」成立', 13, TCM_BROWN, True),
    ('  并经真实多轮问诊实测验证', 12, TCM_LIGHT),
    ('', 6, TCM_BROWN),
    ('■ 58 项单元测试 + 19 接口验收全部通过', 13, TCM_GREEN, True),
])
add_card(slide, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.2), '后续工作', [
    ('1. 真实数据集重训草药识别模型', 13, TCM_BROWN, True),
    ('   覆盖 20 类以上，真正实现「以本地识别为主」', 12, TCM_LIGHT),
    ('', 8, TCM_BROWN),
    ('2. 辨证算法引入权重', 13, TCM_BROWN, True),
    ('   规则表已定义 weight 字段，可实现加权评分', 12, TCM_LIGHT),
    ('', 8, TCM_BROWN),
    ('3. 扩展知识图谱规模', 13, TCM_BROWN, True),
    ('   扩充证型与方剂覆盖范围，引入更多关系类型', 12, TCM_LIGHT),
    ('', 8, TCM_BROWN),
    ('4. 基于学习轨迹的个性化推荐', 13, TCM_BROWN, True),
    ('   识别薄弱知识点，推荐学习路径', 12, TCM_LIGHT),
    ('', 8, TCM_BROWN),
    ('5. 完善自动化测试', 13, TCM_BROWN, True),
    ('   补充覆盖率统计与端到端测试', 12, TCM_LIGHT),
], title_color=TCM_GOLD)
add_text_box(slide, Inches(0.8), Inches(6.75), Inches(11.7), Inches(0.4),
             '感谢各位老师聆听，欢迎提问。', font_size=14, color=TCM_RED, bold=True, align=PP_ALIGN.CENTER)
add_page_number(slide, 17)


# ═══════════════════════════════════════════════
# 输出
# ═══════════════════════════════════════════════
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'TCM_Platform_PPT.pptx')
prs.save(out)
print(f'[OK] 已生成 {out}（{TOTAL} 页）')
