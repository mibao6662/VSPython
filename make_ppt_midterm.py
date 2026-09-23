# -*- coding: utf-8 -*-
"""生成「中医药智能问诊与学习平台」中期检查汇报 PPT

结构参照「信息工程综合实训 · 中期检查报告」模板：
  封面 → 目录 → PART1 代表性进展情况 → PART2 项目遇到的问题 → PART3 项目今后的计划
视觉沿用本项目的中式主题（暖米色 / 朱砂红 / 深棕 / 思源宋体）。

口径：所有数字取自代码库与 git 历史实测；药膳与穴位模块如实标注为「规划中、尚未开发」。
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

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, 'docs', 'diagrams')

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
W = prs.slide_width
H = prs.slide_height
TOTAL = 26

# ── 辅助函数 ─────────────────────────────────────────
def add_bg(slide, color=TCM_BG):
    bg = slide.background; fill = bg.fill; fill.solid(); fill.fore_color.rgb = color

def add_rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid(); shape.fill.fore_color.rgb = color; shape.line.fill.background()
    return shape

def add_text_box(slide, left, top, width, height, text, font_size=18, color=TCM_BROWN,
                 bold=False, align=PP_ALIGN.LEFT, font_name='Microsoft YaHei'):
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
        else:
            text = item[0]; size = item[1] if len(item) > 1 else default_size
            color = item[2] if len(item) > 2 else default_color
            bold = item[3] if len(item) > 3 else False
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = text; p.font.size = Pt(size); p.font.color.rgb = color
        p.font.bold = bold; p.font.name = 'Microsoft YaHei'; p.space_after = Pt(5)
    return txBox

def add_table(slide, left, top, width, height, rows, cols, data, col_widths=None,
              fsize=13, hsize=14):
    ts = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = ts.table
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = data[r][c] if r < len(data) and c < len(data[r]) else ''
            for para in cell.text_frame.paragraphs:
                para.font.size = Pt(fsize); para.font.name = 'Microsoft YaHei'
                para.font.color.rgb = TCM_BROWN
                if r == 0:
                    para.font.bold = True; para.font.color.rgb = WHITE; para.font.size = Pt(hsize)
            cell.fill.solid()
            cell.fill.fore_color.rgb = TCM_RED if r == 0 else TCM_CARD
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_top = Emu(20000); cell.margin_bottom = Emu(20000)
    if col_widths:
        for i, w in enumerate(col_widths): table.columns[i].width = w
    return ts

def add_page_number(slide, num):
    add_text_box(slide, Inches(12), Inches(7.02), Inches(1.2), Inches(0.36),
                 f'{num}/{TOTAL}', font_size=10, color=TCM_LIGHT, align=PP_ALIGN.RIGHT)

def add_bottom_bar(slide):
    add_rect(slide, Inches(0), Inches(7.2), W, Inches(0.3), TCM_RED)

def add_title_bar(slide, title, subtitle=None):
    add_rect(slide, Inches(0), Inches(0), W, Inches(1.1), TCM_BROWN)
    add_text_box(slide, Inches(0.8), Inches(0.15), Inches(11), Inches(0.7),
                 title, font_size=29, color=WHITE, bold=True)
    if subtitle:
        add_text_box(slide, Inches(0.8), Inches(0.75), Inches(11), Inches(0.35),
                     subtitle, font_size=13, color=TCM_GOLD)

def new_slide():
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(s); add_bottom_bar(s)
    return s

def add_card(slide, left, top, width, height, title, lines, title_color=TCM_RED):
    add_rect(slide, left, top, width, height, TCM_CARD)
    add_rect(slide, left, top, Inches(0.06), height, title_color)
    add_text_box(slide, left + Inches(0.25), top + Inches(0.14), width - Inches(0.4),
                 Inches(0.4), title, font_size=16, color=TCM_BROWN, bold=True)
    add_multi_text(slide, left + Inches(0.25), top + Inches(0.58), width - Inches(0.4),
                   height - Inches(0.7), lines, default_size=12, default_color=TCM_BROWN)

def add_part_divider(num, title, subtitle):
    """PART 分隔页（对应模板的大号 PART 页）"""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(s, TCM_BROWN)
    add_rect(s, Inches(0), Inches(0), W, Inches(0.12), TCM_GOLD)
    add_text_box(s, Inches(1.2), Inches(1.9), Inches(3.0), Inches(2.2),
                 num, font_size=110, color=TCM_GOLD, bold=True)
    add_text_box(s, Inches(1.5), Inches(4.15), Inches(4.0), Inches(0.5),
                 'PART', font_size=22, color=TCM_LIGHT, bold=True)
    add_rect(s, Inches(4.9), Inches(2.35), Inches(0.05), Inches(2.3), TCM_GOLD)
    add_text_box(s, Inches(5.5), Inches(2.5), Inches(7.0), Inches(1.0),
                 title, font_size=40, color=WHITE, bold=True)
    add_text_box(s, Inches(5.5), Inches(3.7), Inches(7.0), Inches(0.6),
                 subtitle, font_size=15, color=TCM_LIGHT)
    return s

def add_figure_slide(title, subtitle, img_name, caption, num, full_bleed=False):
    """插图页：一张图居中 + 图题。

    full_bleed=True 时省略标题栏，把整页高度让给图——时序图很高，
    在 16:9 页面上本来就会被压小，去掉标题栏能多出约 1 英寸。
    """
    s = new_slide()
    from PIL import Image
    path = os.path.join(DIAG, img_name)
    if full_bleed:
        avail_w, avail_h, top_in = 12.2, 6.25, 0.5
        add_text_box(s, Inches(0.6), Inches(0.12), Inches(12.1), Inches(0.4),
                     title, font_size=17, color=TCM_BROWN, bold=True)
    else:
        add_title_bar(s, title, subtitle)
        avail_w, avail_h, top_in = 11.7, 5.35, 1.32
    iw, ih = Image.open(path).size
    ratio = min(avail_w / iw, avail_h / ih)
    w_in, h_in = iw * ratio, ih * ratio
    left = Inches((13.333 - w_in) / 2)
    s.shapes.add_picture(path, left, Inches(top_in), width=Inches(w_in), height=Inches(h_in))
    add_text_box(s, Inches(0.6), Inches(6.85), Inches(12.1), Inches(0.4),
                 caption, font_size=11, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
    add_page_number(s, num)
    return s


# ═══════════════════════════════════════════════════
# 1 封面
# ═══════════════════════════════════════════════════
s = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s, TCM_BROWN)
add_rect(s, Inches(1.6), Inches(1.75), Inches(10.1), Inches(0.04), TCM_GOLD)
add_rect(s, Inches(1.6), Inches(5.6), Inches(10.1), Inches(0.04), TCM_GOLD)
add_text_box(s, Inches(1.6), Inches(1.95), Inches(10.1), Inches(0.6),
             '中 期 汇 报', font_size=20, color=TCM_GOLD, align=PP_ALIGN.CENTER)
add_text_box(s, Inches(1.6), Inches(2.6), Inches(10.1), Inches(1.1),
             '中医药智能问诊与学习平台', font_size=40, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text_box(s, Inches(1.6), Inches(3.8), Inches(10.1), Inches(0.5),
             '本地算法推理  ·  大模型只做表达', font_size=16, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
add_text_box(s, Inches(1.6), Inches(4.45), Inches(10.1), Inches(0.5),
             '辨证论治  ·  智能问诊  ·  知识图谱  ·  草药识别  ·  学习中心',
             font_size=14, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
add_text_box(s, Inches(1.6), Inches(5.85), Inches(10.1), Inches(0.45),
             '汇报人：姜俊豪  张泽园  许硕  房武  苏宇翔',
             font_size=15, color=TCM_LIGHT, align=PP_ALIGN.CENTER)
add_text_box(s, Inches(1.6), Inches(6.3), Inches(10.1), Inches(0.45),
             '指导老师：束建华  欧阳婷', font_size=15, color=TCM_LIGHT, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════
# 2 目录
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '目 录', 'CONTENTS')
toc = [('1', '代表性进展情况', '阶段性成果：选题分组 / 可行性 / 开发计划 / 需求分析 / 概要设计 / 详细设计'),
       ('2', '项目遇到的问题', '开发过程中遇到的主要问题与解决方式'),
       ('3', '项目今后的计划', '待完成工作、优先级与时间安排')]
for i, (num, title, desc) in enumerate(toc):
    top = Inches(1.7 + i * 1.7)
    add_rect(s, Inches(1.4), top, Inches(10.5), Inches(1.35), TCM_CARD)
    add_rect(s, Inches(1.4), top, Inches(1.35), Inches(1.35), TCM_RED)
    add_text_box(s, Inches(1.4), top + Inches(0.32), Inches(1.35), Inches(0.7),
                 num, font_size=34, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text_box(s, Inches(3.1), top + Inches(0.22), Inches(8.5), Inches(0.5),
                 title, font_size=21, color=TCM_BROWN, bold=True)
    add_text_box(s, Inches(3.1), top + Inches(0.78), Inches(8.5), Inches(0.45),
                 desc, font_size=12, color=TCM_LIGHT)
add_page_number(s, 2)

# ═══════════════════════════════════════════════════
# 3 PART 1 分隔页
# ═══════════════════════════════════════════════════
add_part_divider('1', '代表性进展情况', 'Milestone Progress')

# ═══════════════════════════════════════════════════
# 4 1.1 代表情况概述
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.1  代表情况概述', 'Overview')
add_card(s, Inches(0.8), Inches(1.4), Inches(11.7), Inches(2.5), '已完成', [
    ('■ 完成系统需求分析与总体架构设计，确定「本地为主、AI 为辅」的技术路线。', 14, TCM_BROWN),
    ('■ 完成数据库设计（MySQL 8.4，8 张业务表）与 19 个 RESTful 接口开发。', 14, TCM_BROWN),
    ('■ 完成五大功能模块的开发与联调：本地辨证引擎、AI 模拟问诊、知识图谱、草药识别、学习中心与数据大屏。', 14, TCM_BROWN),
    ('■ 完成后端 58 项单元测试、19 个接口验收与 7 个页面的界面验收。', 14, TCM_BROWN),
    ('■ 完成开发环境配置（Python / MySQL / Node.js）与版本管理（Git）。', 14, TCM_BROWN),
])
add_card(s, Inches(0.8), Inches(4.15), Inches(5.7), Inches(2.5), '当前系统状态', [
    ('■ 功能开发：五个模块全部可用，已通过验收', 13, TCM_GREEN, True),
    ('■ 后端单元测试：58 / 58 通过', 13, TCM_BROWN),
    ('■ 接口验收：19 / 19 通过', 13, TCM_BROWN),
    ('■ 前端类型检查：0 错误', 13, TCM_BROWN),
    ('■ 已修复缺陷：9 项', 13, TCM_BROWN),
], title_color=TCM_GREEN)
add_card(s, Inches(6.8), Inches(4.15), Inches(5.7), Inches(2.5), '尚在进行', [
    ('■ 药膳推荐、穴位推荐两个模块：规划中，尚未开发', 13, TCM_RED, True),
    ('■ 草药识别真实数据集重训：待数据到位', 13, TCM_BROWN),
    ('■ 毕业设计论文与答辩材料：撰写与整理中', 13, TCM_BROWN),
], title_color=TCM_GOLD)
add_page_number(s, 4)

# ═══════════════════════════════════════════════════
# 5 1.2.1 项目选题和分组 + 1.2.2 可行性分析
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2  阶段性成果  ·  选题分组与可行性分析', '1.2.1 Topic & Group  /  1.2.2 Feasibility')
add_card(s, Inches(0.8), Inches(1.32), Inches(5.7), Inches(2.83), '1.2.1  项目选题和分组', [
    ('项目成员：姜俊豪、张泽园、许硕、房武、苏宇翔', 13, TCM_BROWN, True),
    ('（5 人团队，自由组队）', 10.5, TCM_LIGHT),
    ('', 4, TCM_BROWN),
    ('项目选题：中医药智能问诊与学习平台', 14, TCM_RED, True),
    ('', 4, TCM_BROWN),
    ('■ 选题依据：辨证论治抽象、识药门槛高、知识体系庞杂，', 11.5, TCM_BROWN),
    ('  学生缺乏安全可重复的问诊实践场景。', 11.5, TCM_BROWN),
    ('使用工具：Word', 10.5, TCM_LIGHT),
])
add_card(s, Inches(6.8), Inches(1.32), Inches(5.7), Inches(2.83), '1.2.2  可行性分析', [
    ('■ 技术可行性：技术栈均为成熟开源方案；大模型', 11.5, TCM_BROWN),
    ('  通过 API 调用；识别模型选用轻量 CNN，可 CPU 运行。', 11.5, TCM_BROWN),
    ('■ 经济可行性：全部软件开源或提供免费额度，', 11.5, TCM_BROWN),
    ('  无额外软硬件采购成本。', 11.5, TCM_BROWN),
    ('■ 操作可行性：浏览器访问的 Web 应用，无需安装', 11.5, TCM_BROWN),
    ('  客户端，交互方式符合学生使用习惯。', 11.5, TCM_BROWN),
    ('使用工具：Word', 10.5, TCM_LIGHT),
], title_color=TCM_GOLD)
add_card(s, Inches(0.8), Inches(4.32), Inches(11.7), Inches(2.38), '选题定位与技术路线', [
    ('■ 定位：把「症状 → 证型 → 方剂 → 中药」四层关系做成可交互、可解释的学习工具。', 13, TCM_BROWN),
    ('■ 技术路线：本地为主、AI 为辅 —— 辨证、图算法、图像识别由本地算法完成；', 13, TCM_RED, True),
    ('   大语言模型仅承担自然语言表达与未知样本兜底。', 13, TCM_RED, True),
    ('■ 由此得到两个性质：可解释（结论可追溯到具体规则）、可离线（外部服务不可用时仍能运行）。', 13, TCM_BROWN),
], title_color=TCM_GREEN)
add_page_number(s, 5)

# ═══════════════════════════════════════════════════
# 6 1.2.3 开发计划（概述）
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.3  开发计划', 'Development Plan')
add_card(s, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), '开发计划要点', [
    ('■ 安装开发工具并配置环境', 12, TCM_BROWN),
    ('  Python 3.13 / MySQL 8.4 / Node.js', 11, TCM_LIGHT),
    ('', 5, TCM_BROWN),
    ('■ 确定项目实现范围', 12, TCM_BROWN),
    ('  主要功能点、性能点、接口列表', 11, TCM_LIGHT),
    ('', 5, TCM_BROWN),
    ('■ 确定项目使用对象', 12, TCM_BROWN),
    ('  中医专业学生（学习）、授课教师（演示）', 11, TCM_LIGHT),
    ('', 5, TCM_BROWN),
    ('■ 项目组织分配与说明', 12, TCM_BROWN),
    ('  设项目管理组、质量保证组、配置管理组、', 11, TCM_LIGHT),
    ('  软件组（详见下一页职责表）', 11, TCM_LIGHT),
    ('', 5, TCM_BROWN),
    ('■ 制定项目生命周期并说明', 12, TCM_BROWN),
    ('■ 明确规范、方法与标准', 12, TCM_BROWN),
    ('■ 明确工作产品、任务规模与工作量估计', 12, TCM_BROWN),
])
add_card(s, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.2), '开发规范与方法', [
    ('■ 版本管理', 13, TCM_RED, True),
    ('  全程使用 Git，按功能分支开发、', 11, TCM_BROWN),
    ('  合并前经代码审查与测试', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 接口先行', 13, TCM_RED, True),
    ('  前后端按接口约定并行开发，', 11, TCM_BROWN),
    ('  FastAPI 自动生成接口文档', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 测试驱动', 13, TCM_RED, True),
    ('  核心算法先写测试再实现，', 11, TCM_BROWN),
    ('  累计 58 项单元测试', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 文档同步', 13, TCM_RED, True),
    ('  设计规格 → 实现 → 测试报告 → 论文，', 11, TCM_BROWN),
    ('  逐阶段留档', 11, TCM_BROWN),
], title_color=TCM_GOLD)
add_page_number(s, 6)

# ═══════════════════════════════════════════════════
# 7 1.2.3 项目组织角色职责表
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.3  开发计划 · 项目组织角色职责表', 'Roles & Responsibilities')
add_table(s, Inches(0.7), Inches(1.35), Inches(11.9), Inches(5.4), 5, 3, [
    ['项目组织单元', '成员', '主要职责'],
    ['项目管理组', '姜俊豪、张泽园',
     '规划、组织、控制、执行，监督整个项目的执行进度以及各阶段任务分配。'],
    ['质量保证组', '许硕、房武',
     '许硕：筛选中医药知识数据来源（《中国药典》《中医体质分类与判定》《经络腧穴学》等），保证平台中医药内容的正确性与权威性。\n'
     '房武：核实和整理对应的中药、方剂、药膳、穴位等知识数据，将其结构化、组织化，并负责软件测试工作。'],
    ['配置管理组', '苏宇翔',
     '记录、跟踪和控制系统中各种配置项的属性、变更和关联关系，以确保系统在不同阶段和环境中的配置一致性、稳定性和可追溯性。'],
    ['软件组', '张泽园、姜俊豪、许硕、房武',
     '张泽园：用户需求收集与调研并规范化；设计前端框架，编写前端代码（问诊、识药、图谱、药膳、穴位页面）。\n'
     '姜俊豪：系统整体架构与技术选型，建立前后端接口，保证各模块链接与数据流转；负责知识图谱搭建。\n'
     '许硕：编写后端业务逻辑代码（智能问诊规则引擎、药膳与穴位推荐接口）。\n'
     '房武：数据库设计与实现，中药识别模块后端代码及数据管理接口。'],
], col_widths=[Inches(1.9), Inches(2.6), Inches(7.4)], fsize=10, hsize=12)
add_text_box(s, Inches(0.7), Inches(6.85), Inches(11.9), Inches(0.35),
             '说明：药膳、穴位及对应推荐接口属规划内容，当前系统尚未开发（详见 2 节问题与 3 节计划）。',
             font_size=10, color=TCM_LIGHT)
add_page_number(s, 7)

# ═══════════════════════════════════════════════════
# 8 1.2.3 项目生命周期
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.3  开发计划 · 项目生命周期', 'Project Lifecycle')
phases = [
    ('阶段一', '需求分析与架构设计', '需求调研、可行性分析、总体架构与技术选型', TCM_RED),
    ('阶段二', '数据层与算法层', '数据库设计、规则表辨证引擎、图算法、知识图谱构建', TCM_GOLD),
    ('阶段三', '接口层与前端', '19 个 RESTful 接口、7 个前端页面、可视化实现', TCM_GREEN),
    ('阶段四', '联调与测试', '前后端联调、58 项单元测试、接口验收、缺陷修复', TCM_LIGHT),
    ('阶段五', '文档与答辩准备', '论文、测试报告、部署文档、答辩材料', TCM_RED),
]
for i, (ph, name, detail, color) in enumerate(phases):
    top = Inches(1.45 + i * 1.06)
    add_rect(s, Inches(0.8), top, Inches(11.7), Inches(0.92), TCM_CARD)
    add_rect(s, Inches(0.8), top, Inches(0.07), Inches(0.92), color)
    add_text_box(s, Inches(1.05), top + Inches(0.1), Inches(1.3), Inches(0.4), ph, font_size=15, color=color, bold=True)
    add_text_box(s, Inches(2.45), top + Inches(0.12), Inches(3.6), Inches(0.4), name, font_size=15, color=TCM_BROWN, bold=True)
    add_text_box(s, Inches(6.15), top + Inches(0.18), Inches(6.2), Inches(0.6), detail, font_size=11.5, color=TCM_LIGHT)
add_text_box(s, Inches(0.8), Inches(6.85), Inches(11.7), Inches(0.35),
             '生命周期按「设计 → 实现 → 审查 → 修复」迭代推进，每一阶段完成后进入下一阶段并留档。',
             font_size=11, color=TCM_LIGHT)
add_page_number(s, 8)

# ═══════════════════════════════════════════════════
# 9 1.2.3 工作量估计
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.3  开发计划 · 估计工作产品、任务规模和工作量', 'Work Products & Effort')
add_table(s, Inches(0.8), Inches(1.35), Inches(5.8), Inches(3.0), 6, 2, [
    ['工作产品', '规模（实测）'],
    ['后端代码', '约 3227 行（32 个 Python 文件）'],
    ['前端代码', '约 2169 行（27 个 TS/TSX 文件）'],
    ['后端测试', '约 991 行，58 项用例（13 个文件）'],
    ['数据库', 'MySQL 8.4，8 张表'],
    ['接口 / 页面', '19 个接口 / 7 个页面'],
], col_widths=[Inches(2.3), Inches(3.5)], fsize=11, hsize=12)
add_card(s, Inches(6.9), Inches(1.35), Inches(5.6), Inches(3.0), '工作量分布（按阶段，估算）', [
    ('■ 需求与架构设计           约 10%', 12, TCM_BROWN),
    ('■ 数据层与算法层           约 25%', 12, TCM_BROWN),
    ('■ 接口层与前端             约 30%', 12, TCM_BROWN),
    ('■ 联调、测试与缺陷修复     约 20%', 12, TCM_BROWN),
    ('■ 文档与答辩材料           约 15%', 12, TCM_BROWN),
    ('', 5, TCM_BROWN),
    ('合计 100%（按提交分布与工时记录整理）', 10, TCM_LIGHT),
], title_color=TCM_GOLD)
add_card(s, Inches(0.8), Inches(4.6), Inches(11.7), Inches(2.05), '规模统计口径', [
    ('■ 代码与测试行数：`find` + `wc -l` 实测（后端不含 tests/、缓存与模型目录；前端为 src 下 .ts/.tsx）。', 11, TCM_BROWN),
    ('■ 工作量分布为**估算值**：依据 git 提交分布（合计 50 次提交，集中于第 37～39 周）与各阶段实际工作内容划分，非精确工时统计。', 11, TCM_RED),
], title_color=TCM_RED)
add_page_number(s, 9)

# ═══════════════════════════════════════════════════
# 10 1.2.3 项目计划进度
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.3  开发计划 · 项目计划进度', 'Schedule')
add_table(s, Inches(0.7), Inches(1.35), Inches(11.9), Inches(4.3), 6, 4, [
    ['阶段', '计划内容', '时间（周）', '实际进展'],
    ['阶段一', '需求分析与架构设计', '第 24～27 周', '已完成'],
    ['阶段二', '数据层与算法层：数据库、辨证引擎、图算法', '第 37 周', '已完成'],
    ['阶段三', '接口层与前端：19 接口、7 页面', '第 37～38 周', '已完成'],
    ['阶段四', '联调、测试与缺陷修复', '第 38 周', '已完成'],
    ['阶段五', '文档与答辩准备（含药膳/穴位模块）', '第 39 周～', '进行中'],
], col_widths=[Inches(1.3), Inches(5.9), Inches(2.3), Inches(2.4)], fsize=11, hsize=12)
add_card(s, Inches(0.7), Inches(5.72), Inches(11.9), Inches(1.12), '进度说明', [
    ('■ 上表周次取自实际开发记录（Git 提交分布：共 50 次提交，2026-06-09 起，集中于第 37～39 周）。', 10.5, TCM_BROWN),
    ('■ 阶段五仍在进行：药膳与穴位推荐模块属规划内容尚未开发，论文与答辩材料撰写中。', 10.5, TCM_RED),
], title_color=TCM_GOLD)
add_page_number(s, 10)

# ═══════════════════════════════════════════════════
# 11 1.2.4 需求分析（概述）
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.4  需求分析', 'Requirements Analysis')
add_card(s, Inches(0.8), Inches(1.4), Inches(11.7), Inches(1.5), '分析过程', [
    ('先对系统进行简单介绍，明确总目标，并分析功能目标与性能目标；分析信息系统需求结构并进行说明；', 12, TCM_BROWN),
    ('分析功能需求并作出功能模型；对系统进行性能分析与风险分析，提出遗留问题；根据老师意见对各功能详细说明，形成需求分析报告。', 12, TCM_BROWN),
    ('使用工具：Word、亿图图示', 11, TCM_LIGHT),
])
add_card(s, Inches(0.8), Inches(3.1), Inches(11.7), Inches(3.55), '功能需求总览（五大模块 + 两项规划中）', [
    ('① 本地辨证引擎      症状→证型匹配，纯本地、可解释、可离线                     【已完成】', 13, TCM_GREEN),
    ('② AI 模拟问诊      多轮望闻问切对话；结论由本地引擎产出，AI 只做表达        【已完成】', 13, TCM_GREEN),
    ('③ 知识图谱         症状-证型-方剂-中药关系网络；图谱统计 + 相似方剂推荐      【已完成】', 13, TCM_GREEN),
    ('④ 草药识别         本地 CNN + 置信度门控，视觉大模型兜底                    【已完成】', 13, TCM_GREEN),
    ('⑤ 学习中心与数据大屏  收藏 / 学习轨迹 / 个人统计 + 平台数据可视化            【已完成】', 13, TCM_GREEN),
    ('⑥ 药膳推荐         按证型推荐药膳食疗方案                                  【规划中，尚未开发】', 13, TCM_RED),
    ('⑦ 穴位推荐         按证型推荐穴位与操作方法                                【规划中，尚未开发】', 13, TCM_RED),
], title_color=TCM_RED)
add_page_number(s, 11)

# ═══════════════════════════════════════════════════
# 12 1.2.4 功能需求结构
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.4  需求分析 · 功能需求结构', 'Functional Structure')
add_card(s, Inches(0.8), Inches(1.4), Inches(11.7), Inches(2.3), '用户角色', [
    ('■ 学生（主要用户）：注册登录后使用问诊、辨证、识药、图谱、学习中心；未登录可浏览辨证与识别。', 12, TCM_BROWN),
    ('■ 演示/评审者：可访问数据大屏与图谱，查看平台运行数据。', 12, TCM_BROWN),
    ('■ 系统管理员：当前通过数据库直连维护静态知识数据（未开发独立后台）。', 12, TCM_LIGHT),
])
add_card(s, Inches(0.8), Inches(3.9), Inches(11.7), Inches(2.75), '非功能需求', [
    ('■ 可用性：核心功能（辨证、图算法、本地识别）支持离线运行，不依赖外部网络。', 13, TCM_BROWN),
    ('■ 可解释性：辨证与图算法结果可追溯至具体规则或数据结构，而非黑盒输出。', 13, TCM_RED, True),
    ('■ 性能：图谱统计与相似方剂推荐采用缓存机制，避免重复计算。', 13, TCM_BROWN),
    ('■ 数据一致性：多步写入保证事务原子性；收藏表设联合唯一约束防重复。', 13, TCM_BROWN),
    ('■ 安全性：密码 bcrypt 哈希；受保护接口校验身份与资源归属，防越权访问。', 13, TCM_BROWN),
], title_color=TCM_GREEN)
add_page_number(s, 12)

# ═══════════════════════════════════════════════════
# 13 1.2.4 用例与风险
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.4  需求分析 · 性能分析与风险分析', 'Performance & Risk')
add_card(s, Inches(0.8), Inches(1.4), Inches(5.7), Inches(2.6), '性能目标', [
    ('■ 图谱统计与相似推荐：命中缓存，重复查询不重算', 12, TCM_BROWN),
    ('■ 辨证接口：规则表匹配为纯内存运算，毫秒级返回', 12, TCM_BROWN),
    ('■ 草药识别：同图二次上传由哈希指纹秒级命中', 12, TCM_BROWN),
    ('■ 问诊流式输出：SSE 逐块推送，无需等待整段生成', 12, TCM_BROWN),
])
add_card(s, Inches(6.8), Inches(1.4), Inches(5.7), Inches(2.6), '风险分析与处理策略', [
    ('■ 外部服务不可用 → 本地为主架构，核心功能不受影响', 12, TCM_BROWN),
    ('■ 识别模型精度不足 → 置信度门控 + 视觉大模型兜底', 12, TCM_BROWN),
    ('■ 知识数据不准 → 质量保证组按权威药典核校', 12, TCM_BROWN),
    ('■ 进度延期 → 按优先级排期，先保硬交付（论文/答辩）', 12, TCM_BROWN),
], title_color=TCM_GOLD)
add_card(s, Inches(0.8), Inches(4.2), Inches(11.7), Inches(2.45), '遗留问题（如实记录）', [
    ('■ 药膳与穴位两个模块已纳入需求，但尚未开发——列入今后计划。', 13, TCM_RED, True),
    ('■ 草药识别真实数据集尚未获取，本地模型目前仅覆盖 4 类演示草药。', 13, TCM_BROWN),
    ('■ 学习统计仅记录登录用户行为，未登录操作不计入数据大屏。', 13, TCM_BROWN),
], title_color=TCM_RED)
add_page_number(s, 13)

# ═══════════════════════════════════════════════════
# 14 1.2.5 概要设计（概述）
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.5  概要设计', 'High-Level Design')
add_card(s, Inches(0.8), Inches(1.4), Inches(11.7), Inches(1.55), '设计过程', [
    ('对项目设计原则进行简要说明；对系统进行体系结构设计，包括系统架构设计并画出系统架构图、接口设计、', 12, TCM_BROWN),
    ('系统安全设计（访问控制、数据保护）、系统性能设计、系统功能模块设计并作出相应的功能模块图，形成概要设计报告。', 12, TCM_BROWN),
    ('使用工具：亿图图示、Word', 11, TCM_LIGHT),
])
add_card(s, Inches(0.8), Inches(3.15), Inches(5.7), Inches(3.5), '设计原则', [
    ('① 本地为主、AI 为辅', 13, TCM_RED, True),
    ('   推理在本地算法，大模型只做表达', 11, TCM_BROWN),
    ('', 5, TCM_BROWN),
    ('② 分层解耦', 13, TCM_RED, True),
    ('   表现层 / 应用层 / 数据层职责分明', 11, TCM_BROWN),
    ('', 5, TCM_BROWN),
    ('③ 可解释优先', 13, TCM_RED, True),
    ('   教学场景下能解释「为什么」比精度更重要', 11, TCM_BROWN),
    ('', 5, TCM_BROWN),
    ('④ 数据一致', 13, TCM_RED, True),
    ('   关键写入保证事务原子性', 11, TCM_BROWN),
])
add_card(s, Inches(6.8), Inches(3.15), Inches(5.7), Inches(3.5), '体系结构组成', [
    ('■ 表现层：React 19 + TypeScript + Tailwind + ECharts', 11, TCM_BROWN),
    ('   7 个页面（问诊/辨证/图谱/识药/学习中心/大屏/登录）', 10, TCM_LIGHT),
    ('', 5, TCM_BROWN),
    ('■ 应用层：Python 3.13 + FastAPI', 11, TCM_BROWN),
    ('   路由层 routers/  ·  算法层 algorithms/  ·  模型层 models/', 10, TCM_LIGHT),
    ('', 5, TCM_BROWN),
    ('■ 数据层：MySQL 8.4（8 张表）', 11, TCM_BROWN),
    ('   外部服务：DeepSeek API（仅表达与兜底）', 10, TCM_LIGHT),
], title_color=TCM_GOLD)
add_page_number(s, 14)

# ═══════════════════════════════════════════════════
# 15 1.2.5 系统技术架构图
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.5  概要设计 · 系统技术架构图', 'Technical Architecture')
add_rect(s, Inches(0.8), Inches(1.35), Inches(7.6), Inches(1.25), TCM_CARD)
add_text_box(s, Inches(1.0), Inches(1.45), Inches(7.2), Inches(0.35),
             '表现层  ·  React 19 + TypeScript + Tailwind + ECharts', font_size=15, color=TCM_BROWN, bold=True)
add_text_box(s, Inches(1.0), Inches(1.85), Inches(7.2), Inches(0.6),
             '问诊 · 辨证论治 · 知识图谱 · 草药识别 · 学习中心 · 数据大屏', font_size=12, color=TCM_LIGHT)
add_rect(s, Inches(0.8), Inches(2.75), Inches(7.6), Inches(1.9), TCM_CARD)
add_text_box(s, Inches(1.0), Inches(2.85), Inches(7.2), Inches(0.35),
             '应用层  ·  Python 3.13 + FastAPI', font_size=15, color=TCM_BROWN, bold=True)
add_multi_text(s, Inches(1.0), Inches(3.25), Inches(7.2), Inches(1.3), [
    ('路由层 routers/    接口定义、鉴权、参数校验', 12, TCM_BROWN),
    ('算法层 algorithms/  辨证引擎、图算法（纯本地，不依赖网络）', 12, TCM_RED, True),
    ('模型层 models/      SQLAlchemy ORM，8 张业务表', 12, TCM_BROWN),
])
add_rect(s, Inches(0.8), Inches(4.8), Inches(7.6), Inches(1.0), TCM_CARD)
add_text_box(s, Inches(1.0), Inches(4.9), Inches(7.2), Inches(0.35),
             '数据层', font_size=15, color=TCM_BROWN, bold=True)
add_text_box(s, Inches(1.0), Inches(5.3), Inches(7.2), Inches(0.4),
             'MySQL 8.4（8 张表）        外部服务：DeepSeek API（仅表达与兜底）', font_size=12, color=TCM_LIGHT)
add_rect(s, Inches(8.7), Inches(1.35), Inches(3.8), Inches(4.45), TCM_RED)
add_text_box(s, Inches(8.95), Inches(1.55), Inches(3.4), Inches(0.5),
             '核心设计原则', font_size=18, color=WHITE, bold=True)
add_multi_text(s, Inches(8.95), Inches(2.15), Inches(3.4), Inches(3.5), [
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
add_page_number(s, 15)

# ═══════════════════════════════════════════════════
# 16 1.2.5 接口设计与安全设计
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.5  概要设计 · 接口设计与系统安全设计', 'Interface & Security Design')
add_card(s, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), '接口设计（19 个 RESTful 接口）', [
    ('■ 用户     2 个   注册 / 登录', 12, TCM_BROWN),
    ('■ 问诊     4 个   会话增查、消息查、SSE 流式发送', 12, TCM_BROWN),
    ('■ 辨证     1 个   症状→证型', 12, TCM_BROWN),
    ('■ 图谱     3 个   图谱数据 / 统计 / 相似方剂推荐', 12, TCM_BROWN),
    ('■ 识别     1 个   图片上传识别', 12, TCM_BROWN),
    ('■ 学习     5 个   收藏增删查、轨迹、个人统计', 12, TCM_BROWN),
    ('■ 大屏     1 个   平台聚合统计', 12, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('设计特点', 13, TCM_RED, True),
    ('■ 辨证与识别采用「可选登录」：未登录可用，', 11, TCM_BROWN),
    ('  登录后自动记录学习轨迹', 11, TCM_BROWN),
    ('■ 收藏与轨迹强制鉴权，且查询一律以', 11, TCM_BROWN),
    ('  当前用户 ID 限定范围，防越权访问', 11, TCM_RED),
])
add_card(s, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.2), '系统安全设计', [
    ('■ 访问控制', 13, TCM_RED, True),
    ('  JWT 无状态令牌，有效期 24 小时；', 11, TCM_BROWN),
    ('  受保护接口经 require_user 校验；', 11, TCM_BROWN),
    ('  个人数据查询按用户 ID 限定范围', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 数据保护', 13, TCM_RED, True),
    ('  密码 bcrypt 加盐哈希存储，不可逆；', 11, TCM_BROWN),
    ('  API Key 从环境变量读取，不写入源码；', 11, TCM_BROWN),
    ('  .env 纳入 .gitignore', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 输入校验', 13, TCM_RED, True),
    ('  Pydantic 模型统一校验请求参数，', 11, TCM_BROWN),
    ('  越界参数返回 422', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 事务一致性', 13, TCM_RED, True),
    ('  业务写入与埋点在同一事务提交；', 11, TCM_BROWN),
    ('  并发冲突捕获后回滚', 11, TCM_BROWN),
], title_color=TCM_GOLD)
add_page_number(s, 16)

# ═══════════════════════════════════════════════════
# 17 1.2.6 详细设计（概述）
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '1.2.6  详细设计', 'Detailed Design')
add_card(s, Inches(0.8), Inches(1.4), Inches(11.7), Inches(1.6), '设计过程', [
    ('首先使用类图清晰描述系统的数据结构与静态关系，具体包括用户、问诊会话、消息明细、草药字典、', 12, TCM_BROWN),
    ('图谱节点、图谱关系、收藏、学习轨迹共 8 个实体类的属性、约束以及类之间的关系；', 12, TCM_BROWN),
    ('其次作出核心业务的功能逻辑交互图（时序图），最终形成详细设计报告。', 12, TCM_BROWN),
    ('使用工具：matplotlib（自绘）、亿图图示', 11, TCM_LIGHT),
])
add_card(s, Inches(0.8), Inches(3.2), Inches(5.7), Inches(3.45), '本次汇报的详细设计图', [
    ('■ 图 1  系统数据模型类图', 13, TCM_RED, True),
    ('   8 个实体、主外键与多重度、约束说明', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 图 2  AI 问诊三段式流程时序图', 13, TCM_RED, True),
    ('   抽取 → 本地推理 → 表达，含 SSE 事件顺序', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 图 3  草药识别多级兜底时序图', 13, TCM_RED, True),
    ('   五级兜底与置信度门控的判定分支', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('（另备：用户登录与 JWT 鉴权时序图）', 10, TCM_LIGHT),
])
add_card(s, Inches(6.8), Inches(3.2), Inches(5.7), Inches(3.45), '图与代码的一致性说明', [
    ('■ 类图中的字段名、主键/唯一键/外键标记', 11, TCM_BROWN),
    ('  取自实际部署的 ORM 模型定义', 11, TCM_BROWN),
    ('■ 时序图中的接口路径、事件名、分支条件', 11, TCM_BROWN),
    ('  取自实际路由实现', 11, TCM_BROWN),
    ('■ 图由脚本生成（`make_diagrams.py`），', 11, TCM_BROWN),
    ('  代码变更后可同步重绘，避免图文不符', 11, TCM_BROWN),
], title_color=TCM_GREEN)
add_page_number(s, 17)

# ═══════════════════════════════════════════════════
# 18-20 详细设计图
# ═══════════════════════════════════════════════════
add_figure_slide('1.2.6  详细设计 · 类图', 'Class Diagram',
                 'class_diagram.png',
                 '图 1  系统数据模型类图：8 个实体及其主外键、多重度与数据约束', 18)
add_figure_slide('1.2.6  详细设计 · 交互图（一）', 'Interaction Diagram — Consultation',
                 'ppt_图2_问诊三段式_精简.png',
                 '图 2  AI 问诊三段式流程时序图：①抽取（翻译）→ ②本地推理 → ③表达（报告完整版见论文）',
                 19)
add_figure_slide('1.2.6  详细设计 · 交互图（二）', 'Interaction Diagram — Herb Recognition',
                 'ppt_图3_草药识别_精简.png',
                 '图 3  草药识别多级兜底时序图：本地模型（置信度门控）→ 哈希缓存 → 视觉大模型（报告完整版见论文）',
                 20)

# ═══════════════════════════════════════════════════
# 21 PART 2 分隔页
# ═══════════════════════════════════════════════════
add_part_divider('2', '项目遇到的问题', 'Problems Encountered')

# ═══════════════════════════════════════════════════
# 22 2. 项目遇到的问题
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '2.  项目遇到的问题', 'Problems & Solutions')
probs = [
    ('环境配置与「用不了」的误判',
     '调试初期出现「AI 问诊用不了」，长时间误以为是代码缺陷；实际是 MySQL 服务与后端进程未启动，且修改 .env 后未重启后端导致配置未生效。',
     '建立启动顺序检查（MySQL → 后端 → 前端）与「改配置必须重启」的约定，并在文档中记录。'),
    ('视觉模型选型踩坑',
     '草药识别最初把图片发给通用对话模型，返回「无法查看图片」。实测对照后确认：通用对话模型不支持图片输入。',
     '拆分配置对话模型与视觉模型，识别走专用视觉模型；并补拒语黑名单，防止「无法识别」被当作药名写库。'),
    ('知识图谱关系被静默跳过',
     '方剂组成引用的药味未建节点，导致「组成药方」关系被跳过——如桑菊饮只剩甘草一味，直接拉偏相似方剂推荐。',
     '为缺失药味补建节点（不动原数据集以免影响识别训练集规模）。修复后节点 99→122、关系 143→175。'),
    ('模型「高置信度地判错」',
     '合成数据训练的模型在真实照片上，4 张测试图置信度均超过 0.88 却全部判错——只看「有没有结果」完全不可靠。',
     '引入置信度门控：置信度 ≥ 0.85 才采纳，否则转视觉大模型兜底。宁可说「不确定」，也不给自信的错误答案。'),
    ('SSE 与数据库会话生命周期不匹配',
     'FastAPI 的数据库会话在请求函数返回时关闭，而流式响应是异步生成器，仍持续产出数据，导致 AI 回复写不进库。',
     '在异步生成器内部创建独立数据库会话，读写完成后再关闭，解决生命周期不匹配。'),
    ('测试曾误写生产数据库',
     '流式落库走的是模块级会话工厂、绕过依赖注入，测试未替换它，导致测试数据写进真实 MySQL。',
     '增加全局测试守卫：默认替换为「被调用即报错」的替身，忘记替换的测试会立刻失败而非静默写库。'),
]
for i, (t, p, s_) in enumerate(probs):
    top = Inches(1.32 + i * 0.95)
    add_rect(s, Inches(0.7), top, Inches(11.9), Inches(0.86), TCM_CARD)
    add_rect(s, Inches(0.7), top, Inches(0.06), Inches(0.86), TCM_RED)
    add_text_box(s, Inches(0.92), top + Inches(0.07), Inches(4.0), Inches(0.32),
                 f'{i+1}. {t}', font_size=12, color=TCM_BROWN, bold=True)
    add_text_box(s, Inches(4.9), top + Inches(0.06), Inches(7.6), Inches(0.78),
                 '问题：' + p + '\n解决：' + s_, font_size=8.5, color=TCM_LIGHT)
add_page_number(s, 22)

# ═══════════════════════════════════════════════════
# 23 PART 3 分隔页
# ═══════════════════════════════════════════════════
add_part_divider('3', '项目今后的计划', 'Future Plan')

# ═══════════════════════════════════════════════════
# 24 3. 项目今后的计划
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '3.  项目今后的计划', 'Work Plan')
add_table(s, Inches(0.7), Inches(1.35), Inches(11.9), Inches(4.35), 7, 4, [
    ['序号', '待完成事项', '工作内容', '时间安排'],
    ['1', '药膳与穴位模块开发', '需求细化、知识数据整理（质量保证组）、接口与页面开发（软件组）', '优先，近期启动'],
    ['2', '草药识别真实数据集重训', '获取真实标注数据集，完成 20 类以上重训，启用为识别主路径', '数据到位后 2～3 周'],
    ['3', '毕业设计论文收尾', '套用学校模板、补充中文参考文献、插入系统截图与图表', '2 周'],
    ['4', '界面确认与边界项清理', '浏览器确认窄屏布局与抽取失败后的提示保留；清理已记录的边界情形', '2～3 天'],
    ['5', '答辩准备', 'PPT 定稿、答辩稿与问答手册演练', '1 周'],
    ['6', '团队协作与文档同步', '保持例行沟通；将前期资料与最终系统对齐，更新各阶段报告', '持续'],
], col_widths=[Inches(0.9), Inches(2.9), Inches(5.8), Inches(2.3)], fsize=10, hsize=12)
add_card(s, Inches(0.7), Inches(5.72), Inches(11.9), Inches(1.12), '排期原则', [
    ('■ 先保硬交付：论文与答辩材料排在前面；模型重训视数据获取情况推进。', 10.5, TCM_BROWN),
    ('■ 未完成项不隐藏：药膳/穴位模块、识别覆盖范围等均已如实记录，并按优先级排入计划。', 10.5, TCM_RED),
], title_color=TCM_GOLD)
add_page_number(s, 24)

# ═══════════════════════════════════════════════════
# 25 团队协作
# ═══════════════════════════════════════════════════
s = new_slide()
add_title_bar(s, '3.  项目今后的计划 · 团队协作与分工', 'Team Collaboration')
add_card(s, Inches(0.8), Inches(1.4), Inches(5.7), Inches(5.2), '协作方式', [
    ('■ 例会制度', 13, TCM_RED, True),
    ('  定期同步进度、计划与问题', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 分工到岗', 13, TCM_RED, True),
    ('  按项目管理 / 质量保证 / 配置管理 /', 11, TCM_BROWN),
    ('  软件四组分线推进', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 版本与配置管理', 13, TCM_RED, True),
    ('  统一 Git 仓库，配置管理组跟踪变更，', 11, TCM_BROWN),
    ('  保证各阶段配置一致可追溯', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 质量把关', 13, TCM_RED, True),
    ('  中医药知识数据由质量保证组按权威', 11, TCM_BROWN),
    ('  药典核校，功能由该组负责测试', 11, TCM_BROWN),
])
add_card(s, Inches(6.8), Inches(1.4), Inches(5.7), Inches(5.2), '后续分工安排', [
    ('■ 药膳与穴位模块', 13, TCM_GOLD, True),
    ('  许硕：知识数据与推荐接口', 11, TCM_BROWN),
    ('  张泽园：药膳、穴位页面', 11, TCM_BROWN),
    ('  房武：数据表设计与数据管理', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 模型重训', 13, TCM_GOLD, True),
    ('  许硕、房武：数据核校与训练评估', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 论文与材料', 13, TCM_GOLD, True),
    ('  姜俊豪、张泽园：统稿与答辩准备', 11, TCM_BROWN),
    ('', 6, TCM_BROWN),
    ('■ 配置与测试', 13, TCM_GOLD, True),
    ('  苏宇翔：配置项跟踪与版本一致性', 11, TCM_BROWN),
], title_color=TCM_GREEN)
add_page_number(s, 25)

# ═══════════════════════════════════════════════════
# 26 感谢聆听
# ═══════════════════════════════════════════════════
s = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(s, TCM_BROWN)
add_rect(s, Inches(2), Inches(2.5), Inches(9.333), Inches(0.04), TCM_GOLD)
add_rect(s, Inches(2), Inches(4.5), Inches(9.333), Inches(0.04), TCM_GOLD)
add_text_box(s, Inches(2), Inches(2.95), Inches(9.3), Inches(1.0),
             '感谢聆听', font_size=44, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text_box(s, Inches(2), Inches(4.05), Inches(9.3), Inches(0.5),
             '恳请各位老师批评指正', font_size=17, color=TCM_GOLD, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════
out = os.path.join(HERE, 'TCM_Platform_中期检查报告.pptx')
prs.save(out)
print(f'[OK] 已生成 {out}（{TOTAL} 页）')
