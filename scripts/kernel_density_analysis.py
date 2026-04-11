#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
南京乡村旅游点核密度分析脚本
功能：基于旅游点坐标，进行核密度分析并生成热力图
"""

import arcpy
from arcpy.sa import *
import os

# 设置环境
arcpy.env.overwriteOutput = True
arcpy.CheckOutExtension("Spatial")

# 路径设置
work_dir = "/home/bell/YJ"
result_dir = os.path.join(work_dir, "Result")
if not os.path.exists(result_dir):
    os.makedirs(result_dir)

# 输出文件路径
output_gdb = os.path.join(result_dir, "rural_tourism_analysis.gdb")
point_fc = os.path.join(output_gdb, "tourism_points")
kernel_density_output = os.path.join(result_dir, "nanjing_tourism_kde.tif")
output_map = os.path.join(result_dir, "南京乡村旅游点空间集聚热力图.png")

# 创建地理数据库
if not arcpy.Exists(output_gdb):
    arcpy.CreateFileGDB_management(result_dir, "rural_tourism_analysis.gdb")
    print(f"已创建地理数据库: {output_gdb}")

# 定义坐标系统 (WGS84)
spatial_ref = arcpy.SpatialReference(4326)

# 旅游点数据 (名称, 级别, 经度, 纬度, 所属区域)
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

print(f"总共 {len(tourism_data)} 个乡村旅游点")

# 创建点要素类
if arcpy.Exists(point_fc):
    arcpy.Delete_management(point_fc)

arcpy.CreateFeatureclass_management(
    output_gdb,
    "tourism_points",
    "POINT",
    spatial_reference=spatial_ref
)

# 添加字段
arcpy.AddField_management(point_fc, "Name", "TEXT", field_length=100)
arcpy.AddField_management(point_fc, "Level", "TEXT", field_length=50)
arcpy.AddField_management(point_fc, "District", "TEXT", field_length=50)
arcpy.AddField_management(point_fc, "Longitude", "DOUBLE")
arcpy.AddField_management(point_fc, "Latitude", "DOUBLE")

print("正在插入旅游点数据...")
# 插入数据
with arcpy.da.InsertCursor(point_fc, ["SHAPE@XY", "Name", "Level", "Longitude", "Latitude", "District"]) as cursor:
    for name, level, lon, lat, district in tourism_data:
        cursor.insertRow([(lon, lat), name, level, lon, lat, district])

print(f"已创建点要素: {point_fc}")
print(f"共导入 {len(tourism_data)} 个点")

# 计算南京市域范围（基于数据点的边界扩展）
lons = [d[2] for d in tourism_data]
lats = [d[3] for d in tourism_data]
min_lon, max_lon = min(lons), max(lons)
min_lat, max_lat = min(lats), max(lats)

print(f"\n数据范围:")
print(f"经度: {min_lon:.4f} - {max_lon:.4f}")
print(f"纬度: {min_lat:.4f} - {max_lat:.4f}")

# 计算合适的搜索半径
# 南京市东西约120km，南北约150km
# 在纬度31-32度，1度经度约为96km，1度纬度约为111km
lon_range = max_lon - min_lon  # 约0.71度 ≈ 68km
lat_range = max_lat - min_lat  # 约1.15度 ≈ 128km

# 搜索半径设置为数据范围的15%，约15-20km，可以很好地展现集聚模式
search_radius = max(lon_range, lat_range) * 0.15
search_radius_km = search_radius * 111  # 转换为公里（近似）

print(f"\n核密度分析参数:")
print(f"搜索半径: {search_radius:.4f} 度 (约 {search_radius_km:.1f} 公里)")

# 像元大小：设置为搜索半径的1/10，保证足够精细的输出
cell_size = search_radius / 10
cell_size_m = cell_size * 111 * 1000  # 转换为米

print(f"像元大小: {cell_size:.6f} 度 (约 {cell_size_m:.0f} 米)")

# 设置分析环境
arcpy.env.extent = arcpy.Describe(point_fc).extent
arcpy.env.cellSize = cell_size

print(f"\n正在执行核密度分析...")
# 执行核密度分析
# population_field: NONE (假设每个点权重相同)
# area_unit_scale_factor: SQUARE_KILOMETERS
kde_raster = KernelDensity(
    point_fc,
    "NONE",
    cell_size,
    search_radius,
    "SQUARE_KILOMETERS"
)

# 保存结果
kde_raster.save(kernel_density_output)
print(f"核密度栅格已保存: {kernel_density_output}")

# 获取统计信息
result = arcpy.GetRasterProperties_management(kernel_density_output, "MEAN")
mean_density = float(result.getOutput(0))
result = arcpy.GetRasterProperties_management(kernel_density_output, "MAXIMUM")
max_density = float(result.getOutput(0))

print(f"\n密度统计:")
print(f"平均密度: {mean_density:.4f} 点/平方公里")
print(f"最大密度: {max_density:.4f} 点/平方公里")

print("\n核密度分析完成！")
print(f"输出文件: {kernel_density_output}")

# 创建地图可视化
print("\n正在创建可视化地图...")
try:
    # 创建新地图文档
    aprx = arcpy.mp.ArcGISProject("CURRENT")
    map_obj = aprx.listMaps()[0] if aprx.listMaps() else aprx.createMap("Map", "2D")

    # 添加核密度图层
    kde_layer = map_obj.addDataFromPath(kernel_density_output)

    # 添加旅游点图层
    points_layer = map_obj.addDataFromPath(point_fc)

    print("地图创建完成！")
    print("请在ArcGIS Pro中手动设置图层符号和颜色方案")
    print("建议配色方案: 黄-橙-红 (Yellow-Orange-Red) 热力图配色")

except Exception as e:
    print(f"自动创建地图失败: {e}")
    print("请手动在ArcGIS Pro中添加以下图层:")
    print(f"1. 核密度栅格: {kernel_density_output}")
    print(f"2. 旅游点: {point_fc}")

print("\n" + "="*60)
print("分析完成！下一步操作建议：")
print("="*60)
print("1. 在ArcGIS Pro中打开项目")
print("2. 添加南京市行政区边界作为底图")
print(f"3. 添加核密度栅格: {kernel_density_output}")
print(f"4. 添加旅游点图层: {point_fc}")
print("5. 设置核密度图层符号系统:")
print("   - 选择'拉伸'渲染")
print("   - 配色方案: Yellow-Orange-Red 或 Yellow-Red")
print("   - 设置透明度: 30-40%")
print("6. 设置旅游点符号:")
print("   - 国家级: 大红色圆点")
print("   - 省级: 橙色圆点")
print("7. 添加图例、标题、指北针、比例尺")
print(f"8. 导出地图到: {output_map}")
print("="*60)
