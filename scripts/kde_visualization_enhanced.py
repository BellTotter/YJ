#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
南京乡村旅游点核密度热力图可视化
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # 在无GUI环境下使用
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from scipy.stats import gaussian_kde
import warnings
import os
warnings.filterwarnings('ignore')

# 配置中文字体 - 直接使用字体文件
simhei_path = '/home/bell/.fonts/SimHei.ttf'
if os.path.exists(simhei_path):
    chinese_font = fm.FontProperties(fname=simhei_path)
    print(f"使用中文字体: {simhei_path}")
else:
    print("警告: 未找到SimHei字体文件")
    chinese_font = fm.FontProperties()

# 设置默认字体（用于数字等）
plt.rcParams['axes.unicode_minus'] = False

# 数据
tourism_data = [
    ("黄龙岘茶文化村", "国家级", 118.729559, 31.806233, "江宁"),
    ("白马镇李巷村", "国家级", 119.142311, 31.523579, "溧水"),
    ("江浦街道不老村", "国家级", 118.610294, 32.09297, "浦口"),
    ("双塘社区大塘金村", "国家级", 118.723554, 31.852867, "江宁"),
    ("横溪街道石塘村", "国家级", 118.71479, 31.727657, "江宁"),
    ("三条垄田园慢村", "国家级", 119.064537, 31.374764, "溧水"),
    ("永宁街道大埝社区", "国家级", 118.616759, 32.127306, "浦口"),
    ("湖熟街道钱家渡村", "省级", 118.902523, 31.80052, "江宁"),
    ("砖墙街道石墙围村", "省级", 119.076717, 31.421579, "高淳"),
    ("西岗街道营防村", "省级", 119.028585, 32.107004, "六合"),
    ("谷里街道徐家院村", "省级", 118.677767, 31.84466, "江宁"),
    ("谷里街道公塘头村", "省级", 118.587885, 31.837974, "江宁"),
    ("永宁街道侯冲社区", "省级", 118.558488, 32.132576, "浦口"),
    ("星甸街道后圩村", "省级", 118.427704, 32.076423, "浦口"),
    ("汤山街道尚庄村", "省级", 118.979019, 32.030156, "江宁"),
    ("永宁街道联合村", "省级", 118.570738, 32.15609, "浦口"),
    ("晶桥镇石山下村", "省级", 119.074965, 31.507604, "溧水"),
    ("和凤镇诸家村", "省级", 119.007605, 31.422219, "溧水"),
    ("洪蓝街道傅家边社区", "省级", 119.017291, 31.571095, "溧水"),
    ("竹镇镇金磁村", "省级", 118.627446, 32.485809, "六合"),
    ("竹镇镇大泉村", "省级", 118.678595, 32.521742, "六合"),
]

df = pd.DataFrame(tourism_data, columns=['名称', '级别', '经度', '纬度', '区域'])

# 范围
min_lon, max_lon = df['经度'].min(), df['经度'].max()
min_lat, max_lat = df['纬度'].min(), df['纬度'].max()

# 参数
search_radius_km = 18
search_radius_deg = search_radius_km / 111
cell_size_km = 2
cell_size_deg = cell_size_km / 111

# 网格
buffer = search_radius_deg * 1.2
x_min, x_max = min_lon - buffer, max_lon + buffer
y_min, y_max = min_lat - buffer, max_lat + buffer

x_cells = int((x_max - x_min) / cell_size_deg)
y_cells = int((y_max - y_min) / cell_size_deg)

xi = np.linspace(x_min, x_max, x_cells)
yi = np.linspace(y_min, y_max, y_cells)
xi_grid, yi_grid = np.meshgrid(xi, yi)

# KDE
positions = np.vstack([xi_grid.ravel(), yi_grid.ravel()])
values = np.vstack([df['经度'], df['纬度']])

kernel = gaussian_kde(values, bw_method=search_radius_deg / 2)
kde = kernel(positions).reshape(xi_grid.shape)

kde_norm = (kde - kde.min()) / (kde.max() - kde.min()) * 100

# 绘图
print("正在生成可视化图表...")
fig, ax = plt.subplots(figsize=(14, 12), dpi=150)

# 绘制填充等高线（热力图）
levels = np.linspace(0, 100, 25)
cf = ax.contourf(xi_grid, yi_grid, kde_norm,
                 levels=levels, cmap='YlOrRd', alpha=0.6)

# 绘制等高线
cs = ax.contour(xi_grid, yi_grid, kde_norm,
                levels=[20, 40, 60, 80],
                colors='darkred', linewidths=1.5, alpha=0.8)
ax.clabel(cs, inline=True, fontsize=9, fmt='%d')

# 绘制点位
national = df[df['级别'] == '国家级']
provincial = df[df['级别'] == '省级']

ax.scatter(national['经度'], national['纬度'],
           c='red', s=200, marker='*',
           label=f'国家级 ({len(national)})',
           edgecolors='darkred', linewidths=1.5, zorder=5)

ax.scatter(provincial['经度'], provincial['纬度'],
           c='orange', s=120, marker='o',
           label=f'省级 ({len(provincial)})',
           edgecolors='darkorange', linewidths=1.5, zorder=5)

# 添加标注
for _, row in df.iterrows():
    # 清理名称
    name = row['名称'].replace('街道', '').replace('社区', '').replace('镇', '').replace('村', '')
    ax.annotate(name,
                xy=(row['经度'], row['纬度']),
                xytext=(5, 5),
                textcoords='offset points',
                fontsize=7,
                fontproperties=chinese_font,  # 使用中文字体
                bbox=dict(boxstyle='round,pad=0.3',
                          facecolor='white',
                          edgecolor='gray',
                          alpha=0.8),
                zorder=6)

# 图例和色标
legend = ax.legend(loc='upper right',
                   prop=chinese_font,  # 使用中文字体
                   fontsize=11,
                   framealpha=1.0,  # 完全不透明的背景
                   edgecolor='black',  # 黑色边框
                   fancybox=True,  # 圆角边框
                   shadow=True,  # 阴影效果
                   frameon=True,  # 显示边框
                   facecolor='white',  # 白色背景
                   borderpad=1,  # 内边距
                   labelspacing=0.8)  # 图例项之间的间距
legend.set_zorder(10)

cbar = plt.colorbar(cf, ax=ax, pad=0.02)
cbar.set_label('核密度值', fontsize=11, rotation=270, labelpad=20, fontproperties=chinese_font)

# 标签和标题 - 使用中文字体
ax.set_xlabel('经度', fontsize=12, fontproperties=chinese_font)
ax.set_ylabel('纬度', fontsize=12, fontproperties=chinese_font)
ax.set_title('南京乡村旅游点核密度热力图\n(搜索半径: {}km, 网格大小: {}km)'.format(
    search_radius_km, cell_size_km), fontsize=14, pad=15, fontproperties=chinese_font)

ax.grid(alpha=0.3, linestyle='--', linewidth=0.5)

plt.tight_layout()

# 保存图片
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
output_file = os.path.join(script_dir, '..', 'Figure', 'kde_visualization_enhanced.png')
os.makedirs(os.path.dirname(output_file), exist_ok=True)

plt.savefig(output_file, dpi=300, bbox_inches='tight', facecolor='white')
print(f"图表已保存至: {output_file}")

# 同时保存一个较小的预览版本
preview_file = os.path.join(script_dir, '..', 'Figure', 'kde_visualization_preview.png')
plt.savefig(preview_file, dpi=100, bbox_inches='tight', facecolor='white')
print(f"预览图已保存至: {preview_file}")

# 显示统计信息
print("\n=== 统计信息 ===")
print(f"总点位数: {len(df)}")
print(f"国家级: {len(national)}")
print(f"省级: {len(provincial)}")
print(f"覆盖区域: 经度 {min_lon:.3f}~{max_lon:.3f}, 纬度 {min_lat:.3f}~{max_lat:.3f}")
print(f"最大密度值: {kde_norm.max():.2f}")
print(f"网格分辨率: {x_cells} x {y_cells}")

plt.close()