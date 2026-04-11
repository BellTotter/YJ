#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
南京乡村旅游点游客感知网络文本分析
生成高频词云图、语义网络图、情感分析图等可视化结果
"""

import pandas as pd
import numpy as np
import jieba
import jieba.analyse
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import networkx as nx
from itertools import combinations
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class TouristPerceptionAnalyzer:
    """游客感知分析器"""

    def __init__(self, data_path, output_dir):
        self.data_path = data_path
        self.output_dir = output_dir
        self.df = None
        self.all_words = []
        self.word_freq = Counter()

        # 停用词列表
        self.stopwords = set([
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一',
            '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有',
            '看', '好', '自己', '这', '那', '里', '就是', '还', '可以', '这个', '能',
            '但', '与', '及', '等', '更', '被', '及其', '给', '对', '从', '太', '只',
            '但是', '并', '或', '因为', '所以', '如果', '虽然', '然后', '因此', '而且',
            '还是', '比较', '非常', '十分', '特别', '真', '真的', '挺', '蛮', '比',
            '较', '多', '少', '大', '小', '高', '低', '长', '短', '新', '旧', '好像',
            '觉得', '感觉', '认为', '表示', '成为', '作为', '由于', '随着', '对于',
            '关于', '各种', '各样', '什么', '怎么', '为什么', '哪里', '哪个', '谁',
            '啥', '咋', '吗', '呢', '吧', '啊', '呀', '哇', '哦', '嗯', '哈', '嘿'
        ])

        # 添加领域专用词
        jieba.add_word('农家乐', 100)
        jieba.add_word('民宿', 100)
        jieba.add_word('采摘', 100)
        jieba.add_word('亲子游', 100)
        jieba.add_word('周边游', 100)
        jieba.add_word('性价比', 100)
        jieba.add_word('停车场', 100)
        jieba.add_word('农家菜', 100)

    def load_data(self):
        """加载评论数据"""
        print("正在加载评论数据...")
        self.df = pd.read_csv(self.data_path, encoding='utf-8-sig')
        print(f"成功加载 {len(self.df)} 条评论数据")
        return self

    def segment_words(self):
        """分词处理"""
        print("正在进行分词处理...")

        for comment in self.df['comment_content'].dropna():
            # 分词
            words = jieba.lcut(str(comment))
            # 过滤停用词和单字词
            words = [w for w in words if w not in self.stopwords
                    and len(w) > 1
                    and not w.isdigit()
                    and not w.isspace()]
            self.all_words.extend(words)

        # 统计词频
        self.word_freq = Counter(self.all_words)
        print(f"分词完成，共提取 {len(self.word_freq)} 个不同词语")
        return self

    def generate_wordcloud(self, top_n=100):
        """生成词云图"""
        print("正在生成词云图...")

        # 准备词频数据
        word_freq_dict = dict(self.word_freq.most_common(top_n))

        # 创建词云
        wordcloud = WordCloud(
            font_path='/home/bell/.fonts/SimHei.ttf',
            width=1600,
            height=900,
            background_color='white',
            max_words=top_n,
            relative_scaling=0.5,
            colormap='viridis',
            margin=10
        ).generate_from_frequencies(word_freq_dict)

        # 绘图
        fig, ax = plt.subplots(figsize=(16, 9), dpi=150)
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        ax.set_title('南京乡村旅游点游客评论高频词云图',
                    fontsize=24, fontweight='bold', pad=20)

        plt.tight_layout()
        output_path = f"{self.output_dir}/01_高频词云图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=150)
        plt.close()
        print(f"词云图已保存至: {output_path}")
        return self

    def plot_top_words(self, top_n=30):
        """绘制高频词柱状图"""
        print("正在生成高频词统计图...")

        top_words = self.word_freq.most_common(top_n)
        words, counts = zip(*top_words)

        # 创建图表
        fig, ax = plt.subplots(figsize=(14, 10), dpi=150)

        # 使用渐变色
        colors = plt.cm.Blues(np.linspace(0.4, 0.8, len(words)))
        bars = ax.barh(range(len(words)), counts, color=colors)

        # 设置标签
        ax.set_yticks(range(len(words)))
        ax.set_yticklabels(words, fontsize=11)
        ax.set_xlabel('词频', fontsize=13, fontweight='bold')
        ax.set_title('南京乡村旅游点游客评论高频词TOP30',
                    fontsize=16, fontweight='bold', pad=15)

        # 添加数值标签
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count + max(counts)*0.01, i, str(count),
                   va='center', fontsize=9)

        # 反转y轴，使频率最高的在上方
        ax.invert_yaxis()

        # 添加网格
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)

        plt.tight_layout()
        output_path = f"{self.output_dir}/02_高频词统计TOP30.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=150)
        plt.close()
        print(f"高频词统计图已保存至: {output_path}")
        return self

    def build_semantic_network(self, top_n=50, min_cooccur=2):
        """构建语义网络"""
        print("正在构建语义网络...")

        # 获取高频词
        top_words_list = [word for word, _ in self.word_freq.most_common(top_n)]

        # 统计共现关系
        cooccur_dict = Counter()

        for comment in self.df['comment_content'].dropna():
            words = jieba.lcut(str(comment))
            words = [w for w in words if w in top_words_list]

            # 计算共现
            if len(words) >= 2:
                for pair in combinations(sorted(set(words)), 2):
                    cooccur_dict[pair] += 1

        # 过滤低频共现
        cooccur_dict = {k: v for k, v in cooccur_dict.items() if v >= min_cooccur}

        # 构建网络
        G = nx.Graph()

        # 添加节点（词频作为节点大小）
        for word, freq in self.word_freq.most_common(top_n):
            G.add_node(word, weight=freq)

        # 添加边（共现次数作为边权重）
        for (word1, word2), weight in cooccur_dict.items():
            G.add_edge(word1, word2, weight=weight)

        # 绘制网络图
        fig, ax = plt.subplots(figsize=(18, 18), dpi=150)

        # 使用spring布局
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)

        # 计算节点大小和颜色
        node_sizes = [G.nodes[node]['weight'] * 50 for node in G.nodes()]
        node_colors = [G.nodes[node]['weight'] for node in G.nodes()]

        # 计算边的宽度
        edge_widths = [G[u][v]['weight'] * 0.5 for u, v in G.edges()]

        # 绘制边
        nx.draw_networkx_edges(G, pos, width=edge_widths, alpha=0.3, edge_color='gray')

        # 绘制节点
        nodes = nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                                      node_color=node_colors, cmap='YlOrRd',
                                      alpha=0.8, edgecolors='black', linewidths=1.5)

        # 绘制标签
        nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold',
                               font_family='sans-serif')

        ax.set_title('南京乡村旅游点游客感知语义网络图\n(节点大小表示词频，边的粗细表示共现频率)',
                    fontsize=18, fontweight='bold', pad=20)
        ax.axis('off')

        # 添加颜色条
        sm = plt.cm.ScalarMappable(cmap='YlOrRd',
                                   norm=plt.Normalize(vmin=min(node_colors),
                                                     vmax=max(node_colors)))
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('词频', fontsize=12, fontweight='bold')

        plt.tight_layout()
        output_path = f"{self.output_dir}/03_语义网络分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=150)
        plt.close()
        print(f"语义网络图已保存至: {output_path}")

        # 保存网络统计信息
        network_stats = {
            '节点数': G.number_of_nodes(),
            '边数': G.number_of_edges(),
            '网络密度': nx.density(G),
            '平均度': sum(dict(G.degree()).values()) / G.number_of_nodes()
        }

        return self, network_stats

    def analyze_sentiment(self):
        """情感倾向分析"""
        print("正在进行情感倾向分析...")

        # 读取情感分析数据
        sentiment_path = self.data_path.replace('南京乡村旅游评论数据_主表.csv', '情感分析报告.csv')
        try:
            sentiment_df = pd.read_csv(sentiment_path, encoding='utf-8-sig')
        except:
            print("未找到情感分析数据，使用评分进行简单情感分类...")
            # 根据评分简单分类
            sentiment_df = self.df.copy()
            sentiment_df['情感倾向'] = sentiment_df['rating'].apply(
                lambda x: '正面' if x >= 4.0 else ('中性' if x >= 3.0 else '负面')
            )

        # 统计情感分布
        sentiment_counts = sentiment_df['情感倾向'].value_counts()

        # 创建图表
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), dpi=150)

        # 饼图
        colors = ['#4CAF50', '#FFC107', '#F44336']  # 绿色、黄色、红色
        sentiment_labels = ['正面', '中性', '负面']
        sentiment_values = [sentiment_counts.get(label, 0) for label in sentiment_labels]

        wedges, texts, autotexts = ax1.pie(sentiment_values, labels=sentiment_labels,
                                           autopct='%1.1f%%', colors=colors,
                                           startangle=90, textprops={'fontsize': 12},
                                           explode=(0.05, 0, 0))

        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(13)

        ax1.set_title('游客情感倾向分布', fontsize=15, fontweight='bold', pad=15)

        # 柱状图
        x_pos = np.arange(len(sentiment_labels))
        bars = ax2.bar(x_pos, sentiment_values, color=colors, alpha=0.8, edgecolor='black')

        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(sentiment_labels, fontsize=12, fontweight='bold')
        ax2.set_ylabel('评论数量', fontsize=12, fontweight='bold')
        ax2.set_title('游客情感倾向统计', fontsize=15, fontweight='bold', pad=15)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)

        # 添加数值标签
        for bar, value in zip(bars, sentiment_values):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + max(sentiment_values)*0.02,
                    f'{int(value)}',
                    ha='center', va='bottom', fontweight='bold', fontsize=11)

        plt.suptitle('南京乡村旅游点游客情感倾向分析',
                    fontsize=18, fontweight='bold', y=1.02)
        plt.tight_layout()

        output_path = f"{self.output_dir}/04_情感倾向分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=150)
        plt.close()
        print(f"情感分析图已保存至: {output_path}")

        # 计算情感统计
        total = sum(sentiment_values)
        sentiment_stats = {
            '正面评论数': sentiment_values[0],
            '正面占比': f"{sentiment_values[0]/total*100:.2f}%",
            '中性评论数': sentiment_values[1],
            '中性占比': f"{sentiment_values[1]/total*100:.2f}%",
            '负面评论数': sentiment_values[2],
            '负面占比': f"{sentiment_values[2]/total*100:.2f}%"
        }

        return self, sentiment_stats

    def analyze_rating_distribution(self):
        """分析评分分布"""
        print("正在分析评分分布...")

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), dpi=150)

        # 评分分布直方图
        ratings = self.df['rating'].dropna()
        ax1.hist(ratings, bins=20, color='#2196F3', alpha=0.7, edgecolor='black')
        ax1.axvline(ratings.mean(), color='red', linestyle='--', linewidth=2,
                   label=f'平均分: {ratings.mean():.2f}')
        ax1.set_xlabel('评分', fontsize=12, fontweight='bold')
        ax1.set_ylabel('评论数量', fontsize=12, fontweight='bold')
        ax1.set_title('游客评分分布直方图', fontsize=15, fontweight='bold', pad=15)
        ax1.legend(fontsize=11)
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        ax1.set_axisbelow(True)

        # 评分箱线图
        ax2.boxplot([ratings], vert=True, patch_artist=True,
                   boxprops=dict(facecolor='#4CAF50', alpha=0.7),
                   medianprops=dict(color='red', linewidth=2),
                   whiskerprops=dict(linewidth=1.5),
                   capprops=dict(linewidth=1.5))
        ax2.set_ylabel('评分', fontsize=12, fontweight='bold')
        ax2.set_title('游客评分箱线图', fontsize=15, fontweight='bold', pad=15)
        ax2.set_xticklabels(['评分分布'])
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)

        # 添加统计信息
        stats_text = f"样本量: {len(ratings)}\n"
        stats_text += f"平均分: {ratings.mean():.2f}\n"
        stats_text += f"中位数: {ratings.median():.2f}\n"
        stats_text += f"标准差: {ratings.std():.2f}"

        ax2.text(1.15, ratings.median(), stats_text,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                fontsize=10, verticalalignment='center')

        plt.suptitle('南京乡村旅游点游客评分分析',
                    fontsize=18, fontweight='bold', y=1.02)
        plt.tight_layout()

        output_path = f"{self.output_dir}/05_评分分布分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=150)
        plt.close()
        print(f"评分分析图已保存至: {output_path}")

        return self

    def generate_comprehensive_report(self, network_stats, sentiment_stats):
        """生成综合分析报告"""
        print("正在生成综合分析报告...")

        report = []
        report.append("=" * 80)
        report.append("南京乡村旅游点游客感知网络文本分析报告")
        report.append("=" * 80)
        report.append("")

        # 数据概况
        report.append("一、数据概况")
        report.append("-" * 80)
        report.append(f"评论总数: {len(self.df)}")
        report.append(f"涉及旅游点数: {self.df['site_name'].nunique()}")
        report.append(f"数据时间范围: {self.df['comment_date'].min()} 至 {self.df['comment_date'].max()}")
        report.append(f"平台分布: {dict(self.df['platform'].value_counts())}")
        report.append("")

        # 高频词分析
        report.append("二、高频词分析")
        report.append("-" * 80)
        report.append(f"提取词语总数: {len(self.all_words)}")
        report.append(f"不重复词语数: {len(self.word_freq)}")
        report.append("")
        report.append("TOP 20 高频词:")
        for i, (word, freq) in enumerate(self.word_freq.most_common(20), 1):
            report.append(f"  {i:2d}. {word:10s} - {freq:4d} 次")
        report.append("")

        # 语义网络分析
        report.append("三、语义网络分析")
        report.append("-" * 80)
        for key, value in network_stats.items():
            if isinstance(value, float):
                report.append(f"{key}: {value:.4f}")
            else:
                report.append(f"{key}: {value}")
        report.append("")

        # 情感倾向分析
        report.append("四、情感倾向分析")
        report.append("-" * 80)
        for key, value in sentiment_stats.items():
            report.append(f"{key}: {value}")
        report.append("")

        # 评分统计
        report.append("五、评分统计")
        report.append("-" * 80)
        ratings = self.df['rating'].dropna()
        report.append(f"平均评分: {ratings.mean():.2f}")
        report.append(f"评分中位数: {ratings.median():.2f}")
        report.append(f"评分标准差: {ratings.std():.2f}")
        report.append(f"最高评分: {ratings.max():.2f}")
        report.append(f"最低评分: {ratings.min():.2f}")
        report.append("")

        # 关键发现
        report.append("六、关键发现")
        report.append("-" * 80)

        # 分析高频词类别
        nature_words = ['环境', '空气', '风景', '景色', '自然', '绿化', '山水']
        service_words = ['服务', '态度', '热情', '设施', '卫生', '干净']
        experience_words = ['体验', '活动', '采摘', '游玩', '娱乐', '项目']
        food_words = ['农家菜', '菜品', '美食', '新鲜', '好吃', '味道']

        top_50_words = [w for w, _ in self.word_freq.most_common(50)]

        nature_count = sum(1 for w in top_50_words if w in nature_words)
        service_count = sum(1 for w in top_50_words if w in service_words)
        experience_count = sum(1 for w in top_50_words if w in experience_words)
        food_count = sum(1 for w in top_50_words if w in food_words)

        report.append(f"1. 自然环境类高频词占比: {nature_count}/50")
        report.append(f"2. 服务质量类高频词占比: {service_count}/50")
        report.append(f"3. 体验活动类高频词占比: {experience_count}/50")
        report.append(f"4. 餐饮美食类高频词占比: {food_count}/50")
        report.append("")

        positive_ratio = float(sentiment_stats['正面占比'].rstrip('%'))
        if positive_ratio > 70:
            report.append(f"5. 游客总体满意度较高(正面评价占{sentiment_stats['正面占比']})")
        elif positive_ratio > 50:
            report.append(f"5. 游客总体满意度中等(正面评价占{sentiment_stats['正面占比']})")
        else:
            report.append(f"5. 游客总体满意度有待提升(正面评价占{sentiment_stats['正面占比']})")

        if ratings.mean() >= 4.0:
            report.append(f"6. 平均评分{ratings.mean():.2f}，整体评价良好")
        elif ratings.mean() >= 3.0:
            report.append(f"6. 平均评分{ratings.mean():.2f}，整体评价一般")
        else:
            report.append(f"6. 平均评分{ratings.mean():.2f}，整体评价偏低")

        report.append("")
        report.append("=" * 80)
        report.append("分析完成时间: " + pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'))
        report.append("=" * 80)

        # 保存报告
        report_text = "\n".join(report)
        output_path = f"{self.output_dir}/00_综合分析报告.txt"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)

        print(f"\n综合分析报告已保存至: {output_path}")
        print("\n" + report_text)

        return self

    def run_all_analysis(self):
        """运行所有分析"""
        print("\n" + "="*80)
        print("开始南京乡村旅游点游客感知网络文本分析")
        print("="*80 + "\n")

        # 加载数据
        self.load_data()

        # 分词
        self.segment_words()

        # 生成词云
        self.generate_wordcloud(top_n=100)

        # 高频词统计
        self.plot_top_words(top_n=30)

        # 语义网络
        _, network_stats = self.build_semantic_network(top_n=50, min_cooccur=2)

        # 情感分析
        _, sentiment_stats = self.analyze_sentiment()

        # 评分分析
        self.analyze_rating_distribution()

        # 生成综合报告
        self.generate_comprehensive_report(network_stats, sentiment_stats)

        print("\n" + "="*80)
        print("所有分析已完成！结果已保存至: " + self.output_dir)
        print("="*80 + "\n")


if __name__ == "__main__":
    # 配置路径
    data_path = "/home/bell/YJ/论文分析部分/data/南京乡村旅游评论数据_主表.csv"
    output_dir = "/home/bell/YJ/Result"

    # 创建分析器并运行
    analyzer = TouristPerceptionAnalyzer(data_path, output_dir)
    analyzer.run_all_analysis()
