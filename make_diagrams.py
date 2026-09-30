# -*- coding: utf-8 -*-
"""生成论文用类图与时序图（PNG）

与 docs/diagrams.md 中的 Mermaid 源码一一对应：改图时两处都要改。
输出目录：docs/diagrams/

依赖：matplotlib（中文字体用 微软雅黑/黑体/宋体）
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

# ── 中文字体 ────────────────────────────────────────
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ── 配色（与 PPT / 前端主题一致）─────────────────────
C_RED    = '#C43D3D'
C_BROWN  = '#3C2415'
C_LIGHT  = '#8B7355'
C_GOLD   = '#B8860B'
C_GREEN  = '#5A7A5A'
C_BORDER = '#D4C5B2'
C_CARD   = '#FAF7F0'
C_BG     = '#F5F0E8'

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs', 'diagrams')


# ═══════════════════════════════════════════════════
# 通用绘图工具
# ═══════════════════════════════════════════════════

def new_axes(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    ax.invert_yaxis()               # y 向下增长，便于按阅读顺序排版
    ax.axis('off')
    fig.patch.set_facecolor('white')
    return fig, ax


def box(ax, x, y, w, h, title, lines, accent=C_RED, tsize=11, asize=8.5, zorder=3):
    """带标题栏的矩形（类图用）"""
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                linewidth=1.2, edgecolor=C_BORDER,
                                facecolor=C_CARD, zorder=zorder))
    ax.add_patch(Rectangle((x, y), w, 0.34, facecolor=accent,
                           edgecolor='none', zorder=zorder + 1))
    ax.text(x + w / 2, y + 0.17, title, ha='center', va='center',
            fontsize=tsize, color='white', fontweight='bold', zorder=zorder + 2)
    for i, ln in enumerate(lines):
        ax.text(x + 0.12, y + 0.52 + i * 0.24, ln, ha='left', va='center',
                fontsize=asize, color=C_BROWN, zorder=zorder + 2)


def rel_line(ax, p1, p2, label, style='-|>', color=C_BROWN, lsize=8,
             dashed=False, rad=0.0, lx=None, ly=None):
    """类图关系线（带箭头与多重度标注）"""
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=12,
                                 linewidth=1.1, color=color, zorder=2,
                                 linestyle='--' if dashed else '-',
                                 connectionstyle=f"arc3,rad={rad}",
                                 shrinkA=1, shrinkB=1))
    if label:
        mx = lx if lx is not None else (p1[0] + p2[0]) / 2
        my = ly if ly is not None else (p1[1] + p2[1]) / 2
        ax.text(mx, my, label, ha='center', va='center', fontsize=lsize,
                color=C_LIGHT, zorder=4,
                bbox=dict(boxstyle='round,pad=0.15', facecolor='white',
                          edgecolor='none', alpha=0.9))


def note(ax, x, y, w, text, h=0.5, zorder=6):
    """注释框"""
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                linewidth=0.9, edgecolor=C_GOLD,
                                facecolor='#FFF9E8', zorder=zorder))
    ax.text(x + 0.1, y + h / 2, text, ha='left', va='center',
            fontsize=8, color=C_BROWN, zorder=zorder + 1)


# ═══════════════════════════════════════════════════
# 时序图渲染器（数据驱动，支持 alt / else / end 框）
# ═══════════════════════════════════════════════════

def sequence_diagram(filename, caption, actors, items, fig_w=12.5, fig_h=12,
                     dy_msg=0.62):
    """items 支持的 kind：
       {'kind':'msg','f':i,'t':j,'text':..,'dashed':bool}
       {'kind':'note','over':(i,j),'text':..}     自参与说明（横跨若干泳道）
       {'kind':'note','right':i,'text':..}         贴在某泳道右侧
       {'kind':'alt','text':..} / {'kind':'else','text':..} / {'kind':'end'}
       {'kind':'gap','h':0.4}
    """
    n = len(actors)
    xs = [1.4 + i * (10.4 / max(n - 1, 1)) for i in range(n)]

    # ── 第一遍：排版，确定各元素 y 坐标与 alt 框范围 ──
    placed, cursor = [], 1.5
    stack, frames = [], []
    for it in items:
        k = it['kind']
        if k == 'gap':
            cursor += it.get('h', 0.4)
            continue
        if k == 'alt':
            # depth 决定缩进：嵌套的 alt 框必须画在不同宽度上，否则看不出一层套一层
            fr = {'start': cursor - 0.28, 'label': it['text'], 'elses': [],
                  'end': None, 'depth': len(stack)}
            stack.append(fr); frames.append(fr)
            cursor += 0.68
            continue                      # 帧本身不占消息行，否则下一条消息会压在标签上
        if k == 'else':
            cursor += 0.34                # 给上一分支最后一条消息留出与分隔线的间距
            if stack:
                stack[-1]['elses'].append((cursor, it['text']))
            cursor += 0.62
            continue
        if k == 'end':
            cursor += 0.22
            if stack:
                fr = stack.pop(); fr['end'] = cursor
            cursor += 0.12
            continue
        if k == 'note' and 'right' in it:
            placed.append((it, cursor)); cursor += 0.62; continue
        # msg / note(over)
        placed.append((it, cursor))
        cursor += dy_msg + (0.34 if it['kind'] == 'note' else 0)

    top, bottom = 0.0, cursor + 0.4
    fig, ax = new_axes(fig_w, fig_h, (0, 12.6), (top, bottom))

    # ── alt/else 框（画在最底层）──
    # 按 depth 由浅到深绘制，保证外层框先画、内层框压在上面
    for fr in sorted(frames, key=lambda f: f['depth']):
        end = fr['end'] if fr['end'] is not None else cursor
        inset = fr['depth'] * 0.5          # 每嵌套一层向内缩，嵌套关系才看得见
        x0, x1 = 0.5 + inset, 12.1 - inset
        ax.add_patch(Rectangle((x0, fr['start']), x1 - x0, end - fr['start'],
                               linewidth=1.1, edgecolor=C_GOLD,
                               facecolor='none', zorder=0.5 + fr['depth'] * 0.01))
        # 标签左对齐并自带底框：居中放在窄标签块里会被坐标边界裁掉
        ax.text(x0 + 0.1, fr['start'] + 0.17, fr['label'], ha='left', va='center',
                fontsize=8.5, color='white', fontweight='bold', zorder=0.9,
                bbox=dict(boxstyle='round,pad=0.26', facecolor=C_GOLD,
                          edgecolor='none'))
        for (ey, elabel) in fr['elses']:
            ax.plot([x0, x1], [ey - 0.28, ey - 0.28], color=C_GOLD,
                    linewidth=0.9, linestyle='--', zorder=0.6)
            ax.text(x0 + 0.1, ey - 0.45, elabel, ha='left', va='center',
                    fontsize=8.2, color=C_GOLD, fontweight='bold', zorder=0.9,
                    bbox=dict(boxstyle='round,pad=0.2', facecolor='white',
                              edgecolor=C_GOLD, linewidth=0.7))

    # ── 泳道头与生命线 ──
    for i, name in enumerate(actors):
        ax.add_patch(FancyBboxPatch((xs[i] - 0.72, 0.35), 1.44, 0.5,
                                    boxstyle="round,pad=0.02,rounding_size=0.06",
                                    linewidth=1.0, edgecolor=C_BROWN,
                                    facecolor=C_CARD, zorder=3))
        ax.text(xs[i], 0.6, name, ha='center', va='center', fontsize=8.8,
                color=C_BROWN, fontweight='bold', zorder=4)
        ax.plot([xs[i], xs[i]], [0.85, bottom - 0.1], color=C_BORDER,
                linewidth=0.9, linestyle=(0, (4, 3)), zorder=1)

    # ── 消息与注释 ──
    for it, y in placed:
        k = it['kind']
        if k == 'msg':
            x1, x2 = xs[it['f']], xs[it['t']]
            self_msg = (it['f'] == it['t'])
            if self_msg:
                ax.add_patch(FancyArrowPatch((x1, y), (x1 + 0.85, y),
                                             arrowstyle='-', linewidth=1.0,
                                             color=C_BROWN, zorder=2))
                ax.add_patch(FancyArrowPatch((x1 + 0.85, y), (x1 + 0.85, y + 0.3),
                                             arrowstyle='-', linewidth=1.0,
                                             color=C_BROWN, zorder=2))
                ax.add_patch(FancyArrowPatch((x1 + 0.85, y + 0.3), (x1, y + 0.3),
                                             arrowstyle='-|>', mutation_scale=11,
                                             linewidth=1.0, color=C_BROWN, zorder=2))
                # 靠右泳道的自关联标签放左边，否则会伸出 alt 框右边界
                if x1 > 7.5:
                    ax.text(x1 - 0.15, y + 0.15, it['text'], ha='right', va='center',
                            fontsize=8, color=C_BROWN, zorder=4)
                else:
                    ax.text(x1 + 0.95, y + 0.15, it['text'], ha='left', va='center',
                            fontsize=8, color=C_BROWN, zorder=4)
            else:
                style = '<|-' if it.get('dashed') else '-|>'
                ax.add_patch(FancyArrowPatch((x1, y), (x2, y), arrowstyle=style,
                                             mutation_scale=12, linewidth=1.1,
                                             color=C_RED if not it.get('dashed') else C_LIGHT,
                                             linestyle='--' if it.get('dashed') else '-',
                                             zorder=2))
                ax.text((x1 + x2) / 2, y - 0.17, it['text'], ha='center', va='bottom',
                        fontsize=8, color=C_BROWN, zorder=4,
                        bbox=dict(boxstyle='round,pad=0.15', facecolor='white',
                                  edgecolor='none', alpha=0.92))
        elif k == 'note':
            if 'right' in it:
                i = it['right']
                ax.add_patch(FancyBboxPatch((xs[i] + 0.25, y - 0.2), 2.6, 0.46,
                                            boxstyle="round,pad=0.02,rounding_size=0.05",
                                            linewidth=0.9, edgecolor=C_GOLD,
                                            facecolor='#FFF9E8', zorder=5))
                ax.text(xs[i] + 0.35, y + 0.03, it['text'], ha='left', va='center',
                        fontsize=7.6, color=C_BROWN, zorder=6)
            else:
                i, j = it['over']
                x1, x2 = xs[i] - 0.1, xs[j] + 0.1
                ax.add_patch(FancyBboxPatch((x1, y - 0.21), x2 - x1, 0.46,
                                            boxstyle="round,pad=0.02,rounding_size=0.05",
                                            linewidth=0.9, edgecolor=C_GOLD,
                                            facecolor='#FFF9E8', zorder=5))
                ax.text((x1 + x2) / 2, y + 0.02, it['text'], ha='center', va='center',
                        fontsize=7.8, color=C_BROWN, zorder=6)

    # 图题
    ax.text(6.3, -0.42, caption, ha='center', va='center', fontsize=14,
            color=C_BROWN, fontweight='bold')

    path = os.path.join(OUT_DIR, filename.replace(' ', '_') + '.png')
    fig.savefig(path, dpi=190, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f'[OK] {path}')


# ═══════════════════════════════════════════════════
# 图 1：类图（数据模型）
# ═══════════════════════════════════════════════════

def diagram_class():
    fig, ax = new_axes(13, 9.5, (0, 12.4), (0, 8.2))
    BW, BH = 3.35, 1.62

    # 第一行：用户 → 会话 → 消息
    box(ax, 0.4, 0.6, BW, BH + 0.25, 'User 用户', [
        '+ id : int  «PK»',
        '+ username : str  «UK»',
        '+ password_hash : str',
        '+ created_at : datetime',
    ], accent=C_RED)
    box(ax, 4.55, 0.6, BW, BH, 'ChatSession 问诊会话', [
        '+ id : int  «PK»',
        '+ user_id : int  «FK»',
        '+ title : str',
        '+ created_at : datetime',
    ], accent=C_GOLD)
    box(ax, 8.7, 0.6, BW, BH + 0.25, 'ChatMessage 消息明细', [
        '+ id : int  «PK»',
        '+ session_id : int  «FK»',
        '+ sender : str',
        '+ content : text',
        '+ reasoning_content : text',
    ], accent=C_GOLD)

    rel_line(ax, (3.75, 1.55), (4.55, 1.55), '1 : 0..*\n拥有', lx=4.15, ly=1.25)
    rel_line(ax, (7.9, 1.55), (8.7, 1.55), '1 : 0..*\n包含', lx=8.3, ly=1.25)

    # 第二行：学习中心 + 图谱
    box(ax, 0.4, 3.5, BW, BH, 'Favorite 收藏', [
        '+ id : int  «PK»',
        '+ user_id : int  «FK»',
        '+ item_type : str',
        '+ item_name : str',
        '+ item_id : int',
    ], accent=C_GREEN)
    box(ax, 4.55, 3.5, BW, BH + 0.25, 'LearningTrace 学习轨迹', [
        '+ id : int  «PK»',
        '+ user_id : int  «FK, 可空»',
        '+ action : str',
        '+ target_type : str',
        '+ target : str',
    ], accent=C_GREEN)
    box(ax, 8.7, 3.5, BW, 1.15, 'KgNode 图谱节点', [
        '+ id : int  «PK»',
        '+ name : str',
        '+ label : str',
    ], accent=C_LIGHT)

    rel_line(ax, (1.3, 2.47), (1.3, 3.5), '1 : 0..*\n收藏', lx=1.75, ly=3.0)
    rel_line(ax, (3.75, 2.2), (4.55, 3.7), '1 : 0..*\n产生', lx=4.35, ly=2.72)

    note(ax, 0.4, 5.3, 3.5, '联合唯一约束：(user_id, item_type, item_name)')
    note(ax, 4.55, 5.3, 3.5, 'created_at 建索引；驱动个人统计与大屏')

    # 图谱关系
    box(ax, 8.7, 5.1, BW, 1.35, 'KgLink 图谱关系', [
        '+ id : int  «PK»',
        '+ source_id : int  «FK»',
        '+ target_id : int  «FK»',
        '+ relation_type : str',
    ], accent=C_LIGHT)
    rel_line(ax, (10.37, 4.65), (10.37, 5.1), '1 : 0..*\n(源/目标各一)', lx=11.15, ly=4.88)

    note(ax, 8.7, 6.75, 3.5, 'label ∈ {herb, formula,\ndisease, symptom}')

    # 草药字典（独立）
    box(ax, 0.4, 6.05, BW, 1.85, 'Herb 草药字典', [
        '+ id : int  «PK»',
        '+ name : str  «UK»',
        '+ properties / meridian_entry : str',
        '+ functions / typical_formulas : text',
        '+ image_path : str',
        '+ image_hash : str  «感知哈希»',
    ], accent=C_RED)
    note(ax, 4.55, 6.05, 3.6, '独立存在：不与其他表关联\n由本地识别与视觉模型共同维持')

    ax.text(6.2, 7.95, '图 1  系统数据模型类图（8 个实体）', ha='center',
            fontsize=14, color=C_BROWN, fontweight='bold')

    path = os.path.join(OUT_DIR, 'class_diagram.png')
    fig.savefig(path, dpi=190, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f'[OK] {path}')


# ═══════════════════════════════════════════════════
# 图 2：时序图 — 问诊三段式
# ═══════════════════════════════════════════════════

def diagram_seq_consult():
    A = ['学生', '前端 React', '后端 chat 路由', '症状抽取 (LLM)',
         '本地辨证引擎', '大模型 (表达层)', 'MySQL']
    I = [
        {'kind': 'msg', 'f': 0, 't': 1, 'text': '输入口语症状「怕冷、不出汗…」'},
        {'kind': 'msg', 'f': 1, 't': 2, 'text': 'POST /api/chat/message（JWT）'},
        {'kind': 'msg', 'f': 2, 't': 6, 'text': '保存用户消息 + 记 consult 轨迹'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'alt', 'text': '① 抽取：只做「口语 → 术语」翻译'},
        {'kind': 'msg', 'f': 2, 't': 3, 'text': '抽取标准症状（输出硬约束在 60 词表内）'},
        {'kind': 'msg', 'f': 3, 't': 2, 'text': '["恶寒重","无汗","头身疼痛","鼻塞流涕"]', 'dashed': True},
        {'kind': 'note', 'right': 2, 'text': '抽取失败返回 None → 跳过 syndrome 事件'},
        {'kind': 'end'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'alt', 'text': '② 推理：由本地算法完成（无网络）'},
        {'kind': 'msg', 'f': 2, 't': 4, 'text': 'classify_symptoms(症状)'},
        {'kind': 'msg', 'f': 4, 't': 2, 'text': '证型 / 置信度 / 方剂 / 中药', 'dashed': True},
        {'kind': 'end'},
        {'kind': 'gap', 'h': 0.15},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '构造提示词：注入本地结论 + 禁止模型自行诊断'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': 'SSE 事件 syndrome  ★ 先于正文推送', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 1, 'text': '侧栏实时更新证型候选与症状标签'},
        {'kind': 'gap', 'h': 0.15},
        {'kind': 'alt', 'text': '③ 表达：只做语言组织'},
        {'kind': 'msg', 'f': 2, 't': 5, 'text': '流式生成（system = 注入结论后的提示词）'},
        {'kind': 'msg', 'f': 5, 't': 2, 'text': 'content 增量', 'dashed': True},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': 'SSE 事件 content（逐块）', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 0, 'text': '打字机式渲染回答'},
        {'kind': 'end'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'msg', 'f': 2, 't': 6, 'text': '保存助手回复 + 思维链'},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': 'SSE 事件 done', 'dashed': True},
    ]
    sequence_diagram('图2_时序图_AI问诊三段式', '图 2  AI 问诊三段式流程时序图', A, I, fig_w=13.5, fig_h=15.5)


# ═══════════════════════════════════════════════════
# 图 3：时序图 — 草药识别多级兜底
# ═══════════════════════════════════════════════════

def diagram_seq_herb():
    A = ['学生', '前端 React', '后端 herb 路由', '本地 CNN 模型',
         '视觉大模型', 'MySQL']
    I = [
        {'kind': 'msg', 'f': 0, 't': 1, 'text': '上传草药图片'},
        {'kind': 'msg', 'f': 1, 't': 2, 'text': 'POST /api/herb/recognize'},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '保存图片 + 计算感知哈希 pHash'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'alt', 'text': '用户手动指定药名'},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '直接采用（最高优先级）'},
        {'kind': 'else', 'text': '未手动指定'},
        {'kind': 'msg', 'f': 2, 't': 3, 'text': 'classify_herb_image(图片)'},
        {'kind': 'msg', 'f': 3, 't': 2, 'text': '类别 + softmax 置信度', 'dashed': True},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'alt', 'text': '置信度 ≥ 0.85'},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '采纳本地识别结果'},
        {'kind': 'else', 'text': '置信度 < 0.85（模型拿不准）'},
        {'kind': 'msg', 'f': 2, 't': 5, 'text': '按 pHash 查 herbs.image_hash'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'alt', 'text': '哈希命中'},
        {'kind': 'msg', 'f': 5, 't': 2, 'text': '药名（同一张图，秒级返回）', 'dashed': True},
        {'kind': 'else', 'text': '哈希未命中'},
        {'kind': 'msg', 'f': 2, 't': 4, 'text': '图片识别（视觉模型）'},
        {'kind': 'msg', 'f': 4, 't': 2, 'text': '药名', 'dashed': True},
        {'kind': 'note', 'right': 2, 'text': '拒语（如「无法识别」）按黑名单丢弃'},
        {'kind': 'end'},
        {'kind': 'end'},
        {'kind': 'end'},
        {'kind': 'end'},
        {'kind': 'gap', 'h': 0.2},
        {'kind': 'msg', 'f': 2, 't': 5, 'text': '查询草药详情；未收录则生成并写入'},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': '识别结果 + 来源标识', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 0, 'text': '展示药名、四气五味、归经、功效、方剂'},
    ]
    sequence_diagram('图3_时序图_草药识别多级兜底', '图 3  草药识别多级兜底时序图', A, I, fig_w=13.5, fig_h=15)


# ═══════════════════════════════════════════════════
# 图 4：时序图 — 登录与 JWT 鉴权
# ═══════════════════════════════════════════════════

def diagram_seq_auth():
    A = ['学生', '前端 React', '后端 auth 路由', '受保护接口', 'MySQL']
    I = [
        {'kind': 'msg', 'f': 0, 't': 1, 'text': '输入用户名与密码'},
        {'kind': 'msg', 'f': 1, 't': 2, 'text': 'POST /api/auth/login'},
        {'kind': 'msg', 'f': 2, 't': 4, 'text': '按 username 查询用户'},
        {'kind': 'msg', 'f': 4, 't': 2, 'text': 'password_hash', 'dashed': True},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': 'bcrypt 校验密码'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'alt', 'text': '校验失败'},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': '401 用户名或密码错误', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 0, 'text': '显示错误提示'},
        {'kind': 'else', 'text': '校验成功'},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '签发 JWT（sub = user_id, exp = 24h）'},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': '200 + access_token', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 1, 'text': '存入 localStorage'},
        {'kind': 'gap', 'h': 0.15},
        {'kind': 'msg', 'f': 0, 't': 1, 'text': '访问受保护功能（如收藏）'},
        {'kind': 'msg', 'f': 1, 't': 3, 'text': '请求（拦截器自动注入 Bearer token）'},
        {'kind': 'msg', 'f': 3, 't': 3, 'text': 'require_user 解析 JWT 并查询用户'},
        {'kind': 'gap', 'h': 0.1},
        {'kind': 'alt', 'text': 'token 缺失或无效'},
        {'kind': 'msg', 'f': 3, 't': 1, 'text': '401 请先登录', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 1, 'text': '清除本地 token，跳转登录页'},
        {'kind': 'else', 'text': 'token 有效'},
        {'kind': 'msg', 'f': 3, 't': 4, 'text': '按 current_user.id 限定范围查询'},
        {'kind': 'msg', 'f': 4, 't': 3, 'text': '该用户自己的数据', 'dashed': True},
        {'kind': 'msg', 'f': 3, 't': 1, 'text': '200 + 数据', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 0, 'text': '仅展示当前用户数据（防越权）'},
        {'kind': 'end'},
        {'kind': 'end'},
    ]
    sequence_diagram('图4_时序图_登录与JWT鉴权', '图 4  用户登录与 JWT 鉴权时序图', A, I, fig_w=13.5, fig_h=14)


# ═══════════════════════════════════════════════════
# ═══════════════════════════════════════════════════
# 图 5：ER 图（实体-关系模型，与类图区分）
# ═══════════════════════════════════════════════════

def diagram_er():
    fig, ax = new_axes(13, 9.6, (0, 12.4), (0, 8.6))
    BW = 3.2

    box(ax, 0.4, 0.5, BW, 1.55, 'users  用户', [
        '+ id : int  «PK»',
        '  username : varchar(50)  «UK»',
        '  password_hash : varchar(255)',
        '  created_at : datetime',
    ], accent=C_RED)
    box(ax, 4.6, 0.5, 3.35, 1.55, 'chat_sessions  问诊会话', [
        '+ id : int  «PK»',
        '  user_id : int  «FK → users.id»',
        '  title : varchar(100)',
        '  created_at : datetime',
    ], accent=C_GOLD)
    box(ax, 8.9, 0.5, 3.4, 1.8, 'chat_messages  消息明细', [
        '+ id : int  «PK»',
        '  session_id : int  «FK → chat_sessions.id»',
        '  sender : varchar(10)',
        '  content : text',
        '  reasoning_content : text  «可空»',
        '  created_at : datetime',
    ], accent=C_GOLD)

    rel_line(ax, (3.6, 1.28), (4.6, 1.28), '1 : N', lx=4.1, ly=1.03)
    rel_line(ax, (7.95, 1.28), (8.9, 1.28), '1 : N', lx=8.43, ly=1.03)

    box(ax, 0.4, 3.15, BW, 1.8, 'favorites  收藏', [
        '+ id : int  «PK»',
        '  user_id : int  «FK → users.id»',
        '  item_type : varchar(20)',
        '  item_name : varchar(100)',
        '  item_id : int  «可空»',
        '  created_at : datetime',
    ], accent=C_GREEN)
    box(ax, 4.6, 3.15, 3.35, 1.8, 'learning_traces  学习轨迹', [
        '+ id : int  «PK»',
        '  user_id : int  «FK → users.id, 可空»',
        '  action : varchar(20)',
        '  target_type / target : varchar',
        '  created_at : datetime  «索引»',
    ], accent=C_GREEN)
    rel_line(ax, (1.3, 2.05), (1.3, 3.15), '1 : N', lx=1.75, ly=2.6)
    rel_line(ax, (3.6, 1.9), (4.6, 3.3), '1 : N', lx=4.35, ly=2.45)

    note(ax, 0.4, 5.15, 3.2, 'UNIQUE (user_id, item_type, item_name)')
    note(ax, 4.6, 5.15, 3.35, '唯一可空外键：未登录操作不记用户')

    box(ax, 8.9, 3.15, 3.4, 1.62, 'herbs  草药字典', [
        '+ id : int  «PK»',
        '  name : varchar(50)  «UK»',
        '  properties / meridian_entry : varchar',
        '  functions / typical_formulas : text',
        '  image_path / image_hash : varchar',
    ], accent=C_LIGHT)
    note(ax, 8.9, 4.95, 3.4, '无外键：与图谱相互独立')

    box(ax, 4.6, 6.05, 3.0, 1.15, 'kg_nodes  图谱节点', [
        '+ id : int  «PK»',
        '  name : varchar(100)',
        '  label : varchar(20)',
    ], accent=C_LIGHT)
    box(ax, 8.9, 6.05, 3.4, 1.4, 'kg_links  图谱关系', [
        '+ id : int  «PK»',
        '  source_id : int  «FK → kg_nodes.id»',
        '  target_id : int  «FK → kg_nodes.id»',
        '  relation_type : varchar(50)',
    ], accent=C_LIGHT)
    rel_line(ax, (7.6, 6.62), (8.9, 6.62), '1 : N', lx=8.25, ly=6.37)
    note(ax, 4.6, 7.45, 7.7, '源与目标均指向 kg_nodes → 自反多对多网络（症状—证型—方剂—中药）')

    ax.text(6.2, 8.4, '图 5  系统数据库 E-R 图（8 个实体 / 6 条外键）', ha='center',
            fontsize=14, color=C_BROWN, fontweight='bold')

    path = os.path.join(OUT_DIR, 'er_diagram.png')
    fig.savefig(path, dpi=190, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f'[OK] {path}')


# ═══════════════════════════════════════════════════
# PPT 专用：精简版时序图（横向比例，投屏可读）
# 报告里用详细版；幻灯片上详细版太「高瘦」会缩得很小。
# ═══════════════════════════════════════════════════

def diagram_seq_consult_ppt():
    A = ['学生', '前端', '后端 chat 路由', '症状抽取 (LLM)', '本地辨证引擎', '大模型 (表达层)']
    I = [
        {'kind': 'msg', 'f': 0, 't': 1, 'text': '输入口语症状「怕冷、不出汗…」'},
        {'kind': 'msg', 'f': 1, 't': 2, 'text': 'POST /api/chat/message (JWT)'},
        {'kind': 'alt', 'text': '① 抽取 —— 只做「口语 → 术语」翻译（输出硬约束在 60 词表内）'},
        {'kind': 'msg', 'f': 2, 't': 3, 'text': '抽取标准症状'},
        {'kind': 'msg', 'f': 3, 't': 2, 'text': '["恶寒重","无汗","头身疼痛","鼻塞流涕"]', 'dashed': True},
        {'kind': 'end'},
        {'kind': 'alt', 'text': '② 推理 —— 在本地算法完成（无网络）'},
        {'kind': 'msg', 'f': 2, 't': 4, 'text': 'classify_symptoms(症状)'},
        {'kind': 'msg', 'f': 4, 't': 2, 'text': '证型 / 置信度 / 方剂 / 中药', 'dashed': True},
        {'kind': 'end'},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '构造提示词：注入本地结论 + 禁止模型自行诊断'},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': 'SSE 事件 syndrome  ★ 先于正文推送', 'dashed': True},
        {'kind': 'alt', 'text': '③ 表达 —— 只做语言组织'},
        {'kind': 'msg', 'f': 2, 't': 5, 'text': '流式生成（system = 注入结论后的提示词）'},
        {'kind': 'msg', 'f': 5, 't': 2, 'text': 'content 增量', 'dashed': True},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': 'SSE 事件 content（逐块）→ 打字机渲染', 'dashed': True},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': 'SSE 事件 done', 'dashed': True},
        {'kind': 'end'},
    ]
    sequence_diagram('ppt_图2_问诊三段式_精简', '图 2  AI 问诊三段式流程时序图（精简）',
                     A, I, fig_w=13.6, fig_h=8.6, dy_msg=0.78)


def diagram_seq_herb_ppt():
    A = ['学生', '前端', '后端 herb 路由', '本地 CNN 模型', '视觉大模型', 'MySQL']
    I = [
        {'kind': 'msg', 'f': 0, 't': 1, 'text': '上传草药图片'},
        {'kind': 'msg', 'f': 1, 't': 2, 'text': 'POST /api/herb/recognize'},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '保存图片 + 计算感知哈希 pHash'},
        {'kind': 'alt', 'text': '② 本地模型：classify_herb_image()  →  置信度 ≥ 0.85 ？'},
        {'kind': 'msg', 'f': 2, 't': 3, 'text': '本地 CNN 识别'},
        {'kind': 'msg', 'f': 3, 't': 2, 'text': '类别 + softmax 置信度', 'dashed': True},
        {'kind': 'msg', 'f': 2, 't': 2, 'text': '≥ 0.85 → 采纳本地结果；< 0.85 → 转兜底'},
        {'kind': 'end'},
        {'kind': 'alt', 'text': '③④ 兜底：哈希缓存 → 视觉大模型'},
        {'kind': 'msg', 'f': 2, 't': 5, 'text': '按 pHash 查 herbs.image_hash'},
        {'kind': 'msg', 'f': 5, 't': 2, 'text': '命中则秒级返回药名', 'dashed': True},
        {'kind': 'msg', 'f': 2, 't': 4, 'text': '未命中 → 视觉模型识别'},
        {'kind': 'msg', 'f': 4, 't': 2, 'text': '药名（拒语按黑名单丢弃）', 'dashed': True},
        {'kind': 'end'},
        {'kind': 'msg', 'f': 2, 't': 1, 'text': '识别结果 + 来源标识', 'dashed': True},
        {'kind': 'msg', 'f': 1, 't': 0, 'text': '展示药名、四气五味、归经、功效、经典方剂'},
    ]
    sequence_diagram('ppt_图3_草药识别_精简', '图 3  草药识别多级兜底时序图（精简）',
                     A, I, fig_w=13.6, fig_h=8.8, dy_msg=0.78)




# ═══════════════════════════════════════════════════
# 入口（置于文件末尾，确保所有函数已定义）
# ═══════════════════════════════════════════════════
if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    # 论文用（详细版）
    diagram_class()
    diagram_seq_consult()
    diagram_seq_herb()
    diagram_seq_auth()
    diagram_er()
    # PPT 用（精简横向版）
    diagram_seq_consult_ppt()
    diagram_seq_herb_ppt()
    print(f'\n全部图表已输出到 {OUT_DIR}')
