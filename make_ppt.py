# -*- coding: utf-8 -*-
"""生成中医药智能问诊与学习平台 答辩PPT"""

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
TOTAL = 16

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

# ═══════════════════════════════════════════════
# PAGE 1: 封面
# ═══════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, TCM_BROWN)
add_rect(slide, Inches(2), Inches(2.0), Inches(9.333), Inches(0.04), TCM_GOLD)
add_rect(slide, Inches(2), Inches(5.3), Inches(9.333), Inches(0.04), TCM_GOLD)
add_text_box(slide, Inches(2), Inches(2.3), Inches(9.3), Inches(1.2), '中医药智能问诊与学习平台', font_size=44, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(3.5), Inches(9.3), Inches(0.6), '基于 DeepSeek-V4-Pro 的 AI 中医教学系统', font_size=22, color=TCM_GOLD, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(4.3), Inches(9.3), Inches(0.8), '模拟问诊  ·  草药识别  ·  知识图谱  ·  辨证论治', font_size=18, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(2), Inches(5.6), Inches(9.3), Inches(0.8), '答辩人：XXX    指导教师：XXX    2026年7月', font_size=16, color=TCM_LIGHT, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
# PAGE 2: 项目分工与开发流程
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '项目分工与开发流程', 'Project Division & Workflow')
add_page_number(slide, 2)

add_rect(slide, Inches(0.8), Inches(1.4), Inches(6.0), Inches(5.5), TCM_BROWN)
add_multi_text(slide, Inches(1.2), Inches(1.5), Inches(5.2), Inches(5.3), [
    ('👤 项目分工', 26, WHITE, True),
    ('', 12, WHITE, False),
    ('本项目由答辩人独立完成，涵盖以下全部工作：', 16, TCM_CARD, False),
    ('', 14, WHITE, False),
    ('📊 PPT 制作', 22, TCM_GOLD, True),
    ('  答辩演示文稿设计、排版与内容撰写', 15, TCM_CARD, False),
    ('', 10, WHITE, False),
    ('🖥️ 后端开发 (Python FastAPI)', 22, TCM_GOLD, True),
    ('  • 6张数据表模型 + SQLAlchemy ORM', 14, TCM_CARD, False),
    ('  • 10个 RESTful API 端点', 14, TCM_CARD, False),
    ('  • JWT认证 + bcrypt密码哈希', 14, TCM_CARD, False),
    ('  • DeepSeek API SSE流式集成', 14, TCM_CARD, False),
    ('', 10, WHITE, False),
    ('🎨 前端开发 (React + TypeScript)', 22, TCM_GOLD, True),
    ('  • 4个页面 + 8个组件', 14, TCM_CARD, False),
    ('  • ECharts 知识图谱原生化渲染', 14, TCM_CARD, False),
    ('  • 中式传统视觉设计 (Tailwind CSS)', 14, TCM_CARD, False),
    ('  • axios拦截器 + SSE流式消费', 14, TCM_CARD, False),
])

add_rect(slide, Inches(7.2), Inches(1.4), Inches(5.5), Inches(5.5), TCM_CARD)
add_multi_text(slide, Inches(7.5), Inches(1.5), Inches(4.9), Inches(5.3), [
    ('🔧 开发流程', 24, TCM_RED, True),
    ('', 12, TCM_BROWN, False),
    ('1. 架构设计 (1天)', 18, TCM_BROWN, True),
    ('  技术选型 · 数据库建模 · API路由设计', 14, TCM_LIGHT, False),
    ('', 10, TCM_BROWN, False),
    ('2. 后端搭建 (2天)', 18, TCM_BROWN, True),
    ('  FastAPI + SQLAlchemy + 6张表', 14, TCM_LIGHT, False),
    ('  DeepSeek SDK + SSE流式 + JWT认证', 14, TCM_LIGHT, False),
    ('', 10, TCM_BROWN, False),
    ('3. 前端开发 (2天)', 18, TCM_BROWN, True),
    ('  React + Vite + Tailwind + ECharts', 14, TCM_LIGHT, False),
    ('  4页面 · 8组件 · 中式视觉设计', 14, TCM_LIGHT, False),
    ('', 10, TCM_BROWN, False),
    ('4. 联调测试 (1天)', 18, TCM_BROWN, True),
    ('  API接口验证 · 全链路测试', 14, TCM_LIGHT, False),
    ('  TypeScript零错误 · 生产构建通过', 14, TCM_LIGHT, False),
    ('', 10, TCM_BROWN, False),
    ('5. PPT与答辩准备 (1天)', 18, TCM_BROWN, True),
    ('  python-pptx 自动生成 · 内容撰写', 14, TCM_LIGHT, False),
])


# ═══════════════════════════════════════════════
# PAGE 3: 目录
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '目录', 'Contents')
add_page_number(slide, 3)

toc_items = [
    ('01', '项目背景', '三大痛点与 AI 解决方案'),
    ('02', '系统总体架构', '前后端分离 · 三层解耦'),
    ('03', '技术栈一览', 'React + FastAPI + DeepSeek'),
    ('04', '三大核心功能', 'AI问诊 · 草药识别 · 知识图谱'),
    ('05', '数据库设计', '6张表 · SQLAlchemy ORM'),
    ('06', 'AI 模拟问诊流程', 'SSE流式 · 思维链 · System Prompt'),
    ('07', '问诊效果展示', '对话示例 · 辨证论治报告'),
    ('08', '草药识别工作流', '哈希指纹 · 动态知识库'),
    ('09', '知识图谱构建', '97节点 · 138连线 · ECharts'),
    ('10', '前端设计', '中式视觉 · 8组件 · 4页面'),
    ('11', 'API 接口设计', '10个端点 · JWT认证'),
    ('12', '项目亮点与创新', '6大创新点'),
    ('13', '总结与展望', '成果回顾 · 后续计划'),
]

# 左列
for i, (num, title, desc) in enumerate(toc_items[:7]):
    y = Inches(1.4 + i * 0.75)
    add_text_box(slide, Inches(0.8), y, Inches(0.6), Inches(0.5),
                 num, font_size=22, color=TCM_RED, bold=True, align=PP_ALIGN.CENTER)
    add_text_box(slide, Inches(1.5), y + Inches(0.02), Inches(4.5), Inches(0.3),
                 title, font_size=18, color=TCM_BROWN, bold=True)
    add_text_box(slide, Inches(1.5), y + Inches(0.35), Inches(4.5), Inches(0.3),
                 desc, font_size=12, color=TCM_LIGHT)

# 右列
for i, (num, title, desc) in enumerate(toc_items[7:]):
    y = Inches(1.4 + i * 0.75)
    add_text_box(slide, Inches(7.0), y, Inches(0.6), Inches(0.5),
                 num, font_size=22, color=TCM_RED, bold=True, align=PP_ALIGN.CENTER)
    add_text_box(slide, Inches(7.7), y + Inches(0.02), Inches(4.5), Inches(0.3),
                 title, font_size=18, color=TCM_BROWN, bold=True)
    add_text_box(slide, Inches(7.7), y + Inches(0.35), Inches(4.5), Inches(0.3),
                 desc, font_size=12, color=TCM_LIGHT)


# ═══════════════════════════════════════════════
# PAGE 4: 项目背景
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '项目背景', 'Why this project?')
add_page_number(slide, 4)

add_multi_text(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(5), [
    ('中医药学习痛点', 24, TCM_RED, True), ('', 8, TCM_BROWN),
    ('■ 辨证论治抽象难懂 — 课本理论与临床实践脱节', 16, TCM_BROWN),
    ('■ 药材识别门槛高 — 数百种中药形态相似、难以区分', 16, TCM_BROWN),
    ('■ 知识体系庞杂 — 症状→证型→方剂→中药 四层关系记不住', 16, TCM_BROWN),
    ('■ 缺乏实践场景 — 学生无法频繁接触真实病患进行问诊练习', 16, TCM_BROWN),
    ('', 12, TCM_BROWN),
    ('AI + 中医药 = 突破性教学工具', 20, TCM_RED, True), ('', 8, TCM_BROWN),
    ('利用大语言模型模拟"老中医"进行多轮望闻问切', 16, TCM_BROWN),
    ('利用计算机视觉辅助识别草药饮片与植株', 16, TCM_BROWN),
    ('利用知识图谱直观展示辨证论治的逻辑链路', 16, TCM_BROWN),
])
add_rect(slide, Inches(7.2), Inches(1.5), Inches(5.3), Inches(5.2), TCM_RED)
add_multi_text(slide, Inches(7.6), Inches(1.8), Inches(4.5), Inches(5), [
    ('目标用户', 22, WHITE, True), ('', 8, WHITE),
    ('🎓 中医药专业本科生', 18, WHITE, True), ('  课余自主问诊练习', 15, TCM_CARD), ('', 8, WHITE),
    ('📖 中药学/方剂学方向学生', 18, WHITE, True), ('  药材辨认 + 方剂配伍学习', 15, TCM_CARD), ('', 8, WHITE),
    ('🔬 中医诊断学实训教学', 18, WHITE, True), ('  课堂教学的数字化辅助工具', 15, TCM_CARD), ('', 8, WHITE),
    ('⚕️ 执业医师考前复习', 18, WHITE, True), ('  模拟真实问诊场景', 15, TCM_CARD),
])


# ═══════════════════════════════════════════════
# PAGE 4: 系统总体架构
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '系统总体架构', 'System Architecture')
add_page_number(slide, 5)

for i, (title, subtitle, color, x) in enumerate([
    ('SQLite', '6张表 · 便携单文件', TCM_GREEN, 1.2),
    ('DeepSeek-V4-Pro', 'AI中医诊断 · 流式推理', TCM_RED, 5.0),
    ('PyTorch MobileNetV3', '草药图像识别（框架就绪）', TCM_BROWN, 8.8),
]):
    add_rect(slide, Inches(x), Inches(5.4), Inches(3.2), Inches(1.4), color)
    add_text_box(slide, Inches(x+0.2), Inches(5.5), Inches(2.8), Inches(0.5), title, font_size=18, color=WHITE, bold=True)
    add_text_box(slide, Inches(x+0.2), Inches(6.0), Inches(2.8), Inches(0.5), subtitle, font_size=14, color=RGBColor(0xFF,0xFF,0xDD))

add_rect(slide, Inches(4), Inches(1.5), Inches(5.3), Inches(0.7), TCM_BROWN)
add_text_box(slide, Inches(4), Inches(1.55), Inches(5.3), Inches(0.6), '用户端（浏览器）', font_size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_rect(slide, Inches(4), Inches(2.4), Inches(5.3), Inches(1.0), TCM_RED)
add_text_box(slide, Inches(4), Inches(2.45), Inches(5.3), Inches(0.9), 'React 18 + ECharts + Tailwind\n前端 SPA', font_size=18, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(4), Inches(3.5), Inches(5.3), Inches(0.4), 'REST API + SSE Streaming', font_size=14, color=TCM_LIGHT, align=PP_ALIGN.CENTER, bold=True)
add_rect(slide, Inches(4), Inches(4.0), Inches(5.3), Inches(1.0), TCM_GOLD)
add_text_box(slide, Inches(4), Inches(4.05), Inches(5.3), Inches(0.9), 'FastAPI 后端 · SQLAlchemy ORM\n路由 / JWT认证 / 业务逻辑', font_size=18, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
# PAGE 5: 技术栈一览
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '技术栈一览', 'Technology Stack')
add_page_number(slide, 6)
data = [
    ['层级', '技术选型', '说明'],
    ['前端框架', 'React 18 + TypeScript + Vite', '严格类型检查，零运行时错误'],
    ['样式方案', 'Tailwind CSS v4', '中式传统主题色，思源宋体'],
    ['数据可视化', 'Apache ECharts v6', '力导向图渲染知识图谱'],
    ['后端框架', 'Python 3.13 + FastAPI', '异步高性能，自动 OpenAPI 文档'],
    ['数据库 ORM', 'SQLAlchemy 2.0 + SQLite', '声明式模型，便携单文件数据库'],
    ['AI 对话', 'DeepSeek-V4-Pro', 'OpenAI 兼容接口，SSE 流式 + 思维链'],
    ['图像识别', 'PyTorch + MobileNetV3', '本地 CPU 推理（框架就绪）'],
    ['认证', 'JWT + bcrypt', '无状态认证，密码安全哈希'],
    ['开发工具', 'Git + VS Code + Swagger UI', '版本控制 + 可视化调试'],
]
add_table(slide, Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.5), len(data), 3, data, col_widths=[Inches(2.0), Inches(5.0), Inches(4.7)])


# ═══════════════════════════════════════════════
# PAGE 6: 三大核心功能
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '三大核心功能', 'Core Features')
add_page_number(slide, 7)
features = [
    ('🩺', 'AI 模拟问诊', '扮演资深中医名家\n多轮望闻问切 → 辨证论治报告\nDeepSeek流式推理 + 思维链过程', TCM_RED),
    ('🌿', '草药识别', '上传药材图片\nMobileNetV3分类 + 数据库查询\nDeepSeek智能补充药理数据', TCM_GREEN),
    ('🕸️', '知识图谱', '症状→证型→方剂→中药\n97个节点 · 138条关系连线\nECharts力导向图交互', TCM_GOLD),
]
for i, (icon, title, desc, color) in enumerate(features):
    x = Inches(0.6 + i*4.2)
    add_rect(slide, x, Inches(2.0), Inches(3.9), Inches(5.0), color)
    add_text_box(slide, x+Inches(0.3), Inches(2.2), Inches(3.3), Inches(0.8), f'{icon}  {title}', font_size=28, color=WHITE, bold=True)
    add_text_box(slide, x+Inches(0.3), Inches(3.2), Inches(3.3), Inches(3.5), desc, font_size=16, color=TCM_CARD)


# ═══════════════════════════════════════════════
# PAGE 7: 数据库设计
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '数据库设计', 'Database — SQLite + SQLAlchemy ORM')
add_page_number(slide, 8)
db_data = [
    ['表名', '字段', '说明'],
    ['users', 'id, username, password_hash, created_at', '学生注册登录，bcrypt加密'],
    ['chat_sessions', 'id, user_id→users, title, created_at', '问诊会话记录'],
    ['chat_messages', 'id, session_id→sessions, sender,\ncontent, reasoning_content, created_at', '对话明细 + 思维链存储'],
    ['herbs', 'id, name(unique), properties,\nmeridian_entry, functions, typical_formulas', '草药字典，AI动态扩充'],
    ['kg_nodes', 'id, name, label\n(herb/formula/disease/symptom)', '知识图谱节点'],
    ['kg_links', 'id, source_id→kg_nodes,\ntarget_id→kg_nodes, relation_type', '知识图谱关系连线'],
]
add_table(slide, Inches(0.5), Inches(1.4), Inches(12.3), Inches(5.6), len(db_data), 3, db_data, col_widths=[Inches(2.7), Inches(4.8), Inches(4.8)])


# ═══════════════════════════════════════════════
# PAGE 8: AI问诊核心流程
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, 'AI 模拟问诊 — 核心流程', 'Simulated Consultation Flow')
add_page_number(slide, 9)
steps = [
    ('1', '学生输入\n初步症状', TCM_BROWN), ('→', '', WHITE),
    ('2', 'FastAPI\n组装上下文\n+ 中医角色', TCM_RED), ('→', '', WHITE),
    ('3', 'DeepSeek\n望闻问切\n多轮追问', TCM_GOLD), ('→', '', WHITE),
    ('4', '辨证论治\n报告输出\n+ 方剂推荐', TCM_GREEN),
]
for i, (text, desc, color) in enumerate(steps):
    x = Inches(0.6 + i*1.9)
    if text == '→': add_text_box(slide, x, Inches(3.0), Inches(1), Inches(1), '→', font_size=36, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
    else:
        add_rect(slide, x, Inches(2.5), Inches(1.7), Inches(2.0), color)
        add_text_box(slide, x+Inches(0.1), Inches(2.7), Inches(1.5), Inches(1.5), f'{desc}', font_size=14, color=WHITE, align=PP_ALIGN.CENTER)
        add_text_box(slide, x+Inches(0.1), Inches(4.2), Inches(1.5), Inches(0.4), text, font_size=24, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_rect(slide, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.8), TCM_CARD)
add_multi_text(slide, Inches(1.0), Inches(5.3), Inches(11.3), Inches(1.6), [
    ('System Prompt 关键设计', 16, TCM_RED, True),
    ('Role: 资深中医名家 | 交互: 每次追问1-2个望闻问切问题 | 轮次: 3-4轮 | 输出: 辨证论治报告（主诉、病机、治则、方剂、调护）', 13, TCM_BROWN),
    ('技术实现: 前端→POST JSON→FastAPI→OpenAI SDK→DeepSeek SSE Stream→逐字渲染对话气泡', 13, TCM_LIGHT),
])


# ═══════════════════════════════════════════════
# PAGE 9: AI问诊效果展示
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, 'AI 问诊 — 效果展示', 'Consultation Demo')
add_page_number(slide, 10)
add_rect(slide, Inches(0.8), Inches(1.4), Inches(6.0), Inches(5.5), TCM_CARD)
add_multi_text(slide, Inches(1.0), Inches(1.5), Inches(5.6), Inches(5.3), [
    ('📋 问诊示例：头痛发热', 18, TCM_RED, True), ('', 8, TCM_BROWN),
    ('👤 学生：病人头痛发热，恶风出汗，鼻鸣干呕', 14, TCM_BROWN), ('', 6, TCM_BROWN),
    ('🧑‍⚕️ 中医师：请描述舌苔的颜色、厚薄及舌体的形态特征，同时告知脉象的大致情况（浮沉、快慢、有力无力）。', 14, TCM_GREEN), ('', 6, TCM_BROWN),
    ('👤 学生：舌淡苔薄白，脉浮缓', 14, TCM_BROWN), ('', 6, TCM_BROWN),
    ('🧑‍⚕️ 中医师：【辨证论治报告】', 14, TCM_GREEN, True),
    ('  • 证型：风寒表虚证（太阳中风证）', 13, TCM_BROWN),
    ('  • 治则：解肌发表，调和营卫', 13, TCM_BROWN),
    ('  • 方剂：桂枝汤（桂枝 白芍 生姜 大枣 甘草）', 13, TCM_BROWN),
    ('  • 调护：温服后饮热稀粥，覆被取微汗', 13, TCM_BROWN),
])
add_rect(slide, Inches(7.2), Inches(1.4), Inches(5.5), Inches(5.5), TCM_BROWN)
add_multi_text(slide, Inches(7.5), Inches(1.6), Inches(4.9), Inches(5.2), [
    ('功能亮点', 22, WHITE, True), ('', 10, WHITE),
    ('✅ 多轮追问', 16, TCM_GOLD, True), ('  不一次性输出，严格按望闻问切顺序追问', 14, TCM_CARD), ('', 10, WHITE),
    ('✅ 思维链可视化', 16, TCM_GOLD, True), ('  可展开查看 DeepSeek 推理过程', 14, TCM_CARD), ('', 10, WHITE),
    ('✅ 流式输出 (SSE)', 16, TCM_GOLD, True), ('  逐字显示AI回复，打字机效果', 14, TCM_CARD), ('', 10, WHITE),
    ('✅ 会话持久化', 16, TCM_GOLD, True), ('  所有对话历史存入SQLite，随时回看', 14, TCM_CARD), ('', 10, WHITE),
    ('✅ 历史会话管理', 16, TCM_GOLD, True), ('  左侧栏切换不同问诊记录', 14, TCM_CARD),
])


# ═══════════════════════════════════════════════
# PAGE 10: 草药识别流程
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '草药识别 — 混合工作流', 'Herb Recognition Pipeline')
add_page_number(slide, 11)
flow_steps = [
    ('📷\n上传图片', TCM_BROWN), ('→', WHITE),
    ('🧠\nMobileNetV3\n分类预测', TCM_RED), ('→', WHITE),
    ('🔍\n数据库\n查询匹配', TCM_GOLD), ('→', WHITE),
    ('📦\n返回\n草药详情', TCM_GREEN),
]
for i, (text, color) in enumerate(flow_steps):
    x = Inches(0.6 + i*1.9)
    if text == '→': add_text_box(slide, x, Inches(2.5), Inches(1), Inches(1), '→', font_size=36, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
    else:
        add_rect(slide, x, Inches(2.0), Inches(1.7), Inches(1.8), color)
        add_text_box(slide, x+Inches(0.1), Inches(2.2), Inches(1.5), Inches(1.4), text, font_size=14, color=WHITE, align=PP_ALIGN.CENTER)
add_rect(slide, Inches(0.8), Inches(4.3), Inches(5.5), Inches(2.6), TCM_GREEN)
add_multi_text(slide, Inches(1.1), Inches(4.4), Inches(5.0), Inches(2.4), [
    ('✅ 库内命中 → 直接返回', 18, WHITE, True),
    ('  • 四气五味  • 归经信息  • 功效主治  • 经典方剂', 15, TCM_CARD),
])
add_rect(slide, Inches(7.0), Inches(4.3), Inches(5.5), Inches(2.6), TCM_RED)
add_multi_text(slide, Inches(7.3), Inches(4.4), Inches(5.0), Inches(2.4), [
    ('🔄 未命中 → DeepSeek 生成并入库', 18, WHITE, True),
    ('  • AI 生成结构化草药信息  • 写入 herbs 表持久化', 15, TCM_CARD),
    ('  • 💡 "越用越聪明"的动态知识库', 15, TCM_GOLD, True),
])
add_text_box(slide, Inches(2), Inches(1.4), Inches(9.3), Inches(0.3), '当前使用占位分类器，MobileNetV3 模型训练框架已就绪，可随时接入真实草药数据集', font_size=12, color=TCM_LIGHT, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
# PAGE 11: 知识图谱构建
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '知识图谱 — 辨证论治关系全景', 'Knowledge Graph')
add_page_number(slide, 12)
add_rect(slide, Inches(0.8), Inches(1.4), Inches(5.5), Inches(2.5), TCM_CARD)
add_multi_text(slide, Inches(1.0), Inches(1.5), Inches(5.1), Inches(2.3), [
    ('数据来源', 20, TCM_RED, True), ('', 8, TCM_BROWN),
    ('📄 herbs.json — 20味常用中药', 16, TCM_BROWN),
    ('📄 formulas.json — 12首经典方剂', 16, TCM_BROWN),
    ('📄 syndromes.json — 11种中医证型', 16, TCM_BROWN),
    ('📄 symptom_syndrome_map.json — 54条症状-证型映射', 16, TCM_BROWN),
    ('📄 seed_kg.py — 一键自动构建图谱', 16, TCM_BROWN),
])
add_rect(slide, Inches(7.0), Inches(1.4), Inches(5.5), Inches(2.5), TCM_BROWN)
add_multi_text(slide, Inches(7.3), Inches(1.5), Inches(5.0), Inches(2.3), [
    ('图谱规模', 20, WHITE, True), ('', 12, WHITE),
    ('节点总数：97  关系总数：138', 28, TCM_GOLD, True),
    ('  🟤 症状54  🟢 证型11  🟡 方剂12  🔴 中药20', 16, TCM_CARD),
    ('  关系类型：症状-证型 · 证型-方剂 · 中药-方剂', 16, TCM_CARD),
])
add_rect(slide, Inches(0.8), Inches(4.3), Inches(11.7), Inches(2.8), TCM_CARD)
add_multi_text(slide, Inches(1.0), Inches(4.4), Inches(11.3), Inches(2.6), [
    ('三种关系形成完整辨证链路', 20, TCM_RED, True), ('', 10, TCM_BROWN),
    ('1. 症状 ──[表现为]──→ 证型    例：食欲不振 → 脾胃气虚证', 16, TCM_BROWN),
    ('2. 证型 ──[对应方剂]──→ 方剂    例：脾胃气虚证 → 四君子汤', 16, TCM_BROWN),
    ('3. 中药 ──[组成药方(君/臣/佐/使)]──→ 方剂    例：人参(君)→四君子汤', 16, TCM_BROWN),
    ('', 8, TCM_BROWN),
    ('前端渲染：ECharts v6 力导向图 | 支持拖拽/缩放/悬停详情 | 图例分类筛选', 14, TCM_LIGHT),
])


# ═══════════════════════════════════════════════
# PAGE 12: 前端设计
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '前端设计', 'Frontend — React + Tailwind + ECharts')
add_page_number(slide, 13)
add_multi_text(slide, Inches(0.8), Inches(1.4), Inches(6.0), Inches(5.5), [
    ('视觉风格：中式传统', 22, TCM_RED, True), ('', 8, TCM_BROWN),
    ('🎨 配色：暖米底(#F5F0E8) + 朱砂红(#C43D3D)', 16, TCM_BROWN),
    ('  深棕(#3C2415) + 金色(#B8860B) 点缀', 14, TCM_LIGHT), ('', 6, TCM_BROWN),
    ('📝 字体：Google Fonts 思源宋体  Noto Serif SC 400-900', 16, TCM_BROWN), ('', 6, TCM_BROWN),
    ('🖼️ 纹理：CSS 水墨渐变背景  radial-gradient 模拟墨迹效果', 16, TCM_BROWN), ('', 6, TCM_BROWN),
    ('📐 布局：顶部导航 + 内容区  4页面路由切换', 16, TCM_BROWN), ('', 12, TCM_BROWN),
    ('组件化架构', 22, TCM_RED, True),
    ('  Layout | SessionList | ChatWindow | MessageBubble', 14, TCM_BROWN),
    ('  ChatInput | ImageUpload | HerbCard | KnowledgeGraph', 14, TCM_BROWN),
])
add_rect(slide, Inches(7.2), Inches(1.4), Inches(5.5), Inches(5.5), TCM_BROWN)
add_multi_text(slide, Inches(7.5), Inches(1.5), Inches(5.0), Inches(5.3), [
    ('关键技术实现', 20, WHITE, True), ('', 8, WHITE),
    ('🔐 JWT 认证', 18, TCM_GOLD, True),
    ('  axios拦截器自动注入Bearer Token  401自动跳转登录页', 14, TCM_CARD), ('', 6, WHITE),
    ('📡 SSE 流式渲染', 18, TCM_GOLD, True),
    ('  fetch + ReadableStream 解析  逐chunk更新 → 打字机效果', 14, TCM_CARD), ('', 6, WHITE),
    ('🧠 思维链折叠', 18, TCM_GOLD, True),
    ('  DeepSeek reasoning_content 可展开查看推理过程', 14, TCM_CARD), ('', 6, WHITE),
    ('🕸️ ECharts 原生渲染', 18, TCM_GOLD, True),
    ('  echarts.init() 直接调用  useRef + useEffect 生命周期', 14, TCM_CARD),
])


# ═══════════════════════════════════════════════
# PAGE 13: API接口设计
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, 'API 接口设计', 'RESTful API — 10 Endpoints')
add_page_number(slide, 14)
api_data = [
    ['方法', '路径', '认证', '功能'],
    ['POST', '/api/auth/register', '-', '用户注册 → JWT'],
    ['POST', '/api/auth/login', '-', '用户登录 → JWT'],
    ['POST', '/api/chat/session', 'JWT', '创建问诊会话'],
    ['GET', '/api/chat/sessions', 'JWT', '我的会话列表'],
    ['POST', '/api/chat/message', 'JWT', '发送消息 → SSE流式AI回复'],
    ['GET', '/api/chat/session/{id}/messages', 'JWT', '查看历史消息'],
    ['POST', '/api/herb/recognize', '-', '上传图片 → 草药识别'],
    ['GET', '/api/kg/graph', '-', '知识图谱数据'],
    ['GET', '/api/health', '-', '健康检查'],
    ['GET', '/', '-', '服务信息'],
]
add_table(slide, Inches(0.5), Inches(1.4), Inches(12.3), Inches(5.5), len(api_data), 4, api_data, col_widths=[Inches(1.5), Inches(5.0), Inches(1.5), Inches(4.3)])


# ═══════════════════════════════════════════════
# PAGE 14: 项目亮点与创新
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '项目亮点与创新', 'Highlights & Innovations')
add_page_number(slide, 15)
highlights = [
    ('🧠', '思维链可视化', 'DeepSeek-V4-Pro 推理过程\n可展开查看，教学价值高', TCM_RED),
    ('🔄', '动态知识库', 'AI自动扩充草药数据\n"越用越聪明"的数据库', TCM_GOLD),
    ('🔗', '完整辨证链路', '症状→证型→方剂→中药\n四层关系全打通', TCM_GREEN),
    ('⚡', 'SSE流式交互', '逐字实时显示AI回复\n打字机效果，体验流畅', TCM_RED),
    ('🔐', '安全认证体系', 'bcrypt密码哈希+JWT\n无状态认证，防伪造', TCM_BROWN),
    ('🎨', '中式视觉设计', '暖米色+水墨纹理+朱砂红\n思源宋体，古典与现代结合', TCM_GOLD),
]
for i, (icon, title, desc, color) in enumerate(highlights):
    col, row = i%3, i//3
    x, y = Inches(0.8 + col*4.1), Inches(1.5 + row*3.0)
    add_rect(slide, x, y, Inches(3.8), Inches(2.6), color)
    add_text_box(slide, x+Inches(0.2), y+Inches(0.2), Inches(3.4), Inches(0.6), f'{icon}  {title}', font_size=22, color=WHITE, bold=True)
    add_text_box(slide, x+Inches(0.2), y+Inches(1.0), Inches(3.4), Inches(1.4), desc, font_size=16, color=TCM_CARD)


# ═══════════════════════════════════════════════
# PAGE 15: 总结与展望
# ═══════════════════════════════════════════════
slide = new_slide()
add_title_bar(slide, '总结与展望', 'Summary & Future Work')
add_page_number(slide, 16)
add_rect(slide, Inches(0.8), Inches(1.4), Inches(5.8), Inches(5.5), TCM_GREEN)
add_multi_text(slide, Inches(1.1), Inches(1.5), Inches(5.3), Inches(5.3), [
    ('✅ 已完成', 24, WHITE, True), ('', 10, WHITE),
    ('☑ FastAPI 后端（10个端点 + 6张数据表）', 18, WHITE),
    ('☑ React 前端（4个页面 + 8个组件）', 18, WHITE),
    ('☑ DeepSeek AI 流式问诊 + 思维链', 18, WHITE),
    ('☑ 草药识别框架（MobileNetV3占位就绪）', 18, WHITE),
    ('☑ 知识图谱（97节点 · 138连线）', 18, WHITE),
    ('☑ JWT 认证 + 中式 UI', 18, WHITE),
    ('☑ 自动化种子脚本 + 一键启动', 18, WHITE),
])
add_rect(slide, Inches(7.0), Inches(1.4), Inches(5.5), Inches(5.5), TCM_RED)
add_multi_text(slide, Inches(7.3), Inches(1.5), Inches(4.9), Inches(5.3), [
    ('🔮 后续展望', 24, WHITE, True), ('', 10, WHITE),
    ('☐ MobileNetV3 真实草药数据集训练', 17, WHITE),
    ('☐ 移动端响应式适配', 17, WHITE),
    ('☐ 更多中药/方剂数据扩充', 17, WHITE),
    ('☐ 语音输入症状（ASR集成）', 17, WHITE),
    ('☐ 方剂配伍禁忌智能校验', 17, WHITE),
    ('☐ 云部署（Docker + Nginx + 域名）', 17, WHITE),
    ('☐ 用户学习进度追踪 / 题库系统', 17, WHITE),
])
add_text_box(slide, Inches(2), Inches(7.0), Inches(9.3), Inches(0.4), '感谢聆听 · 欢迎提问  🙏', font_size=28, color=TCM_RED, bold=True, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'TCM_Platform_PPT.pptx')
prs.save(output_path)
print(f'PPT saved: {output_path}')
print(f'Slides: {len(prs.slides)}')
