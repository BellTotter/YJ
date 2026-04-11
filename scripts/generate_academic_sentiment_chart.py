"""
生成学术级情感分析图 - 适合论文发表
包含饼图和柱状图的组合图表
"""

import csv
import os
from collections import defaultdict
import matplotlib.pyplot as plt
import matplotlib
from matplotlib import font_manager
matplotlib.use('Agg')

# 配置参数
DPI = 300
WIDTH_CM = 16  # 双栏图，显示两个子图
HEIGHT_CM = 6
FONT_PATH = os.path.expanduser('~/.fonts/SimHei.ttf')

# 配色方案
COLOR_POSITIVE = '#43E97B'  # 正面-绿色
COLOR_NEUTRAL = '#4FACFE'   # 中性-蓝色
COLOR_NEGATIVE = '#FA709A'  # 负面-粉色

# 转换尺寸（cm -> inches）
width_inch = WIDTH_CM / 2.54
height_inch = HEIGHT_CM / 2.54

# 配置中文字体
font_prop = font_manager.FontProperties(fname=FONT_PATH)
plt.rcParams['font.family'] = font_prop.get_name()
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

def load_sentiment_data(csv_file):
    """加载情感分析数据"""
    sentiment_counts = defaultdict(int)
    try:
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sentiment = row['情感倾向']
                sentiment_counts[sentiment] += 1
        print(f"✓ 加载了 {sum(sentiment_counts.values())} 条情感数据")
        print(f"  正面: {sentiment_counts['正面']} 条")
        print(f"  中性: {sentiment_counts['中性']} 条")
        print(f"  负面: {sentiment_counts['负面']} 条")
    except Exception as e:
        print(f"加载数据失败: {e}")
        raise
    return sentiment_counts

def generate_sentiment_chart(sentiment_counts, output_file):
    """生成学术级情感分析图"""
    print(f"\n生成情感分析图: {output_file}")

    try:
        # 准备数据
        labels = ['正面', '中性', '负面']
        counts = [sentiment_counts['正面'], sentiment_counts['中性'], sentiment_counts['负面']]
        colors = [COLOR_POSITIVE, COLOR_NEUTRAL, COLOR_NEGATIVE]
        total = sum(counts)
        percentages = [count / total * 100 for count in counts]

        # 创建图表
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(width_inch, height_inch), dpi=DPI)

        # 左侧：饼图
        wedges, texts, autotexts = ax1.pie(
            counts,
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontproperties': font_prop, 'fontsize': 10}
        )

        # 设置百分比文字样式
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(11)

        ax1.set_title('情感分布', fontproperties=font_prop, fontsize=12, pad=10)

        # 右侧：横向柱状图
        y_pos = range(len(labels))
        bars = ax2.barh(y_pos, counts, color=colors, height=0.6)

        # 添加数值标签
        for i, (bar, count) in enumerate(zip(bars, counts)):
            width = bar.get_width()
            ax2.text(width + 2, bar.get_y() + bar.get_height() / 2,
                    f'{count}条 ({percentages[i]:.1f}%)',
                    ha='left', va='center',
                    fontproperties=font_prop, fontsize=10)

        ax2.set_yticks(y_pos)
        ax2.set_yticklabels(labels, fontproperties=font_prop, fontsize=10)
        ax2.set_xlabel('评论数量', fontproperties=font_prop, fontsize=10)
        ax2.set_title('情感统计', fontproperties=font_prop, fontsize=12, pad=10)
        ax2.set_xlim(0, max(counts) * 1.3)

        # 移除顶部和右侧边框
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)

        # 调整布局
        plt.tight_layout()

        # 保存为PDF
        plt.savefig(output_file, format='pdf', dpi=DPI, bbox_inches='tight')
        plt.close()

        print(f"✓ 情感分析图已保存: {output_file}")

        # 获取文件大小
        file_size = os.path.getsize(output_file)
        print(f"  文件大小: {file_size / 1024:.2f} KB")

    except Exception as e:
        print(f"生成情感分析图失败: {e}")
        raise

def main():
    """主函数"""
    print("=" * 70)
    print("生成学术级情感分析图")
    print("=" * 70)

    # 输入输出路径
    data_file = '/home/bell/YJ/Result/情感分析报告.csv'
    output_file = '/home/bell/YJ/Result/figures/情感分析图.pdf'

    # 加载数据
    sentiment_counts = load_sentiment_data(data_file)

    # 生成情感分析图
    generate_sentiment_chart(sentiment_counts, output_file)

    print("\n" + "=" * 70)
    print("✓ 情感分析图生成完成！")
    print("=" * 70)

if __name__ == '__main__':
    main()
