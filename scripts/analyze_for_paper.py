#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
南京乡村旅游点游客感知网络文本分析 - 论文版
分析8500+条游客评论，生成高质量论文图表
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

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 300  # 高分辨率用于论文
sns.set_style("whitegrid")

class PaperAnalyzer:
    """论文用游客感知分析器"""

    def __init__(self, data_path, output_dir):
        self.data_path = data_path
        self.output_dir = output_dir
        self.df = None
        self.all_words = []
        self.word_freq = Counter()

        # 停用词列表（扩展版）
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
            '啥', '咋', '吗', '呢', '吧', '啊', '呀', '哇', '哦', '嗯', '哈', '嘿',
            '让', '被', '把', '给', '向', '往', '将', '用', '以', '为', '同', '此',
        ])

        # 添加领域专用词
        for word in ['农家乐', '民宿', '采摘', '亲子游', '周边游', '性价比', '停车场',
                    '农家菜', '自驾游', '度假村', '农庄', '景区', '游玩', '出游']:
            jieba.add_word(word, 100)

    def load_data(self):
        """加载评论数据"""
        print("正在加载评论数据...")
        self.df = pd.read_csv(self.data_path, encoding='utf-8-sig')
        print(f"成功加载 {len(self.df)} 条评论数据")
        print(f"涉及 {self.df['site_name'].nunique()} 个旅游点")
        print(f"时间跨度: {self.df['comment_date'].min()} 至 {self.df['comment_date'].max()}")
        return self

    def segment_words(self):
        """分词处理"""
        print("\n正在进行分词处理...")

        for comment in self.df['comment_content'].dropna():
            # 使用jieba进行分词
            words = jieba.lcut(str(comment))
            # 过滤停用词、单字词、数字
            words = [w for w in words if w not in self.stopwords
                    and len(w) > 1
                    and not w.isdigit()
                    and not w.isspace()]
            self.all_words.extend(words)

        # 统计词频
        self.word_freq = Counter(self.all_words)
        print(f"分词完成，共提取 {len(self.all_words)} 个词语")
        print(f"不重复词语: {len(self.word_freq)} 个")
        return self

    def generate_wordcloud(self, top_n=100):
        """生成词云图 - 论文质量"""
        print("\n生成词云图...")

        word_freq_dict = dict(self.word_freq.most_common(top_n))

        # 创建词云
        wordcloud = WordCloud(
            font_path='/home/bell/.fonts/SimHei.ttf',
            width=2400,
            height=1350,
            background_color='white',
            max_words=top_n,
            relative_scaling=0.5,
            colormap='viridis',
            margin=20
        ).generate_from_frequencies(word_freq_dict)

        # 绘图
        fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        ax.set_title('南京乡村旅游点游客评论高频词云图',
                    fontsize=28, fontweight='bold', pad=20)

        plt.tight_layout()
        output_path = f"{self.output_dir}/词云图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 词云图已保存: {output_path}")
        return self

    def plot_top_words_bar(self, top_n=30):
        """高频词柱状图"""
        print("生成高频词柱状图...")

        top_words = self.word_freq.most_common(top_n)
        words, counts = zip(*top_words)

        fig, ax = plt.subplots(figsize=(12, 10), dpi=300)

        # 使用蓝色渐变
        colors = plt.cm.Blues(np.linspace(0.5, 0.9, len(words)))
        bars = ax.barh(range(len(words)), counts, color=colors, edgecolor='black', linewidth=0.5)

        ax.set_yticks(range(len(words)))
        ax.set_yticklabels(words, fontsize=11)
        ax.set_xlabel('词频', fontsize=14, fontweight='bold')
        ax.set_title('南京乡村旅游点游客评论高频词TOP30',
                    fontsize=16, fontweight='bold', pad=15)

        # 添加数值标签
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count + max(counts)*0.01, i, str(count),
                   va='center', fontsize=9, fontweight='bold')

        ax.invert_yaxis()
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)

        plt.tight_layout()
        output_path = f"{self.output_dir}/高频词统计图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 高频词统计图已保存: {output_path}")
        return self

    def build_semantic_network(self, top_n=50, min_cooccur=3):
        """构建语义网络"""
        print("生成语义网络分析图...")

        top_words_list = [word for word, _ in self.word_freq.most_common(top_n)]

        # 统计共现
        cooccur_dict = Counter()
        for comment in self.df['comment_content'].dropna():
            words = jieba.lcut(str(comment))
            words = [w for w in words if w in top_words_list]

            if len(words) >= 2:
                for pair in combinations(sorted(set(words)), 2):
                    cooccur_dict[pair] += 1

        # 过滤低频共现
        cooccur_dict = {k: v for k, v in cooccur_dict.items() if v >= min_cooccur}

        # 构建网络
        G = nx.Graph()

        for word, freq in self.word_freq.most_common(top_n):
            G.add_node(word, weight=freq)

        for (word1, word2), weight in cooccur_dict.items():
            G.add_edge(word1, word2, weight=weight)

        # 绘制
        fig, ax = plt.subplots(figsize=(20, 20), dpi=300)

        pos = nx.spring_layout(G, k=2.5, iterations=50, seed=42)

        node_sizes = [G.nodes[node]['weight'] * 30 for node in G.nodes()]
        node_colors = [G.nodes[node]['weight'] for node in G.nodes()]

        edge_widths = [G[u][v]['weight'] * 0.3 for u, v in G.edges()]

        # 绘制边
        nx.draw_networkx_edges(G, pos, width=edge_widths, alpha=0.2, edge_color='gray')

        # 绘制节点
        nodes = nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                                      node_color=node_colors, cmap='YlOrRd',
                                      alpha=0.9, edgecolors='black', linewidths=1.5)

        # 绘制标签
        nx.draw_networkx_labels(G, pos, font_size=11, font_weight='bold',
                               font_family='sans-serif')

        ax.set_title('南京乡村旅游点游客感知语义网络图\n(节点大小表示词频，边的粗细表示共现频率)',
                    fontsize=20, fontweight='bold', pad=20)
        ax.axis('off')

        # 颜色条
        sm = plt.cm.ScalarMappable(cmap='YlOrRd',
                                   norm=plt.Normalize(vmin=min(node_colors),
                                                     vmax=max(node_colors)))
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax, fraction=0.03, pad=0.02)
        cbar.set_label('词频', fontsize=13, fontweight='bold')

        plt.tight_layout()
        output_path = f"{self.output_dir}/南京乡村旅游点网络语义分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 语义网络图已保存: {output_path}")

        return self, G

    def analyze_sentiment(self):
        """情感倾向分析"""
        print("生成情感分析图...")

        # 基于评分进行情感分类
        def classify_sentiment(rating):
            if rating >= 4.0:
                return '正面'
            elif rating >= 3.0:
                return '中性'
            else:
                return '负面'

        self.df['sentiment'] = self.df['rating'].apply(classify_sentiment)
        sentiment_counts = self.df['sentiment'].value_counts()

        # 创建图表
        fig = plt.figure(figsize=(16, 7), dpi=300)
        gs = fig.add_gridspec(1, 2, width_ratios=[1, 1], hspace=0.3)

        # 饼图
        ax1 = fig.add_subplot(gs[0, 0])
        colors = ['#4CAF50', '#FFC107', '#F44336']
        sentiment_labels = ['正面', '中性', '负面']
        sentiment_values = [sentiment_counts.get(label, 0) for label in sentiment_labels]

        wedges, texts, autotexts = ax1.pie(sentiment_values, labels=sentiment_labels,
                                           autopct='%1.1f%%', colors=colors,
                                           startangle=90, textprops={'fontsize': 13},
                                           explode=(0.05, 0, 0))

        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(14)

        ax1.set_title('游客情感倾向分布', fontsize=16, fontweight='bold', pad=15)

        # 柱状图
        ax2 = fig.add_subplot(gs[0, 1])
        x_pos = np.arange(len(sentiment_labels))
        bars = ax2.bar(x_pos, sentiment_values, color=colors, alpha=0.8,
                      edgecolor='black', linewidth=1.2)

        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(sentiment_labels, fontsize=13, fontweight='bold')
        ax2.set_ylabel('评论数量', fontsize=13, fontweight='bold')
        ax2.set_title('游客情感倾向统计', fontsize=16, fontweight='bold', pad=15)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)

        for bar, value in zip(bars, sentiment_values):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + max(sentiment_values)*0.02,
                    f'{int(value)}',
                    ha='center', va='bottom', fontweight='bold', fontsize=12)

        fig.suptitle('南京乡村旅游点游客情感倾向分析',
                    fontsize=20, fontweight='bold', y=0.98)
        plt.tight_layout()

        output_path = f"{self.output_dir}/情感分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 情感分析图已保存: {output_path}")

        return self, sentiment_counts

    def analyze_rating_distribution(self):
        """评分分布分析"""
        print("生成评分分布图...")

        ratings = self.df['rating'].dropna()

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), dpi=300)

        # 直方图
        ax1.hist(ratings, bins=25, color='#2196F3', alpha=0.7, edgecolor='black')
        ax1.axvline(ratings.mean(), color='red', linestyle='--', linewidth=2.5,
                   label=f'平均分: {ratings.mean():.2f}', zorder=5)
        ax1.set_xlabel('评分', fontsize=13, fontweight='bold')
        ax1.set_ylabel('评论数量', fontsize=13, fontweight='bold')
        ax1.set_title('游客评分分布直方图', fontsize=16, fontweight='bold', pad=15)
        ax1.legend(fontsize=12, loc='upper left')
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        ax1.set_axisbelow(True)

        # 箱线图
        bp = ax2.boxplot([ratings], vert=True, patch_artist=True,
                         boxprops=dict(facecolor='#4CAF50', alpha=0.7),
                         medianprops=dict(color='red', linewidth=2.5),
                         whiskerprops=dict(linewidth=1.5),
                         capprops=dict(linewidth=1.5))

        ax2.set_ylabel('评分', fontsize=13, fontweight='bold')
        ax2.set_title('游客评分箱线图', fontsize=16, fontweight='bold', pad=15)
        ax2.set_xticklabels(['评分分布'])
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)

        stats_text = (f"样本量: {len(ratings)}\n"
                     f"平均分: {ratings.mean():.2f}\n"
                     f"中位数: {ratings.median():.2f}\n"
                     f"标准差: {ratings.std():.2f}\n"
                     f"最大值: {ratings.max():.2f}\n"
                     f"最小值: {ratings.min():.2f}")

        ax2.text(1.28, ratings.median(), stats_text,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.6),
                fontsize=11, verticalalignment='center', fontweight='bold')

        plt.suptitle('南京乡村旅游点游客评分分析',
                    fontsize=20, fontweight='bold', y=0.98)
        plt.tight_layout()

        output_path = f"{self.output_dir}/评分分布图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 评分分布图已保存: {output_path}")

        return self

    def analyze_by_district(self):
        """按区域分析"""
        print("生成区域对比分析图...")

        district_stats = self.df.groupby('district').agg({
            'rating': 'mean',
            'review_id': 'count'
        }).round(2)
        district_stats.columns = ['平均评分', '评论数']
        district_stats = district_stats.sort_values('评论数', ascending=False)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7), dpi=300)

        # 评论数柱状图
        districts = district_stats.index
        counts = district_stats['评论数']
        colors1 = plt.cm.Blues(np.linspace(0.5, 0.9, len(districts)))

        bars1 = ax1.bar(range(len(districts)), counts, color=colors1,
                       edgecolor='black', linewidth=1.2)
        ax1.set_xticks(range(len(districts)))
        ax1.set_xticklabels(districts, fontsize=12, fontweight='bold')
        ax1.set_ylabel('评论数量', fontsize=13, fontweight='bold')
        ax1.set_title('各区域评论数量分布', fontsize=16, fontweight='bold', pad=15)
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        ax1.set_axisbelow(True)

        for bar, count in zip(bars1, counts):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + max(counts)*0.02,
                    f'{int(count)}',
                    ha='center', va='bottom', fontweight='bold', fontsize=11)

        # 平均评分柱状图
        ratings = district_stats['平均评分']
        colors2 = plt.cm.Greens(np.linspace(0.5, 0.9, len(districts)))

        bars2 = ax2.bar(range(len(districts)), ratings, color=colors2,
                       edgecolor='black', linewidth=1.2)
        ax2.set_xticks(range(len(districts)))
        ax2.set_xticklabels(districts, fontsize=12, fontweight='bold')
        ax2.set_ylabel('平均评分', fontsize=13, fontweight='bold')
        ax2.set_title('各区域平均评分对比', fontsize=16, fontweight='bold', pad=15)
        ax2.axhline(self.df['rating'].mean(), color='red', linestyle='--',
                   linewidth=2, label='总体平均', zorder=5)
        ax2.legend(fontsize=11)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)
        ax2.set_ylim([0, 5.5])

        for bar, rating in zip(bars2, ratings):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{rating:.2f}',
                    ha='center', va='bottom', fontweight='bold', fontsize=11)

        plt.suptitle('南京乡村旅游点区域对比分析',
                    fontsize=20, fontweight='bold', y=0.98)
        plt.tight_layout()

        output_path = f"{self.output_dir}/区域对比分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 区域对比图已保存: {output_path}")

        return self

    def generate_report(self, network_graph, sentiment_counts):
        """生成分析报告"""
        print("\n生成综合分析报告...")

        report = []
        report.append("=" * 100)
        report.append("南京乡村旅游点游客感知网络文本分析报告")
        report.append("=" * 100)
        report.append("")

        # 数据概况
        report.append("一、数据概况")
        report.append("-" * 100)
        report.append(f"评论总数: {len(self.df)}")
        report.append(f"涉及旅游点: {self.df['site_name'].nunique()} 个")
        report.append(f"数据时间范围: {self.df['comment_date'].min()} 至 {self.df['comment_date'].max()}")
        report.append(f"平均评分: {self.df['rating'].mean():.2f} / 5.0")
        report.append("")

        report.append("平台分布:")
        for platform, count in self.df['platform'].value_counts().items():
            report.append(f"  - {platform}: {count} 条 ({count/len(self.df)*100:.1f}%)")
        report.append("")

        report.append("区域分布:")
        for district, count in self.df['district'].value_counts().items():
            report.append(f"  - {district}: {count} 条 ({count/len(self.df)*100:.1f}%)")
        report.append("")

        # 高频词分析
        report.append("二、高频词分析")
        report.append("-" * 100)
        report.append(f"提取词语总数: {len(self.all_words)}")
        report.append(f"不重复词语数: {len(self.word_freq)}")
        report.append("")
        report.append("TOP 30 高频词:")
        for i, (word, freq) in enumerate(self.word_freq.most_common(30), 1):
            report.append(f"  {i:2d}. {word:12s} - {freq:5d} 次 ({freq/len(self.all_words)*100:.2f}%)")
        report.append("")

        # 语义网络分析
        report.append("三、语义网络分析")
        report.append("-" * 100)
        report.append(f"网络节点数: {network_graph.number_of_nodes()}")
        report.append(f"网络边数: {network_graph.number_of_edges()}")
        report.append(f"网络密度: {nx.density(network_graph):.4f}")
        report.append(f"平均度: {sum(dict(network_graph.degree()).values()) / network_graph.number_of_nodes():.2f}")
        report.append("")

        # 情感倾向分析
        report.append("四、情感倾向分析")
        report.append("-" * 100)
        total = sentiment_counts.sum()
        for sentiment in ['正面', '中性', '负面']:
            count = sentiment_counts.get(sentiment, 0)
            report.append(f"{sentiment}评论: {count} 条 ({count/total*100:.2f}%)")
        report.append("")

        # 评分统计
        report.append("五、评分统计")
        report.append("-" * 100)
        ratings = self.df['rating'].dropna()
        report.append(f"平均评分: {ratings.mean():.2f}")
        report.append(f"评分中位数: {ratings.median():.2f}")
        report.append(f"评分标准差: {ratings.std():.2f}")
        report.append(f"最高评分: {ratings.max():.2f}")
        report.append(f"最低评分: {ratings.min():.2f}")
        report.append("")

        report.append("评分分布:")
        for rating, count in sorted(self.df['rating'].value_counts().items()):
            report.append(f"  {rating} 分: {count} 条 ({count/len(self.df)*100:.1f}%)")
        report.append("")

        # 关键发现
        report.append("六、关键发现")
        report.append("-" * 100)

        # 分析词语类别
        nature_words = ['环境', '空气', '风景', '景色', '自然', '绿化', '山水', '优美', '清新', '宜人']
        service_words = ['服务', '态度', '热情', '设施', '卫生', '干净', '管理', '工作人员']
        experience_words = ['体验', '活动', '采摘', '游玩', '娱乐', '项目', '互动', '参与']
        food_words = ['农家菜', '菜品', '美食', '新鲜', '好吃', '味道', '餐饮', '土菜']
        traffic_words = ['交通', '便利', '自驾', '停车', '位置', '导航', '方便']
        family_words = ['适合', '亲子', '家庭', '孩子', '小朋友', '老人', '一家']

        top_50 = [w for w, _ in self.word_freq.most_common(50)]

        def count_category(category_words):
            return sum(1 for w in top_50 if w in category_words)

        report.append(f"1. 自然环境类高频词: {count_category(nature_words)} 个（占TOP50的{count_category(nature_words)/50*100:.1f}%）")
        report.append(f"2. 服务质量类高频词: {count_category(service_words)} 个（占TOP50的{count_category(service_words)/50*100:.1f}%）")
        report.append(f"3. 体验活动类高频词: {count_category(experience_words)} 个（占TOP50的{count_category(experience_words)/50*100:.1f}%）")
        report.append(f"4. 餐饮美食类高频词: {count_category(food_words)} 个（占TOP50的{count_category(food_words)/50*100:.1f}%）")
        report.append(f"5. 交通便利类高频词: {count_category(traffic_words)} 个（占TOP50的{count_category(traffic_words)/50*100:.1f}%）")
        report.append(f"6. 家庭亲子类高频词: {count_category(family_words)} 个（占TOP50的{count_category(family_words)/50*100:.1f}%）")
        report.append("")

        positive_ratio = sentiment_counts.get('正面', 0) / total * 100
        if positive_ratio > 70:
            report.append(f"7. 游客总体满意度高（正面评价占{positive_ratio:.1f}%）")
        elif positive_ratio > 50:
            report.append(f"7. 游客总体满意度中等（正面评价占{positive_ratio:.1f}%）")
        else:
            report.append(f"7. 游客总体满意度有待提升（正面评价占{positive_ratio:.1f}%）")

        if ratings.mean() >= 4.0:
            report.append(f"8. 平均评分{ratings.mean():.2f}，整体评价良好")
        elif ratings.mean() >= 3.5:
            report.append(f"8. 平均评分{ratings.mean():.2f}，整体评价一般")
        else:
            report.append(f"8. 平均评分{ratings.mean():.2f}，整体评价偏低")

        report.append("")
        report.append("=" * 100)
        report.append(f"分析完成时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 100)

        report_text = "\n".join(report)
        output_path = f"{self.output_dir}/综合分析报告.txt"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)

        print(f"\n✓ 综合报告已保存: {output_path}")
        print("\n" + "=" * 100)
        print(report_text)
        print("=" * 100)

        return self

    def run_all(self):
        """运行所有分析"""
        print("\n" + "=" * 100)
        print("南京乡村旅游点游客感知网络文本分析 - 论文版")
        print("=" * 100 + "\n")

        self.load_data()
        self.segment_words()
        self.generate_wordcloud(top_n=100)
        self.plot_top_words_bar(top_n=30)
        _, G = self.build_semantic_network(top_n=50, min_cooccur=3)
        _, sentiment_counts = self.analyze_sentiment()
        self.analyze_rating_distribution()
        self.analyze_by_district()
        self.generate_report(G, sentiment_counts)

        print("\n" + "=" * 100)
        print("所有分析已完成！论文图表已保存至: " + self.output_dir)
        print("=" * 100 + "\n")


if __name__ == "__main__":
    data_path = "/home/bell/YJ/论文分析部分/data/南京乡村旅游评论数据_完整版.csv"
    output_dir = "/home/bell/YJ/paper"

    analyzer = PaperAnalyzer(data_path, output_dir)
    analyzer.run_all()
