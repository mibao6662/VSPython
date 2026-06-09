import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 设置随机种子，确保结果可复现
np.random.seed(42)

# 生成100个随机点
x = np.random.randn(100) * 10 + 50  # x坐标，均值50，标准差10
y = np.random.randn(100) * 8 + 30   # y坐标，均值30，标准差8

# 生成随机颜色和大小，使散点图更丰富
colors = np.random.rand(100)
sizes = np.random.randint(30, 200, 100)

# 创建图形
fig, ax = plt.subplots(figsize=(10, 7))

# 绘制散点图
scatter = ax.scatter(x, y, c=colors, s=sizes, alpha=0.6, 
                     cmap='viridis', edgecolors='black', linewidth=0.5)

# 添加颜色条
plt.colorbar(scatter, label='颜色强度')

# 设置图形属性
ax.set_title('随机生成的100个数据点分布图', fontsize=16, fontweight='bold', pad=15)
ax.set_xlabel('X 坐标值', fontsize=12)
ax.set_ylabel('Y 坐标值', fontsize=12)
ax.grid(True, alpha=0.3, linestyle='--')

# 添加统计信息文本框
stats_text = f'数据点数: 100\nX均值: {np.mean(x):.2f}\nY均值: {np.mean(y):.2f}'
ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
        verticalalignment='top', fontsize=10)

plt.tight_layout()
plt.show()

# 保存图片
# plt.savefig('随机散点图.png', dpi=300, bbox_inches='tight')