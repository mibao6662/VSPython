import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

X = ['中医学院', '中西医临床学院', '针灸推拿学院', '药学院',
     '医药信息工程学院', '医药经济管理学院', '人文与国际教育交流学院']
Y = [1024, 1537, 982, 1058, 967, 754, 369]

colors = ['#6A9FB5', '#D4A574', '#7BA780', '#C17A8E',
          '#5D8CA8', '#A087C7', '#E29B6D']

plt.figure(figsize=(12, 6))
bars = plt.bar(X, Y, color=colors, width=0.6, edgecolor='white', linewidth=0.8)

for bar, val in zip(bars, Y):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 10,
             str(val), ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.title('安徽中医药大学2014级各学院本科生人数统计图', fontsize=16, fontweight='bold', pad=15)
plt.xlabel('学院', fontsize=13)
plt.ylabel('学生人数', fontsize=13)
plt.xticks(rotation=15, fontsize=10)
plt.yticks(fontsize=10)
plt.ylim(0, max(Y) * 1.15)

ax = plt.gca()
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.set_axisbelow(True)
ax.yaxis.grid(True, linestyle='--', alpha=0.4)

plt.tight_layout()
plt.show()
