"""
生成学术级词云图 - 适合论文发表
"""

import csv
import os
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端

# 配置参数
DPI = 300
WIDTH_CM = 8
HEIGHT_CM = 6
FONT_PATH = os.path.expanduser('~/.fonts/SimHei.ttf')

# 转换尺寸（cm -> inches）
width_inch = WIDTH_CM / 2.54
height_inch = HEIGHT_CM / 2.54

def load_wordcloud_data(csv_file):
    """加载词云数据"""
    word_freq = {}
    try:
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                word = row['词汇']
                freq = int(row['频次'])
                word_freq[word] = freq
        print(f"✓ 加载了 {len(word_freq)} 个词汇")
    except Exception as e:
        print(f"加载数据失败: {e}")
        raise
    return word_freq

def generate_wordcloud(word_freq, output_file):
    """生成学术级词云图"""
    print(f"\n生成词云图: {output_file}")

    try:
        # 创建WordCloud对象
        wordcloud = WordCloud(
            width=int(width_inch * DPI),
            height=int(height_inch * DPI),
            font_path=FONT_PATH,
            background_color='white',
            max_words=50,
            relative_scaling=0.5,
            colormap='viridis',  # 使用学术友好的配色
            min_font_size=8,
            max_font_size=100,
            prefer_horizontal=0.7,
            scale=1
        ).generate_from_frequencies(word_freq)

        # 创建图表
        fig, ax = plt.subplots(figsize=(width_inch, height_inch), dpi=DPI)
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')

        # 调整布局
        plt.tight_layout(pad=0)

        # 保存为PDF
        plt.savefig(output_file, format='pdf', dpi=DPI, bbox_inches='tight', pad_inches=0.05)
        plt.close()

        print(f"✓ 词云图已保存: {output_file}")

        # 获取文件大小
        file_size = os.path.getsize(output_file)
        print(f"  文件大小: {file_size / 1024:.2f} KB")

    except Exception as e:
        print(f"生成词云图失败: {e}")
        raise

def main():
    """主函数"""
    print("=" * 70)
    print("生成学术级词云图")
    print("=" * 70)

    # 输入输出路径
    data_file = '/home/bell/YJ/Result/词云数据.csv'
    output_file = '/home/bell/YJ/Result/figures/词云图.pdf'

    # 加载数据
    word_freq = load_wordcloud_data(data_file)

    # 生成词云图
    generate_wordcloud(word_freq, output_file)

    print("\n" + "=" * 70)
    print("✓ 词云图生成完成！")
    print("=" * 70)

if __name__ == '__main__':
    main()
