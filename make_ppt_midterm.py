# -*- coding: utf-8 -*-
"""生成中医药智能问诊与学习平台 中期总结汇报PPT

口径说明：所有数字均取自当前代码库实测，完成度百分比为判断值（非测量值），页面上已标明。
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ── 主题色（与答辩 PPT 保持一致）────────────────────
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
TOTAL = 16

# ── 辅助函数（与答辩 PPT 同一套）────────────────────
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

def add_table(slide, left, top, width, height, rows, cols, data, col_widths=None, fsize=13, hsize=14):
    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = data[r][c] if r<len(data) and c<len(data[r]) else ''
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(fsize); paragraph.font.name = 'Microsoft YaHei'; paragraph.font.color.rgb = TCM_BROWN
                if r==0: paragraph.font.bold = True; paragraph.font.color.rgb = WHITE; paragraph.font.size = Pt(hsize)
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
add_text_box(slide, Inches(2), Inches(3.35), Inches(9.3), Inches(0.6), '中 期 总 结 汇 报', font_size=24, color=TCM_GOLD, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(4.2), Inches(9.3), Inches(0.8), '本地算法推理  ·  大模型只做表达', font_size=17, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(5.8), Inches(9.3), Inches(0.8), '汇报人：XXX    指导教师：XXX    2026年9月', font_size=16, color=TCM_LIGHT, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
# PAGE 2: 汇报提纲
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '汇报提纲', 'Contents')
items = [
    ('一', '项目背景与选题意义', '为什么做这个课题'),
    ('二', '研究目标与技术路线', '要达成什么、走什么路线'),
    ('三', '系统设计与关键算法', '架构、模块、算法'),
    ('四', '当前完成情况与指标', '里程碑对照、量化产出'),
    ('五', '下一步工作计划', '待完成项、时间表、预期成果'),
]
for i, (num, title, desc) in enumerate(items):
    top = Inches(1.5 + i * 1.08)
    add_rect(slide, Inches(1.2), top, Inches(10.9), Inches(0.9), TCM_CARD)
    add_rect(slide, Inches(1.2), top, Inches(0.9), Inches(0.9), TCM_RED)
    add_text_box(slide, Inches(1.2), top + Inches(0.2), Inches(0.9), Inches(0.5), num, font_size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text_box(slide, Inches(2.4), top + Inches(0.13), Inches(6.0), Inches(0.4), title, font_size=18, color=TCM_BROWN, bold=True)
    add_text_box(slide, Inches(2.4), top + Inches(0.52), Inches(9.4), Inches(0.35), desc, font_size=12, color=TCM_LIGHT)
add_page_number(slide, 2)


# ═══════════════════════════════════════════════
# PAGE 3: 项目背景与选题意义
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '一、项目背景与选题意义', 'Background & Motivation')
pains = [
    ('辨证论治抽象', '课本理论与临床实践存在鸿沟，\n「症状→证型→方剂→中药」的\n推理链条难以建立直观认知', TCM_RED),
    ('识药门槛高', '数百种中药形态相似，\n仅靠图谱与文字描述\n难以形成稳定辨识能力', TCM_GOLD),
    ('知识体系庞杂', '症状、证型、方剂、中药四层\n关系交织，靠记忆难以掌握\n整体结构', TCM_GREEN),
]
for i, (name, desc, color) in enumerate(pains):
    left = Inches(0.8 + i * 4.0)
    add_rect(slide, left, Inches(1.4), Inches(3.7), Inches(2.5), TCM_CARD)
    add_rect(slide, left, Inches(1.4), Inches(3.7), Inches(0.08), color)
    add_text_box(slide, left + Inches(0.3), Inches(1.65), Inches(3.2), Inches(0.5), name, font_size=18, color=TCM_BROWN, bold=True)
    add_text_box(slide, left + Inches(0.3), Inches(2.3), Inches(3.2), Inches(1.4), desc, font_size=12, color=TCM_LIGHT)
add_card(slide, Inches(0.8), Inches(4.15), Inches(11.7), Inches(2.5), '选题出发点', [
    ('■ 学生课后缺乏安全、可重复的问诊实践场景 —— 找真实病人练习不现实，也承担不起试错成本。', 13, TCM_BROWN),
    ('■ 大语言模型为构建低成本的模拟问诊工具提供了技术条件；知识图谱适合把辨证链条结构化可视化；', 13, TCM_BROWN),
    ('   轻量级 CNN 可在普通计算机上完成草药图像分类。', 13, TCM_BROWN),
    ('■ 因此本课题的定位是：把抽象的辨证推理过程，转化为可交互、可解释的学习体验。', 14, TCM_RED, True),
], title_color=TCM_GREEN)
add_page_number(slide, 3)


# ═══════════════════════════════════════════════
# PAGE 4: 研究目标与技术路线 ★
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '二、研究目标与技术路线', 'Goals & Technical Approach ★')
add_card(slide, Inches(0.8), Inches(1.4), Inches(11.7), Inches(1.35), '总目标', [
    ('建成一个面向中医专业学生的智能教学辅助平台：把「症状 → 证型 → 方剂 → 中药」四层关系做成可交互、可解释的学习工具，', 14, TCM_BROWN),
    ('并保证核心能力可在无外网环境下独立运行。', 14, TCM_BROWN),
])
add_rect(slide, Inches(0.8), Inches(3.0), Inches(11.7), Inches(0.9), TCM_RED)
add_text_box(slide, Inches(1.1), Inches(3.12), Inches(11.2), Inches(0.35), '技术路线：本地为主、AI 为辅', font_size=20, color=WHITE, bold=True)
add_text_box(slide, Inches(1.1), Inches(3.52), Inches(11.2), Inches(0.35),
             '辨证、图算法、图像识别由本地算法完成；大语言模型仅承担自然语言表达与未知样本兜底。', font_size=12, color=TCM_GOLD)
add_card(slide, Inches(0.8), Inches(4.15), Inches(2.8), Inches(2.5), '① 本地辨证引擎', [
    ('规则表驱动的症状→证型', 12, TCM_BROWN),
    ('推理，纯本地、可解释', 12, TCM_BROWN),
    ('、可离线', 12, TCM_BROWN),
])
add_card(slide, Inches(3.75), Inches(4.15), Inches(2.8), Inches(2.5), '② 知识图谱与图算法', [
    ('四层实体关系网络 +', 12, TCM_BROWN),
    ('图谱统计、相似方剂', 12, TCM_BROWN),
    ('推荐', 12, TCM_BROWN),
], title_color=TCM_GOLD)
add_card(slide, Inches(6.7), Inches(4.15), Inches(2.8), Inches(2.5), '③ 草药识别', [
    ('本地 CNN + 置信度', 12, TCM_BROWN),
    ('门控，视觉大模型', 12, TCM_BROWN),
    ('兜底', 12, TCM_BROWN),
], title_color=TCM_GREEN)
add_card(slide, Inches(9.65), Inches(4.15), Inches(2.85), Inches(2.5), '④ 学习中心与大屏', [
    ('收藏 / 学习轨迹 /', 12, TCM_BROWN),
    ('个人统计 + 平台', 12, TCM_BROWN),
    ('数据可视化', 12, TCM_BROWN),
], title_color=TCM_LIGHT)
add_page_number(slide, 4)


# ═══════════════════════════════════════════════
# PAGE 5: 系统总体架构 ★
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '三、系统总体架构', 'System Architecture ★')
add_rect(slide, Inches(0.8), Inches(1.35), Inches(7.6), Inches(1.25), TCM_CARD)
add_text_box(slide, Inches(1.0), Inches(1.45), Inches(7.2), Inches(0.35), '表现层  ·  React 19 + TypeScript + Tailwind + ECharts', font_size=15, color=TCM_BROWN, bold=True)
add_text_box(slide, Inches(1.0), Inches(1.85), Inches(7.2), Inches(0.6), '问诊  ·  辨证论治  ·  知识图谱  ·  草药识别  ·  学习中心  ·  数据大屏', font_size=12, color=TCM_LIGHT)
add_rect(slide, Inches(0.8), Inches(2.75), Inches(7.6), Inches(1.9), TCM_CARD)
add_text_box(slide, Inches(1.0), Inches(2.85), Inches(7.2), Inches(0.35), '应用层  ·  Python 3.13 + FastAPI', font_size=15, color=TCM_BROWN, bold=True)
add_multi_text(slide, Inches(1.0), Inches(3.25), Inches(7.2), Inches(1.3), [
    ('路由层 routers/   接口定义、鉴权、参数校验', 12, TCM_BROWN),
    ('算法层 algorithms/  辨证引擎、图算法（纯本地，不依赖网络）', 12, TCM_RED, True),
    ('模型层 models/     SQLAlchemy ORM，8 张业务表', 12, TCM_BROWN),
])
add_rect(slide, Inches(0.8), Inches(4.8), Inches(7.6), Inches(1.0), TCM_CARD)
add_text_box(slide, Inches(1.0), Inches(4.9), Inches(7.2), Inches(0.35), '数据层', font_size=15, color=TCM_BROWN, bold=True)
add_text_box(slide, Inches(1.0), Inches(5.3), Inches(7.2), Inches(0.4), 'MySQL 8.4（8 张表）        外部服务：DeepSeek API（仅表达与兜底）', font_size=12, color=TCM_LIGHT)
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
add_page_number(slide, 5)


# ═══════════════════════════════════════════════
# PAGE 6: 功能模块设计
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '三、功能模块设计', 'Functional Modules')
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
             '其中「本地辨证引擎」是算法核心——它同时服务于独立辨证页与 AI 问诊模块。', font_size=13, color=TCM_RED, bold=True)
add_page_number(slide, 6)


# ═══════════════════════════════════════════════
# PAGE 7: 关键算法设计 ★
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '三、关键算法设计', 'Core Algorithms ★')
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), '算法一：规则表辨证', [
    ('■ 建模为集合匹配问题', 13, TCM_BROWN, True),
    ('', 4, TCM_BROWN),
    ('  11 条规则 → 11 个证型', 12, TCM_BROWN),
    ('  规则共含 70 条特征条目', 12, TCM_BROWN),
    ('  去重导出 60 项标准症状词表', 12, TCM_BROWN),
    ('', 8, TCM_BROWN),
    ('■ 置信度计算', 13, TCM_BROWN, True),
    ('', 4, TCM_BROWN),
    ('  M = 输入症状 ∩ 规则特征', 12, TCM_BROWN),
    ('  conf = |M| / |规则特征总数|', 14, TCM_RED, True),
    ('', 8, TCM_BROWN),
    ('■ 按置信度降序输出证型，', 12, TCM_BROWN),
    ('  附带命中症状、方剂与中药', 12, TCM_BROWN),
    ('', 8, TCM_BROWN),
    ('■ 取舍：教学场景对可解释性的', 12, TCM_BROWN),
    ('  要求高于精度 —— 学生需要知道', 12, TCM_BROWN),
    ('  「为什么是这个证型」', 12, TCM_BROWN),
], title_color=TCM_RED)
add_card(slide, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.2), '算法二：相似方剂推荐', [
    ('■ 把每首方剂表示为其组成中药的集合', 13, TCM_BROWN, True),
    ('', 6, TCM_BROWN),
    ('  J(A,B) = |A∩B| / |A∪B|', 15, TCM_RED, True),
    ('', 6, TCM_BROWN),
    ('■ 数据基础：122 节点 / 175 关系', 12, TCM_BROWN),
    ('', 8, TCM_BROWN),
    ('■ 实测结果（经中医常识验证）', 13, TCM_BROWN, True),
    ('  六味地黄丸 → 金匮肾气丸  0.75', 12, TCM_GREEN, True),
    ('    金匮肾气丸 = 六味 + 桂枝、附子', 11, TCM_LIGHT),
    ('  四君子汤 → 八珍汤  0.50', 12, TCM_GREEN, True),
    ('    八珍汤 = 四君子汤 + 四物汤', 11, TCM_LIGHT),
    ('  桑菊饮 → 银翘散  0.25', 12, TCM_GREEN, True),
    ('    同属辛凉解表剂', 11, TCM_LIGHT),
    ('', 8, TCM_BROWN),
    ('■ 三级缓存：组成表模块级缓存、', 12, TCM_BROWN),
    ('  相似度 lru_cache、不可变集合作键', 12, TCM_BROWN),
], title_color=TCM_GOLD)
add_page_number(slide, 7)


# ═══════════════════════════════════════════════
# PAGE 8: 技术栈与实现方案
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '三、技术栈与实现方案', 'Technology Stack')
add_table(slide, Inches(0.8), Inches(1.5), Inches(11.7), Inches(4.6), 6, 3, [
    ['层次', '技术选型', '选型理由'],
    ['前端', 'React 19 + TypeScript 6 + Vite 8', '组件化开发；静态类型检查在编译期发现错误'],
    ['样式/可视化', 'Tailwind CSS 4 + ECharts 6', '中式视觉主题；ECharts 原生支持力导向图'],
    ['后端', 'Python 3.13 + FastAPI + SQLAlchemy 2.0', '异步高性能；自动生成 API 文档；ORM 屏蔽数据库差异'],
    ['数据库', 'MySQL 8.4（utf8mb4）', '并发写入与远程部署优于 SQLite；中文友好'],
    ['AI / 算法', 'DeepSeek flash + flash-vision-exp；PyTorch MobileNetV3', '对话模型与视觉模型分离配置；轻量 CNN 可 CPU 推理'],
], col_widths=[Inches(1.9), Inches(4.6), Inches(5.2)])
add_page_number(slide, 8)


# ═══════════════════════════════════════════════
# PAGE 9: 里程碑完成度对照 ★★ 中期核心
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '四、里程碑完成度对照', 'Milestone Progress ★★')
add_table(slide, Inches(0.8), Inches(1.4), Inches(11.7), Inches(3.5), 6, 3, [
    ['里程碑', '计划内容', '实际完成情况'],
    ['W1', '本地辨证引擎 + 规则库 + 单测；知识图谱图算法',
     '✅ 已完成（含图谱数据补全：节点 99→122、关系 143→175）'],
    ['W2', '草药真实数据集重训 MobileNetV3；启用本地识别',
     '⚠️ 部分完成：识别流程与置信度门控已启用、4 类热身微调；真实数据集重训未做'],
    ['W3', '收藏 / 学习轨迹 / 数据大屏 前后端',
     '✅ 已完成（8 张表中的 favorites 与 learning_traces 已落地）'],
    ['W4', '数据库迁移 MySQL；论文 + 测试 + 部署文档收尾',
     '⚠️ 部分完成：MySQL 已迁移、测试报告与部署文档完成；论文待收尾'],
    ['额外', '—（规格外新增）',
     '✅ 已完成：问诊 × 本地辨证集成，使「AI 只做表达」真正成立'],
], col_widths=[Inches(1.0), Inches(4.8), Inches(5.9)], fsize=11, hsize=13)
add_card(slide, Inches(0.8), Inches(5.1), Inches(11.7), Inches(1.55), '完成度评估', [
    ('■ 功能开发：5 个模块全部可用并已通过验收 —— 100%', 13, TCM_GREEN, True),
    ('■ 里程碑 4 项中 2 项完成、2 项部分完成（W2 重训、W4 论文收尾）', 13, TCM_BROWN),
    ('■ 整体完成度约 85%（说明：该百分比为综合判断值，非测量值；口径为里程碑加权 + 功能可用性）', 12, TCM_LIGHT),
], title_color=TCM_RED)
add_page_number(slide, 9)


# ═══════════════════════════════════════════════
# PAGE 10: 量化产出指标 ★★
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '四、量化产出指标', 'Quantitative Metrics ★★')
add_table(slide, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), 8, 2, [
    ['代码与结构', '数量'],
    ['后端代码', '约 3227 行（32 个 Python 文件）'],
    ['前端代码', '约 2169 行（27 个 TS/TSX 文件）'],
    ['后端测试', '约 991 行，58 项用例（13 个文件）'],
    ['数据库表', '8 张'],
    ['API 接口', '19 个'],
    ['前端页面', '7 个'],
    ['功能模块', '5 个'],
], col_widths=[Inches(2.2), Inches(3.5)])
add_table(slide, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.2), 8, 2, [
    ['数据与质量', '数量'],
    ['辨证规则 / 特征条目', '11 条 / 70 条'],
    ['标准症状词表', '60 项'],
    ['图谱节点 / 关系', '122 / 175'],
    ['本地识别覆盖类别', '4 类（演示验证）'],
    ['后端单元测试通过', '58 / 58'],
    ['接口验收通过', '19 / 19'],
    ['已修复缺陷', '9 项'],
], col_widths=[Inches(2.8), Inches(2.9)], hsize=13)
add_text_box(slide, Inches(0.8), Inches(6.72), Inches(11.7), Inches(0.4),
             '口径说明：代码与测试行为实测统计；图谱规模为 seed 脚本灌入后的实际数据；缺陷数取自测试报告。', font_size=11, color=TCM_LIGHT)
add_page_number(slide, 10)


# ═══════════════════════════════════════════════
# PAGE 11: 核心功能实现与验证
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '四、核心功能实现与验证', 'Key Feature Verified: local reasons, model expresses')
add_card(slide, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), '问诊 × 本地辨证集成（真实运行记录）', [
    ('患者输入（口语）', 13, TCM_RED, True),
    ('「怕冷得厉害，一点汗都不出，', 12, TCM_BROWN),
    ('  浑身骨头疼，还鼻塞流鼻涕」', 12, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('① 抽取为标准症状', 13, TCM_RED, True),
    ('恶寒重 / 无汗 / 头身疼痛 / 鼻塞流涕', 12, TCM_BROWN),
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
    ('报告的临床结论由本地引擎产出，', 12, TCM_RED, True),
    ('模型仅负责表达。', 12, TCM_RED, True),
], title_color=TCM_GOLD)
add_page_number(slide, 11)


# ═══════════════════════════════════════════════
# PAGE 12: 工程质量
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '四、工程质量：测试与缺陷修复', 'Testing & Defect Fixes')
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
add_card(slide, Inches(0.8), Inches(4.0), Inches(11.7), Inches(2.65), '已发现并修复的缺陷（举例，共 9 项）', [
    ('① 图谱存在「悬空边」时，统计接口抛异常返回 500 → 统计时跳过不存在的端点。', 13, TCM_BROWN),
    ('② 方剂组成数据不完整导致相似推荐失真（桑菊饮只剩甘草）→ 补建缺失节点，修复后结果符合中医常识。', 13, TCM_BROWN),
    ('③ 收藏切换接口存在检查-插入竞态，快速重复点击触发唯一约束冲突 → 捕获冲突并回滚。', 13, TCM_BROWN),
    ('④ 模型在真实图片上「高置信度判错」（4 张真图均 >0.88 但全错）→ 引入置信度门控，宁可说', 13, TCM_RED),
    ('   「不确定」也不给自信的错误答案。', 12, TCM_RED),
], title_color=TCM_RED)
add_page_number(slide, 12)


# ═══════════════════════════════════════════════
# PAGE 13: 当前不足与待完成项
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '四、当前不足与待完成项', 'Gaps & Remaining Work')
gaps = [
    ('① 草药识别真实数据集重训未做', '本地模型目前仅对 4 类演示草药可靠（真实照片微调后置信度 0.93 以上）；', '更广类别依赖置信度门控转视觉大模型兜底。需获取真实标注数据集完成 20 类以上重训。', TCM_RED),
    ('② 论文待收尾', '论文初稿已完成（约 700 行，含 8 章）；尚缺学校模板套用、', '中文参考文献补充、系统运行截图与致谢。', TCM_GOLD),
    ('③ 两项界面表现待人工确认', '窄屏（≤375px）下辨证提示栏的布局表现；抽取失败后侧栏保留上次结果的渲染表现。', '接口层与单元测试已覆盖，仅渲染层面未肉眼确认。', TCM_GREEN),
    ('④ 少量已记录的边界情形', '畸形抽取响应会被计为「无症状」而清空侧栏；跨会话窄窗口竞态；', '均已如实记入交接文档，属低优先项。', TCM_LIGHT),
]
for i, (title, l1, l2, color) in enumerate(gaps):
    top = Inches(1.4 + i * 1.35)
    add_rect(slide, Inches(0.8), top, Inches(11.7), Inches(1.2), TCM_CARD)
    add_rect(slide, Inches(0.8), top, Inches(0.06), Inches(1.2), color)
    add_text_box(slide, Inches(1.05), top + Inches(0.1), Inches(11.2), Inches(0.35), title, font_size=14, color=TCM_BROWN, bold=True)
    add_text_box(slide, Inches(1.05), top + Inches(0.47), Inches(11.2), Inches(0.65), l1 + '\n' + l2, font_size=11, color=TCM_LIGHT)
add_text_box(slide, Inches(0.8), Inches(6.85), Inches(11.7), Inches(0.35),
             '说明：以上均为如实记录，不含未发现但存在的风险估计。', font_size=11, color=TCM_LIGHT)
add_page_number(slide, 13)


# ═══════════════════════════════════════════════
# PAGE 14: 下一步计划与时间表 ★
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '五、下一步工作计划与时间表', 'Next Steps & Schedule ★')
add_table(slide, Inches(0.8), Inches(1.4), Inches(11.7), Inches(3.6), 6, 3, [
    ['待完成项', '工作内容', '预计时间'],
    ['草药模型重训', '获取真实标注数据集，完成 20 类以上重训；启用为识别主路径', '2～3 周'],
    ['论文收尾', '套用学校模板；补充中文参考文献；插入系统截图与图表', '2 周'],
    ['界面确认', '浏览器确认窄屏布局与「保留上次提示」的渲染表现', '1 天'],
    ['边界项清理', '畸形抽取响应的契约收敛、跨会话竞态守卫', '2～3 天'],
    ['答辩准备', 'PPT 按最终架构定稿；答辩稿与问答手册演练', '1 周'],
], col_widths=[Inches(2.6), Inches(7.1), Inches(2.0)], fsize=12, hsize=13)
add_card(slide, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.45), '排期原则', [
    ('■ 优先收尾「影响交付」的项：论文与答辩准备属硬交付，排在最前；模型重训视数据获取情况推进。', 13, TCM_BROWN),
    ('■ 未完成的边界项不隐藏：均已记录在交接文档中，按低优先顺序清理，不影响系统可用性。', 13, TCM_BROWN),
], title_color=TCM_GOLD)
add_page_number(slide, 14)


# ═══════════════════════════════════════════════
# PAGE 15: 预期成果
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '五、预期成果', 'Expected Deliverables')
outs = [
    ('可运行系统', '五大功能模块\n19 个接口 / 8 张表 / 7 个页面\n已通过 58 项单元测试与\n19 项接口验收', TCM_RED),
    ('毕业设计论文', '系统分析、数据库设计\n关键算法说明、测试与总结\n含实测数据与能力边界说明', TCM_GOLD),
    ('测试报告', '分层测试方案与结果\n9 项缺陷记录与修复\n已知限制如实标注', TCM_GREEN),
    ('部署文档', 'MySQL 环境与连接配置\n建表与灌数据流程\n生产化加固建议', TCM_LIGHT),
]
for i, (name, desc, color) in enumerate(outs):
    left = Inches(0.8 + i * 3.05)
    add_rect(slide, left, Inches(1.5), Inches(2.8), Inches(3.4), TCM_CARD)
    add_rect(slide, left, Inches(1.5), Inches(2.8), Inches(0.08), color)
    add_text_box(slide, left + Inches(0.25), Inches(1.8), Inches(2.3), Inches(0.5), name, font_size=16, color=TCM_BROWN, bold=True)
    add_text_box(slide, left + Inches(0.25), Inches(2.5), Inches(2.3), Inches(2.2), desc, font_size=11, color=TCM_LIGHT)
add_card(slide, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.45), '本阶段最核心的成果', [
    ('打通了「AI 问诊」与「本地辨证引擎」，使系统架构主张——推理在本地、AI 只做表达——从设计意图变为', 13, TCM_BROWN),
    ('经真实多轮问诊验证的事实（报告方剂与本地结论一致，本地未选方剂未出现）。', 13, TCM_BROWN),
], title_color=TCM_RED)
add_page_number(slide, 15)


# ═══════════════════════════════════════════════
# PAGE 16: 结束页
# ═══════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, TCM_BROWN)
add_rect(slide, Inches(2), Inches(2.4), Inches(9.333), Inches(0.04), TCM_GOLD)
add_rect(slide, Inches(2), Inches(4.6), Inches(9.333), Inches(0.04), TCM_GOLD)
add_text_box(slide, Inches(2), Inches(2.9), Inches(9.3), Inches(0.9), '恳请各位老师批评指正', font_size=36, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(3.9), Inches(9.3), Inches(0.5), '中医药智能问诊与学习平台 · 中期总结', font_size=16, color=TCM_GOLD, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
# 输出
# ═══════════════════════════════════════════════
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'TCM_Platform_中期总结.pptx')
prs.save(out)
print(f'[OK] 已生成 {out}（{TOTAL} 页）')
