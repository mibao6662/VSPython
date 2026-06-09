import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 数据准备
months = ['1月', '2月', '3月', '4月', '5月', '6月', 
          '7月', '8月', '9月', '10月', '11月', '12月']

# 北京数据
beijing_high = [4, 7, 16, 24, 30, 35, 35, 32, 27, 20, 15, 6]
beijing_low = [-7, -4, 1, 10, 15, 20, 23, 23, 17, 8, 3, -4]

# 合肥数据
hefei_high = [9, 9, 18, 23, 28, 31, 33, 36, 32, 23, 18, 11]
hefei_low = [-1, 0, 7, 14, 16, 22, 26, 26, 22, 13, 9, 0]

# 广州数据
guangzhou_high = [21, 22, 26, 31, 30, 32, 35, 35, 34, 32, 27, 22]
guangzhou_low = [12, 13, 16, 22, 22, 25, 26, 26, 25, 22, 19, 12]

# 创建画布和子图
fig, axes = plt.subplots(3, 1, figsize=(14, 10))
fig.suptitle('2024年北京、合肥、广州气温变化对比', fontsize=18, fontweight='bold', y=0.98)

# 城市数据和颜色配置
cities_data = [
    ('北京', beijing_high, beijing_low, axes[0]),
    ('合肥', hefei_high, hefei_low, axes[1]),
    ('广州', guangzhou_high, guangzhou_low, axes[2])
]

# 绘制每个城市的折线图
for city, high_data, low_data, ax in cities_data:
    # 绘制最高气温（橘色线条）
    ax.plot(months, high_data, color='orange', marker='o', linewidth=2.5, 
            markersize=6, label='最高气温', alpha=0.9)
    
    # 绘制最低气温（蓝色线条）
    ax.plot(months, low_data, color='blue', marker='s', linewidth=2.5, 
            markersize=6, label='最低气温', alpha=0.9)
    
    # 填充最高和最低气温之间的区域
    ax.fill_between(range(len(months)), low_data, high_data, 
                     color='lightgray', alpha=0.3)
    
    # 在数据点上添加温度值标注
    for i, (high, low) in enumerate(zip(high_data, low_data)):
        ax.annotate(f'{high}°', (months[i], high), textcoords="offset points", 
                    xytext=(0, 10), ha='center', fontsize=8, color='darkorange')
        ax.annotate(f'{low}°', (months[i], low), textcoords="offset points", 
                    xytext=(0, -15), ha='center', fontsize=8, color='darkblue')
    
    # 设置子图标题和标签
    ax.set_title(f'{city}2024年月气温变化', fontsize=14, fontweight='bold', pad=10)
    ax.set_xlabel('月份', fontsize=11)
    ax.set_ylabel('气温 (°C)', fontsize=11)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(loc='upper left', fontsize=10, framealpha=0.9)
    
    # 设置y轴范围，留出标注空间
    y_min = min(low_data) - 10
    y_max = max(high_data) + 8
    ax.set_ylim(y_min, y_max)
    
    # 设置x轴范围，避免数据点被截断
    ax.set_xlim(-0.5, 11.5)

# 调整子图之间的间距
plt.tight_layout()
plt.show()

# 可选：保存图片
# plt.savefig('三城市气温变化图.png', dpi=300, bbox_inches='tight')