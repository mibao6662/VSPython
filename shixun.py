import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import warnings
warnings.filterwarnings('ignore')

# ==================== 1. 读取真实纽约网约车数据 ====================
print("正在读取数据...")
df_full = pd.read_parquet('fhvhv_tripdata_2026-01.parquet',
                          columns=['pickup_datetime', 'trip_miles', 'base_passenger_fare',
                                   'tolls', 'bcf', 'sales_tax', 'congestion_surcharge',
                                   'airport_fee', 'tips', 'trip_time'])

# 筛除异常值
df_full = df_full[(df_full['trip_miles'] > 0) & (df_full['trip_miles'] < 100)]
df_full = df_full[(df_full['base_passenger_fare'] > 0) & (df_full['base_passenger_fare'] < 300)]

# 采样5万条用于可视化（全量2000万+条，绘图太慢）
np.random.seed(42)
sample_size = min(50000, len(df_full))
df = df_full.sample(n=sample_size, random_state=42).copy()

# 计算总费用
df['fare'] = (df['base_passenger_fare'] + df['tolls'] + df['bcf'] +
              df['sales_tax'] + df['congestion_surcharge'] +
              df['airport_fee'] + df['tips'])
df.rename(columns={'trip_miles': 'distance'}, inplace=True)

# 提取小时和时段
df['hour'] = df['pickup_datetime'].dt.hour
df['weekday'] = df['pickup_datetime'].dt.dayofweek
df['is_weekend'] = df['weekday'].isin([5, 6])


def time_period(hour):
    if 0 <= hour < 7:
        return '凌晨(0-7)'
    elif 7 <= hour < 9:
        return '早高峰(7-9)'
    elif 9 <= hour < 17:
        return '白天平峰(9-17)'
    elif 17 <= hour < 19:
        return '晚高峰(17-19)'
    else:
        return '夜间(19-24)'


df['period'] = df['hour'].apply(time_period)

print(f"采样数据量: {len(df)} 条")
print(f"日期范围: {df['pickup_datetime'].min()} ~ {df['pickup_datetime'].max()}")
print(f"距离范围: {df['distance'].min():.2f} ~ {df['distance'].max():.2f} miles")
print(f"总费用范围: ${df['fare'].min():.2f} ~ ${df['fare'].max():.2f}")

# ==================== 2. 可视化设置 ====================
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

period_order = ['凌晨(0-7)', '早高峰(7-9)', '白天平峰(9-17)', '晚高峰(17-19)', '夜间(19-24)']
period_colors = {
    '凌晨(0-7)': '#636EFA',
    '早高峰(7-9)': '#EF553B',
    '白天平峰(9-17)': '#00CC96',
    '晚高峰(17-19)': '#AB63FA',
    '夜间(19-24)': '#FFA15A'
}

# ==================== 3. 图表1：各时段订单量 + 平均距离/费用对比 ====================
# 左图：展示5个时段的订单数量分布，直观反映出行需求的时间差异
# 右图：对比各时段平均距离和平均费用，观察高峰/低谷期的里程与价格规律
# 预期发现：白天平峰订单量最多；早晚高峰距离短但单价高；凌晨距离长

fig1, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.5))

# ---- 左子图：各时段订单量柱状图 ----
order_counts = df['period'].value_counts().reindex(period_order)
total_orders = order_counts.sum()
colors_bar = [period_colors[p] for p in order_counts.index]
ax1.bar(period_order, order_counts.values, color=colors_bar)
ax1.set_title('各时段订单量分布', fontsize=15, fontweight='bold')
ax1.set_ylabel('订单数')
ax1.tick_params(axis='x', rotation=25)
# 在每根柱子上方标注：绝对数量 + 占比
for i, v in enumerate(order_counts.values):
    pct = v / total_orders * 100
    ax1.text(i, v + 120, f'{v}\n({pct:.1f}%)', ha='center', fontsize=9, color='#333333')
# 标注最高订单量时段
max_idx = order_counts.values.argmax()
ax1.annotate(f'订单最多: {order_counts.index[max_idx]}',
             xy=(max_idx, order_counts.values[max_idx]),
             xytext=(max_idx + 0.8, order_counts.values[max_idx] * 0.85),
             fontsize=10, color='#C0392B', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#C0392B', lw=1.5))

# ---- 右子图：各时段平均距离与平均费用分组柱状图 ----
avg_stats = df.groupby('period').agg(
    avg_dist=('distance', 'mean'),
    avg_fare=('fare', 'mean')
).reindex(period_order)
x = np.arange(len(period_order))
width = 0.35
ax2.bar(x - width/2, avg_stats['avg_dist'], width, label='平均距离(miles)', color='coral')
ax2.bar(x + width/2, avg_stats['avg_fare'], width, label='平均费用($)', color='mediumseagreen')
# 在每根柱子上方标注数值
for i in range(len(period_order)):
    ax2.text(i - width/2, avg_stats['avg_dist'].iloc[i] + 0.15,
             f'{avg_stats["avg_dist"].iloc[i]:.1f}', ha='center', fontsize=8, color='#A04000')
    ax2.text(i + width/2, avg_stats['avg_fare'].iloc[i] + 0.4,
             f'${avg_stats["avg_fare"].iloc[i]:.1f}', ha='center', fontsize=8, color='#1E5F1E')
# 标注距离最长的时段
max_dist_idx = avg_stats['avg_dist'].values.argmax()
ax2.annotate(f'距离最长\n({avg_stats["avg_dist"].iloc[max_dist_idx]:.1f}mi)',
             xy=(max_dist_idx - width/2, avg_stats['avg_dist'].iloc[max_dist_idx]),
             xytext=(max_dist_idx - 1.2, avg_stats['avg_dist'].iloc[max_dist_idx] + 3),
             fontsize=9, color='#A04000', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#A04000', lw=1.2))
ax2.set_title('各时段平均距离与总费用对比', fontsize=15, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(period_order, rotation=25)
ax2.legend(fontsize=11)
ax2.set_ylabel('数值')

plt.tight_layout()
plt.savefig('output_period_order_fare.png', dpi=150, bbox_inches='tight')
plt.show()

# ==================== 4. 图表2：工作日vs周末各时段对比 + 距离箱线图 ====================
# 左图：对比工作日和周末在各时段的订单占比，观察通勤出行与休闲出行的结构差异
# 右图：用箱线图展示各时段距离分布（中位数、四分位数），去掉极端离群点使图更清晰
# 预期发现：工作日早晚高峰占比更高（通勤），周末夜间占比更高（休闲）

fig2, (ax3, ax4) = plt.subplots(1, 2, figsize=(15, 5.5))

# ---- 左子图：工作日 vs 周末各时段订单占比分组柱状图 ----
df['day_type'] = df['is_weekend'].map({True: '周末', False: '工作日'})
day_period = df.groupby(['day_type', 'period']).size().unstack(fill_value=0).reindex(columns=period_order)
day_period_pct = day_period.div(day_period.sum(axis=1), axis=0) * 100

bar_width = 0.35
x_wd = np.arange(len(period_order))
for i, (label, color) in enumerate([('工作日', '#5DADE2'), ('周末', '#F1948A')]):
    offset = (i - 0.5) * bar_width
    vals = day_period_pct.loc[label].values if label in day_period_pct.index else np.zeros(len(period_order))
    ax3.bar(x_wd + offset, vals, bar_width, label=label, color=color)
    # 在每根柱子上方标注占比值
    for j, v in enumerate(vals):
        if v > 0:
            ax3.text(j + offset, v + 0.6, f'{v:.1f}', ha='center', fontsize=7.5, color='#444444')
ax3.set_title('工作日 vs 周末 各时段订单占比(%)', fontsize=15, fontweight='bold')
ax3.set_xticks(x_wd)
ax3.set_xticklabels(period_order, rotation=25)
ax3.set_ylabel('订单占比 (%)')
ax3.legend(fontsize=11)
# 标注差异最大的时段
diff = (day_period_pct.loc['工作日'] - day_period_pct.loc['周末']).abs()
max_diff_idx = diff.values.argmax()
ax3.annotate(f'差异最大\n(Δ={diff.iloc[max_diff_idx]:.1f}%)',
             xy=(max_diff_idx, max(day_period_pct.iloc[:, max_diff_idx])),
             xytext=(max_diff_idx + 0.6, max(day_period_pct.iloc[:, max_diff_idx]) + 2),
             fontsize=9, color='#8E44AD', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#8E44AD', lw=1.3))

# ---- 右子图：各时段行程距离箱线图 ----
period_data = [df[df['period'] == p]['distance'].values for p in period_order]
bp = ax4.boxplot(period_data, labels=period_order, patch_artist=True,
                 showfliers=False, widths=0.5)
for patch, p in zip(bp['boxes'], period_order):
    patch.set_facecolor(period_colors[p])
# 在箱线图上方标注中位数
for i, p in enumerate(period_order):
    median_val = np.median(period_data[i])
    ax4.text(i + 1, median_val + 0.25, f'中位数\n{median_val:.1f}',
             ha='center', fontsize=8, color='#2C3E50', fontweight='bold')
# 标注Q1和Q3范围
q1_all = df['distance'].quantile(0.25)
q3_all = df['distance'].quantile(0.75)
ax4.axhline(y=q3_all, color='gray', linestyle=':', linewidth=0.8, alpha=0.5)
ax4.axhline(y=q1_all, color='gray', linestyle=':', linewidth=0.8, alpha=0.5)
ax4.text(0.3, q3_all + 0.1, f'总体Q3={q3_all:.1f}', fontsize=7, color='gray')
ax4.text(0.3, q1_all + 0.1, f'总体Q1={q1_all:.1f}', fontsize=7, color='gray')
ax4.set_title('各时段行程距离分布（箱线图，已去除异常值）', fontsize=15, fontweight='bold')
ax4.set_ylabel('距离 (miles)')
ax4.tick_params(axis='x', rotation=25)

plt.tight_layout()
plt.savefig('output_weekday_vs_weekend.png', dpi=150, bbox_inches='tight')
plt.show()

# ==================== 5. 图表3：距离-费用散点图（按时段着色） ====================
# 左图：全量5万条数据的距离-费用散点图，用5种颜色区分时段，观察整体相关性
# 右图：二次采样5000条 + 黑色虚线为全局线性回归线，更清晰地展示距离-费用趋势
# 预期发现：距离和费用呈强正相关；相同距离下高峰时段费用略高（拥堵/动态调价）

fig3, (ax5, ax6) = plt.subplots(1, 2, figsize=(16, 6.5))

# ---- 左子图：全量采样散点图（透明度0.35避免过度重叠） ----
for p in period_order:
    subset = df[df['period'] == p]
    ax5.scatter(subset['distance'], subset['fare'], label=p,
                color=period_colors[p], alpha=0.35, s=6)
# 在图中添加相关系数标注框
corr = df['distance'].corr(df['fare'])
ax5.text(0.97, 0.05, f'Pearson r = {corr:.3f}\n(强正相关)',
         transform=ax5.transAxes, fontsize=12, ha='right', va='bottom',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow',
                   edgecolor='#CCCCCC', alpha=0.9))
# 标注每英里均价参考线
price_per_mile = df['fare'].sum() / df['distance'].sum()
x_ref = np.linspace(0, df['distance'].max(), 100)
ax5.plot(x_ref, price_per_mile * x_ref, 'k--', linewidth=1, alpha=0.35)
ax5.text(df['distance'].max() * 0.75, price_per_mile * df['distance'].max() * 0.72,
         f'均价 ${price_per_mile:.2f}/mi', fontsize=9, color='#555555', rotation=38)
ax5.set_title('距离 vs 总费用（全量采样5万条，按时段着色）', fontsize=14, fontweight='bold')
ax5.set_xlabel('距离 (miles)')
ax5.set_ylabel('总费用 ($)')
ax5.legend(markerscale=4, fontsize=9)

# ---- 右子图：减少样本 + seaborn回归线，突出整体趋势 ----
df_sub = df.sample(n=5000, random_state=42)
for p in period_order:
    subset = df_sub[df_sub['period'] == p]
    ax6.scatter(subset['distance'], subset['fare'], label=p,
                color=period_colors[p], alpha=0.5, s=5)
sns.regplot(data=df_sub, x='distance', y='fare', scatter=False,
            ax=ax6, color='black', line_kws={'linewidth': 2.5, 'linestyle': '--'})
# 计算并标注回归方程（用numpy多项式拟合，避免依赖sklearn）
slope, intercept = np.polyfit(df_sub['distance'], df_sub['fare'], 1)
pred = slope * df_sub['distance'] + intercept
ss_res = np.sum((df_sub['fare'] - pred) ** 2)
ss_tot = np.sum((df_sub['fare'] - df_sub['fare'].mean()) ** 2)
r2 = 1 - ss_res / ss_tot
eq_text = f'回归方程: 费用 = {intercept:.1f} + {slope:.1f} × 距离'
ax6.text(0.97, 0.05, eq_text + f'\nR² = {r2:.3f}',
         transform=ax6.transAxes, fontsize=11, ha='right', va='bottom',
         bbox=dict(boxstyle='round,pad=0.5', facecolor='lightyellow',
                   edgecolor='#CCCCCC', alpha=0.9))
ax6.set_title('距离 vs 总费用（采样5000条 + 全局回归线）', fontsize=14, fontweight='bold')
ax6.set_xlabel('距离 (miles)')
ax6.set_ylabel('总费用 ($)')
ax6.legend(markerscale=4, fontsize=9)

plt.tight_layout()
plt.savefig('output_distance_fare_scatter.png', dpi=150, bbox_inches='tight')
plt.show()

# ==================== 6. 图表4：24小时双Y轴趋势图 ====================
# 柱状图(左轴) = 每小时的订单量，折线(右轴) = 平均费用和中位数费用
# 橙色半透明区域标注早晚高峰(7-9, 17-19)，方便观察高峰期的供需变化
# 预期发现：费用峰值出现在凌晨（长途机场单多），订单量峰值出现在早晚高峰（通勤）

# 按小时聚合：订单量、平均费用、平均距离、中位数费用（中位数比均值更抗极端值）
hourly = df.groupby('hour').agg(
    orders=('fare', 'count'),
    avg_fare=('fare', 'mean'),
    avg_dist=('distance', 'mean'),
    median_fare=('fare', 'median')
).reindex(range(24), fill_value=0).reset_index()

fig4, ax1 = plt.subplots(figsize=(14, 6))

# ---- 左Y轴：订单量（面积图 + 折线） ----
ax1.fill_between(hourly['hour'], hourly['orders'], alpha=0.25, color='lightblue')
ax1.plot(hourly['hour'], hourly['orders'], 'b-', linewidth=2.5, label='订单量')
# 标注订单量峰值和谷值
peak_hour = hourly.loc[hourly['orders'].idxmax()]
valley_hour = hourly.loc[hourly['orders'].idxmin()]
ax1.annotate(f'峰值: {int(peak_hour["orders"])}单 ({int(peak_hour["hour"])}:00)',
             xy=(peak_hour['hour'], peak_hour['orders']),
             xytext=(peak_hour['hour'] + 0.8, peak_hour['orders'] * 0.92),
             fontsize=9, color='#1A5276', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#1A5276', lw=1.3),
             bbox=dict(boxstyle='round,pad=0.3', facecolor='#D6EAF8', alpha=0.8))
ax1.annotate(f'谷值: {int(valley_hour["orders"])}单 ({int(valley_hour["hour"])}:00)',
             xy=(valley_hour['hour'], valley_hour['orders']),
             xytext=(valley_hour['hour'] + 1.2, valley_hour['orders'] * 1.8),
             fontsize=9, color='#1A5276', fontweight='bold',
             arrowprops=dict(arrowstyle='->', color='#1A5276', lw=1.3))
ax1.set_xlabel('小时', fontsize=12)
ax1.set_ylabel('订单量', color='#2F5496', fontsize=12)
ax1.tick_params(axis='y', labelcolor='#2F5496')

# ---- 右Y轴：平均费用 + 中位数费用 ----
ax2_ = ax1.twinx()
ax2_.plot(hourly['hour'], hourly['avg_fare'], 'D-', color='#C55A11',
          linewidth=2, markersize=6, label='平均费用')
ax2_.plot(hourly['hour'], hourly['median_fare'], 's--', color='#ED7D31',
          linewidth=1.5, markersize=4, label='中位数费用', alpha=0.7)
# 标注费用最高点
peak_fare = hourly.loc[hourly['avg_fare'].idxmax()]
ax2_.annotate(f'费用最高\n${peak_fare["avg_fare"]:.1f} ({int(peak_fare["hour"])}:00)',
              xy=(peak_fare['hour'], peak_fare['avg_fare']),
              xytext=(peak_fare['hour'] + 0.5, peak_fare['avg_fare'] + 0.5),
              fontsize=9, color='#7B241C', fontweight='bold',
              arrowprops=dict(arrowstyle='->', color='#7B241C', lw=1.3))
ax2_.set_ylabel('费用 ($)', color='#C55A11', fontsize=12)
ax2_.tick_params(axis='y', labelcolor='#C55A11')

# ---- 用半透明色块标注早晚高峰时段 ----
ymax = ax1.get_ylim()[1]
for start, end, label, color in [(7, 9, '早高峰', 'orange'), (17, 19, '晚高峰', 'orangered')]:
    ax1.axvspan(start, end, alpha=0.1, color=color)
    ax1.text(start + 1, ymax * 0.93, label, ha='center', fontsize=11,
             fontweight='bold', color=color)

# ---- 合并左右Y轴的图例 ----
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2_.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10)
plt.title('24小时订单量、平均费用与中位数费用变化趋势', fontsize=16, fontweight='bold')
plt.xticks(range(24))
plt.tight_layout()
plt.savefig('output_24h_trend.png', dpi=150, bbox_inches='tight')
plt.show()

# ==================== 7. 图表5：距离-时段热力图 ====================
# 将距离分箱(9个区间) × 小时(24行) = 交叉透视表，颜色深浅 = 订单密度
# 颜色越亮(黄/橙)表示该距离区间在该时段订单越多，可发现出行距离的时间偏好
# 预期发现：白天平峰时段短中途(1-5mi)订单集中；凌晨中长途(8-20mi)相对更多

# 将连续距离离散化为区间，使用不等宽分箱以适应数据分布（大部分行程集中在短途）
df['dist_bin'] = pd.cut(df['distance'],
                         bins=[0, 1, 2, 3, 5, 8, 12, 20, 50, 100],
                         labels=['0-1', '1-2', '2-3', '3-5', '5-8', '8-12', '12-20', '20-50', '50+'])
# 透视表：行=小时，列=距离区间，值=订单计数
pivot = df.pivot_table(values='fare', index='hour', columns='dist_bin', aggfunc='count')
fig5, ax_heat = plt.subplots(figsize=(16, 7))
sns.heatmap(pivot, cmap='YlOrRd', annot=True, fmt='.0f', linewidths=0.5,
            cbar_kws={'label': '订单数'}, annot_kws={'size': 7}, ax=ax_heat)
# 标注订单最集中的区域
max_cell = pivot.stack().idxmax()
max_val = pivot.loc[max_cell]
ax_heat.annotate(f'最密集\n{int(max_val)}单',
                 xy=(pivot.columns.get_loc(max_cell[1]) + 0.5, max_cell[0] + 0.5),
                 fontsize=9, color='#1A5276', fontweight='bold', ha='center',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='#1A5276', alpha=0.85))
# 标注凌晨长途区域
ax_heat.annotate('凌晨长途\n订单集中',
                 xy=(pivot.columns.get_loc('12-20') + 0.5, 3 + 0.5),
                 fontsize=8, color='#7B241C', fontweight='bold', ha='center',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='#FADBD8', edgecolor='#C0392B', alpha=0.85))
ax_heat.set_title('不同距离区间与小时的订单密度热力图', fontsize=16, fontweight='bold')
ax_heat.set_xlabel('距离区间 (miles)', fontsize=12)
ax_heat.set_ylabel('小时 (0-23)', fontsize=12)
plt.tight_layout()
plt.savefig('output_heatmap.png', dpi=150, bbox_inches='tight')
plt.show()

# ==================== 8. 图表6：交互式三维散点图 (Plotly) ====================
fig3d = px.scatter_3d(
    df.sample(n=8000, random_state=42),
    x='hour', y='distance', z='fare',
    color='period',
    color_discrete_map=period_colors,
    title='<b>时段-距离-费用三维关联（2026年1月 NYC FHVHV数据）</b>',
    labels={'hour': '出行小时', 'distance': '距离(miles)', 'fare': '总费用($)'},
    opacity=0.7
)
fig3d.update_layout(
    scene=dict(
        xaxis=dict(tickmode='linear', tick0=0, dtick=3, title='出行小时'),
        yaxis=dict(title='距离(miles)'),
        zaxis=dict(title='总费用($)')
    ),
    height=700,
    margin=dict(l=0, r=0, b=0, t=45)
)
fig3d.write_html('output_3d_scatter.html')
print("  已保存: output_3d_scatter.html (交互式3D散点图)")
fig3d.show()

# ==================== 9. 图表7：交互式24小时趋势 ====================
hourly_melt = hourly.melt(id_vars='hour', value_vars=['avg_fare', 'avg_dist'],
                          var_name='指标', value_name='数值')
hourly_melt['指标'] = hourly_melt['指标'].map({'avg_fare': '平均费用($)', 'avg_dist': '平均距离(miles)'})

fig_line = px.line(hourly_melt, x='hour', y='数值', color='指标',
                   markers=True,
                   title='<b>24小时平均费用与平均距离变化（交互式）</b>',
                   labels={'hour': '小时', '数值': '数值'})
fig_line.update_traces(line=dict(width=2.5))
fig_line.update_layout(
    legend_title='',
    hovermode='x unified',
    legend=dict(orientation='h', yanchor='bottom', y=1.02)
)
fig_line.write_html('output_24h_interactive.html')
print("  已保存: output_24h_interactive.html (交互式24小时趋势)")
fig_line.show()

# ==================== 10. 输出关键统计摘要 ====================
print("\n" + "=" * 65)
print("  2026年1月 NYC FHVHV 网约车数据 — 关键统计摘要")
print("=" * 65)
print(f"  采样条数: {len(df)} (原始数据 {len(df_full):,} 条)")
print(f"  总体平均距离: {df['distance'].mean():.2f} miles")
print(f"  总体平均总费用: ${df['fare'].mean():.2f}")
print(f"  总体平均基础费: ${df['base_passenger_fare'].mean():.2f}")
print(f"  距离-费用相关系数: {df['distance'].corr(df['fare']):.4f}")
print()
print("  各时段核心指标:")
print(f"  {'时段':<18} {'订单数':>6} {'平均距离(mi)':>13} {'平均费用($)':>12} {'均价($/mi)':>11}")
print("  " + "-" * 62)
for p in period_order:
    sub = df[df['period'] == p]
    if len(sub) > 0:
        print(f"  {p:<18} {len(sub):>6} {sub['distance'].mean():>13.2f} "
              f"${sub['fare'].mean():>11.2f} ${sub['fare'].sum()/sub['distance'].sum():>10.2f}")
print()
print("  所有图表已生成完毕！")
print("  静态图片: output_period_order_fare.png, output_weekday_vs_weekend.png,")
print("            output_distance_fare_scatter.png, output_24h_trend.png, output_heatmap.png")
print("  交互式HTML: output_3d_scatter.html, output_24h_interactive.html")