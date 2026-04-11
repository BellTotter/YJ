"""
生成学术级语义网络图 - 适合论文发表
展示词汇之间的关联关系
"""

import csv
import os
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib
from matplotlib import font_manager
import numpy as np
matplotlib.use('Agg')

# 配置参数
DPI = 300
WIDTH_CM = 12
HEIGHT_CM = 12
FONT_PATH = os.path.expanduser('~/.fonts/SimHei.ttf')

# 转换尺寸（cm -> inches）
width_inch = WIDTH_CM / 2.54
height_inch = HEIGHT_CM / 2.54

# 配置中文字体
font_prop = font_manager.FontProperties(fname=FONT_PATH, size=9)
plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False

def load_semantic_data(csv_file):
    """加载语义网络数据"""
    edges = []
    nodes = set()
    try:
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                center = row['中心词']
                related = row['关联词']
                strength = int(row['关联强度'])
                edges.append((center, related, strength))
                nodes.add(center)
                nodes.add(related)
        print(f"✓ 加载了 {len(edges)} 条关联关系")
        print(f"  涉及 {len(nodes)} 个词汇")
    except Exception as e:
        print(f"加载数据失败: {e}")
        raise
    return edges, nodes

def generate_semantic_network(edges, nodes, output_file):
    """生成学术级语义网络图"""
    print(f"\n生成语义网络图: {output_file}")

    try:
        # 创建图对象
        G = nx.Graph()

        # 添加节点和边
        for center, related, strength in edges:
            G.add_edge(center, related, weight=strength)

        # 创建图表
        fig, ax = plt.subplots(figsize=(width_inch, height_inch), dpi=DPI)

        # 使用spring布局
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)

        # 计算节点大小（根据度数）
        degrees = dict(G.degree())
        node_sizes = [degrees[node] * 300 + 500 for node in G.nodes()]

        # 获取边的权重
        edge_weights = [G[u][v]['weight'] for u, v in G.edges()]
        max_weight = max(edge_weights) if edge_weights else 1
        edge_widths = [w / max_weight * 3 for w in edge_weights]

        # 绘制边
        nx.draw_networkx_edges(
            G, pos,
            width=edge_widths,
            alpha=0.4,
            edge_color='#CCCCCC',
            ax=ax
        )

        # 绘制节点
        nx.draw_networkx_nodes(
            G, pos,
            node_size=node_sizes,
            node_color='#4FACFE',
            alpha=0.8,
            linewidths=2,
            edgecolors='#2E86AB',
            ax=ax
        )

        # 绘制标签
        nx.draw_networkx_labels(
            G, pos,
            font_family=font_prop.get_name(),
            font_size=9,
            font_weight='bold',
            font_color='#333333',
            ax=ax
        )

        # 设置标题
        ax.set_title('语义网络分析', fontproperties=font_prop, fontsize=14, pad=15)

        # 移除坐标轴
        ax.axis('off')

        # 调整布局
        plt.tight_layout()

        # 保存为PDF
        plt.savefig(output_file, format='pdf', dpi=DPI, bbox_inches='tight')
        plt.close()

        print(f"✓ 语义网络图已保存: {output_file}")

        # 获取文件大小
        file_size = os.path.getsize(output_file)
        print(f"  文件大小: {file_size / 1024:.2f} KB")

        # 打印网络统计
        print(f"\n网络统计:")
        print(f"  节点数: {G.number_of_nodes()}")
        print(f"  边数: {G.number_of_edges()}")
        print(f"  平均度数: {sum(degrees.values()) / len(degrees):.2f}")

    except Exception as e:
        print(f"生成语义网络图失败: {e}")
        raise

def main():
    """主函数"""
    print("=" * 70)
    print("生成学术级语义网络图")
    print("=" * 70)

    # 输入输出路径
    data_file = '/home/bell/YJ/Result/语义网络数据.csv'
    output_file = '/home/bell/YJ/Result/figures/语义网络图.pdf'

    # 加载数据
    edges, nodes = load_semantic_data(data_file)

    # 生成语义网络图
    generate_semantic_network(edges, nodes, output_file)

    print("\n" + "=" * 70)
    print("✓ 语义网络图生成完成！")
    print("=" * 70)

if __name__ == '__main__':
    main()
