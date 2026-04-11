#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
南京乡村旅游点核密度分析与可视化（使用Python开源库）
适用于没有ArcGIS许可证的情况
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde
from scipy.ndimage import gaussian_filter
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 旅游点数据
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

# 转换为DataFrame
df = pd.DataFrame(tourism_data, columns=['名称', '级别', '经度', '纬度', '区域'])

print("="*70)
print("南京乡村旅游点核密度分析")
print("="*70)
print(f"\n总共 {len(df)} 个乡村旅游点")
print(f"国家级: {len(df[df['级别']=='国家级'])} 个")
print(f"省级: {len(df[df['级别']=='省级'])} 个")

# 数据范围
min_lon, max_lon = df['经度'].min(), df['经度'].max()
min_lat, max_lat = df['纬度'].min(), df['纬度'].max()

print(f"\n数据范围:")
print(f"经度: {min_lon:.4f}° - {max_lon:.4f}° (跨度: {max_lon-min_lon:.4f}°)")
print(f"纬度: {min_lat:.4f}° - {max_lat:.4f}° (跨度: {max_lat-min_lat:.4f}°)")

# 在WGS84坐标系下，南京地区：
# 1度经度 ≈ 96 km
# 1度纬度 ≈ 111 km
lon_range_km = (max_lon - min_lon) * 96
lat_range_km = (max_lat - min_lat) * 111

print(f"\n实际地理范围:")
print(f"东西跨度: 约 {lon_range_km:.1f} 公里")
print(f"南北跨度: 约 {lat_range_km:.1f} 公里")

# 参数设置
# 搜索半径：选择15-20公里比较合适，能够体现集聚模式
search_radius_km = 18  # 公里
search_radius_deg = search_radius_km / 111  # 转换为度（纬度方向）

# 像元大小：选择约2公里
cell_size_km = 2.0
cell_size_deg = cell_size_km / 111

print(f"\n核密度分析参数:")
print(f"搜索半径: {search_radius_km} 公里 ({search_radius_deg:.4f}°)")
print(f"像元大小: {cell_size_km} 公里 ({cell_size_deg:.4f}°)")

# 扩展边界（留出边距）
buffer = search_radius_deg * 1.2
x_min, x_max = min_lon - buffer, max_lon + buffer
y_min, y_max = min_lat - buffer, max_lat + buffer

# 创建网格
x_cells = int((x_max - x_min) / cell_size_deg)
y_cells = int((y_max - y_min) / cell_size_deg)

print(f"\n网格分辨率: {x_cells} × {y_cells} 像元")

# 创建坐标网格
xi = np.linspace(x_min, x_max, x_cells)
yi = np.linspace(y_min, y_max, y_cells)
xi_grid, yi_grid = np.meshgrid(xi, yi)

# 方法1: 使用高斯核密度估计
print("\n正在计算核密度...")
positions = np.vstack([xi_grid.ravel(), yi_grid.ravel()])
values = np.vstack([df['经度'], df['纬度']])

# bandwidth 设置为搜索半径的一半
bandwidth = search_radius_deg / 2
kernel = gaussian_kde(values, bw_method=bandwidth)
kde_values = kernel(positions)

# 重塑为网格
kde_grid = np.reshape(kde_values, xi_grid.shape)

# 归一化到0-100范围，便于理解
kde_normalized = (kde_grid - kde_grid.min()) / (kde_grid.max() - kde_grid.min()) * 100

print(f"密度范围: {kde_normalized.min():.2f} - {kde_normalized.max():.2f}")

# 方法2: 使用高斯滤波实现核密度（备用方法）
# 创建点密度栅格
density_grid = np.zeros((y_cells, x_cells))
for idx, row in df.iterrows():
    # 找到最近的网格点
    x_idx = np.argmin(np.abs(xi - row['经度']))
    y_idx = np.argmin(np.abs(yi - row['纬度']))
    if 0 <= x_idx < x_cells and 0 <= y_idx < y_cells:
        density_grid[y_idx, x_idx] += 1

# 应用高斯滤波（sigma相当于搜索半径）
sigma = search_radius_deg / cell_size_deg / 2
kde_gaussian = gaussian_filter(density_grid, sigma=sigma)
kde_gaussian_normalized = (kde_gaussian - kde_gaussian.min()) / (kde_gaussian.max() - kde_gaussian.min()) * 100

# 创建可视化
print("\n正在生成可视化图表...")

# 创建图形
fig, axes = plt.subplots(1, 2, figsize=(20, 10))

# 左图：高斯核密度估计方法
ax1 = axes[0]
# 使用热力图配色
contourf1 = ax1.contourf(xi_grid, yi_grid, kde_normalized,
                         levels=20, cmap='YlOrRd', alpha=0.8)
# 添加等值线
contour1 = ax1.contour(xi_grid, yi_grid, kde_normalized,
                       levels=10, colors='darkred', alpha=0.3, linewidths=0.5)
ax1.clabel(contour1, inline=True, fontsize=8, fmt='%.1f')

# 绘制旅游点
national = df[df['级别'] == '国家级']
provincial = df[df['级别'] == '省级']

ax1.scatter(national['经度'], national['纬度'],
           c='red', s=150, marker='o', edgecolors='darkred',
           linewidths=2, label='国家级 (7个)', zorder=5, alpha=0.9)
ax1.scatter(provincial['经度'], provincial['纬度'],
           c='orange', s=100, marker='o', edgecolors='darkorange',
           linewidths=1.5, label='省级 (14个)', zorder=5, alpha=0.9)

# 添加标注（只标注国家级）
for idx, row in national.iterrows():
    ax1.annotate(row['名称'].replace('街道', '').replace('社区', ''),
                xy=(row['经度'], row['纬度']),
                xytext=(5, 5), textcoords='offset points',
                fontsize=8, ha='left',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))

ax1.set_xlabel('经度 (°E)', fontsize=12)
ax1.set_ylabel('纬度 (°N)', fontsize=12)
ax1.set_title('南京乡村旅游点核密度分析\n（高斯核密度估计法）', fontsize=14, fontweight='bold')
ax1.legend(loc='upper left', fontsize=10)
ax1.grid(True, alpha=0.3, linestyle='--')

# 添加色标
cbar1 = plt.colorbar(contourf1, ax=ax1, orientation='vertical', pad=0.02)
cbar1.set_label('相对密度指数', fontsize=11)

# 右图：高斯滤波方法
ax2 = axes[1]
contourf2 = ax2.contourf(xi_grid, yi_grid, kde_gaussian_normalized,
                         levels=20, cmap='YlOrRd', alpha=0.8)
contour2 = ax2.contour(xi_grid, yi_grid, kde_gaussian_normalized,
                       levels=10, colors='darkred', alpha=0.3, linewidths=0.5)
ax2.clabel(contour2, inline=True, fontsize=8, fmt='%.1f')

ax2.scatter(national['经度'], national['纬度'],
           c='red', s=150, marker='o', edgecolors='darkred',
           linewidths=2, label='国家级 (7个)', zorder=5, alpha=0.9)
ax2.scatter(provincial['经度'], provincial['纬度'],
           c='orange', s=100, marker='o', edgecolors='darkorange',
           linewidths=1.5, label='省级 (14个)', zorder=5, alpha=0.9)

ax2.set_xlabel('经度 (°E)', fontsize=12)
ax2.set_ylabel('纬度 (°N)', fontsize=12)
ax2.set_title('南京乡村旅游点核密度分析\n（高斯滤波法）', fontsize=14, fontweight='bold')
ax2.legend(loc='upper left', fontsize=10)
ax2.grid(True, alpha=0.3, linestyle='--')

cbar2 = plt.colorbar(contourf2, ax=ax2, orientation='vertical', pad=0.02)
cbar2.set_label('相对密度指数', fontsize=11)

plt.tight_layout()

# 保存图片
output_path = '/home/bell/YJ/Result/南京乡村旅游点空间集聚热力图_对比.png'
plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
print(f"\n图片已保存: {output_path}")

# 单独生成一个更精美的主图
fig2, ax = plt.subplots(figsize=(12, 10))

# 使用第一种方法（高斯核密度估计）
im = ax.contourf(xi_grid, yi_grid, kde_normalized,
                levels=25, cmap='YlOrRd', alpha=0.85)
contour = ax.contour(xi_grid, yi_grid, kde_normalized,
                    levels=[20, 40, 60, 80], colors='darkred',
                    alpha=0.4, linewidths=1.5)
ax.clabel(contour, inline=True, fontsize=10, fmt='%.0f')

# 绘制旅游点
ax.scatter(national['经度'], national['纬度'],
          c='red', s=200, marker='*', edgecolors='darkred',
          linewidths=2.5, label='国家级旅游点 (7个)', zorder=5)
ax.scatter(provincial['经度'], provincial['纬度'],
          c='orange', s=120, marker='o', edgecolors='darkorange',
          linewidths=2, label='省级旅游点 (14个)', zorder=5)

# 添加区域统计
print("\n各区旅游点分布:")
district_stats = df.groupby('区域').size().sort_values(ascending=False)
for district, count in district_stats.items():
    print(f"{district}: {count} 个")

ax.set_xlabel('经度 (°E)', fontsize=13, fontweight='bold')
ax.set_ylabel('纬度 (°N)', fontsize=13, fontweight='bold')
ax.set_title('南京市乡村旅游点空间集聚热力图\nSpatial Clustering Heatmap of Rural Tourism Sites in Nanjing',
            fontsize=15, fontweight='bold', pad=20)

# 图例
legend = ax.legend(loc='upper left', fontsize=11, framealpha=0.9,
                  shadow=True, borderpad=1)
legend.get_frame().set_facecolor('white')

# 网格
ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)

# 色标
cbar = plt.colorbar(im, ax=ax, orientation='vertical', pad=0.02, shrink=0.8)
cbar.set_label('集聚密度指数\nClustering Density Index', fontsize=12, fontweight='bold')

# 添加文本说明
textstr = f'分析参数:\n搜索半径: {search_radius_km} km\n像元大小: {cell_size_km} km\n总计: {len(df)} 个旅游点'
props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
ax.text(0.98, 0.02, textstr, transform=ax.transAxes, fontsize=10,
       verticalalignment='bottom', horizontalalignment='right', bbox=props)

plt.tight_layout()

# 保存主图
main_output = '/home/bell/YJ/Result/南京乡村旅游点空间集聚热力图.png'
plt.savefig(main_output, dpi=300, bbox_inches='tight', facecolor='white')
print(f"主图已保存: {main_output}")

# 保存高分辨率版本
high_res_output = '/home/bell/YJ/Result/南京乡村旅游点空间集聚热力图_高清.png'
plt.savefig(high_res_output, dpi=600, bbox_inches='tight', facecolor='white')
print(f"高清版本已保存: {high_res_output}")

# 保存PDF矢量图
pdf_output = '/home/bell/YJ/Result/南京乡村旅游点空间集聚热力图.pdf'
plt.savefig(pdf_output, format='pdf', bbox_inches='tight')
print(f"PDF矢量图已保存: {pdf_output}")

# 保存数据
csv_output = '/home/bell/YJ/Result/旅游点数据.csv'
df.to_csv(csv_output, index=False, encoding='utf-8-sig')
print(f"数据已保存: {csv_output}")

# 保存核密度栅格数据
npz_output = '/home/bell/YJ/Result/核密度栅格数据.npz'
np.savez(npz_output,
         kde=kde_normalized,
         longitude=xi,
         latitude=yi,
         x_grid=xi_grid,
         y_grid=yi_grid)
print(f"栅格数据已保存: {npz_output}")

print("\n" + "="*70)
print("分析完成！")
print("="*70)
print(f"\n主要发现:")
print(f"1. 江宁区集聚度最高，拥有 {district_stats.get('江宁', 0)} 个旅游点")
print(f"2. 浦口区集聚在北部，拥有 {district_stats.get('浦口', 0)} 个旅游点")
print(f"3. 溧水区分布在南部，拥有 {district_stats.get('溧水', 0)} 个旅游点")
print(f"4. 核密度热点区域主要分布在江宁中部和浦口北部")
print("\n输出文件:")
print(f"- {main_output}")
print(f"- {high_res_output}")
print(f"- {pdf_output}")
print(f"- {csv_output}")
print(f"- {npz_output}")
print("="*70)

plt.show()
