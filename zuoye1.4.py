import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 自定义月薪级别数据
salary_levels = ['3k-5k', '5k-8k', '8k-12k', '12k-18k', '18k-25k', '25k-35k', '35k以上']
percentages = [8.5, 18.2, 25.6, 22.3, 15.4, 7.8, 2.2]  # 占比数据（百分比）

# 自定义颜色方案
colors = ['#FF6B6B', '#FFA07A', '#FFD700', '#90EE90', '#87CEEB', '#DDA0DD', '#F0E68C']

# 创建图形
fig, ax = plt.subplots(figsize=(10, 8))

# 绘制饼图
wedges, texts, autotexts = ax.pie(
    percentages, 
    labels=None,  # 不在外部显示标签
    autopct='',   # 不使用自动百分比显示
    startangle=90,
    colors=colors,
    explode=(0, 0, 0.1, 0, 0, 0, 0),  # 突出显示最大占比部分
    shadow=True,
    pctdistance=0.6,  # 百分比文本距离圆心的距离
    wedgeprops={'edgecolor': 'white', 'linewidth': 2}
)

# 在扇区内部添加标签和百分比
for i, (wedge, salary, pct) in enumerate(zip(wedges, salary_levels, percentages)):
    angle = (wedge.theta2 + wedge.theta1) / 2
    x = np.cos(np.radians(angle))
    y = np.sin(np.radians(angle))
    
    # 计算标签位置（在扇形内部）
    label_x = 0.6 * x
    label_y = 0.6 * y
    
    # 在扇形内部显示月薪级别
    ax.text(label_x, label_y - 0.05, salary, 
            ha='center', va='center', fontsize=10, fontweight='bold')
    
    # 在扇形内部显示占比百分比
    ax.text(label_x, label_y + 0.1, f'{pct}%', 
            ha='center', va='center', fontsize=9, color='darkred')

# 设置标题
ax.set_title('互联网行业月薪级别分布占比', fontsize=16, fontweight='bold', pad=20)

# 添加图例
legend_labels = [f'{salary} ({pct}%)' for salary, pct in zip(salary_levels, percentages)]
ax.legend(wedges, legend_labels, title='月薪级别', 
          loc='center left', bbox_to_anchor=(1, 0, 0.5, 1),
          fontsize=10, title_fontsize=12)

# 添加注释
plt.annotate('最大占比: 8k-12k', xy=(0, -1), fontsize=10, 
            ha='center', style='italic')

plt.tight_layout()
plt.show()

# 保存图片
# plt.savefig('月薪分布饼图.png', dpi=300, bbox_inches='tight')