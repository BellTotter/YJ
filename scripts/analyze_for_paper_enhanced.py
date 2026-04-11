#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
南京乡村旅游点游客感知网络文本分析 - 增强版（带完整图例和标题）
"""

import pandas as pd
import numpy as np
import jieba
import jieba.analyse
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import seaborn as sns
from wordcloud import WordCloud
import networkx as nx
from itertools import combinations
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体和样式（通过字体文件路径注册，避免找不到字体）
import matplotlib.font_manager as fm

_font_path = '/home/bell/.fonts/SimHei.ttf'
fm.fontManager.addfont(_font_path)
_font_prop = fm.FontProperties(fname=_font_path)
_font_name = _font_prop.get_name()

# Seaborn 的 set_style 会覆盖 matplotlib 的字体回退链，这里统一放进主题配置。
sns.set_theme(
    style="whitegrid",
    rc={
        'font.family': 'sans-serif',
        'font.sans-serif': [_font_name, 'DejaVu Sans'],
        'axes.unicode_minus': False,
        'figure.dpi': 300,
    }
)

class EnhancedPaperAnalyzer:
    """增强版论文分析器 - 带完整图例和标题"""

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
        print(f"✓ 成功加载 {len(self.df)} 条评论数据")
        return self

    def segment_words(self):
        """分词处理"""
        print("正在进行分词处理...")
        for comment in self.df['comment_content'].dropna():
            words = jieba.lcut(str(comment))
            words = [w for w in words if w not in self.stopwords
                    and len(w) > 1 and not w.isdigit() and not w.isspace()]
            self.all_words.extend(words)

        self.word_freq = Counter(self.all_words)
        print(f"✓ 分词完成，共提取 {len(self.word_freq)} 个不重复词语")
        return self

    def generate_wordcloud(self, top_n=100):
        """生成词云图"""
        print("\n[1/6] 生成词云图...")

        word_freq_dict = dict(self.word_freq.most_common(top_n))

        wordcloud = WordCloud(
            font_path=_font_path,
            width=2400,
            height=1400,
            background_color='white',
            max_words=top_n,
            relative_scaling=0.5,
            colormap='viridis',
            margin=20
        ).generate_from_frequencies(word_freq_dict)

        fig = plt.figure(figsize=(18, 10), dpi=300)

        # 主图区域
        ax = plt.axes([0.05, 0.15, 0.9, 0.75])
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')

        # 主标题
        fig.suptitle('图1 南京乡村旅游点游客评论高频词云图',
                    fontsize=32, fontweight='bold', y=0.95)

        # 数据来源说明
        fig.text(0.5, 0.08, f'数据来源：本研究（N={len(self.df)}，时间跨度：2018-2023年）',
                ha='center', fontsize=14, style='italic', color='gray')

        # 图例说明
        legend_text = (
            '说明：\n'
            '• 词语大小表示出现频率\n'
            f'• 共展示TOP {top_n}高频词\n'
            '• 颜色用于区分不同词语'
        )
        fig.text(0.02, 0.02, legend_text, fontsize=12,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3),
                verticalalignment='bottom')

        output_path = f"{self.output_dir}/图1_词云图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 已保存: {output_path}")
        return self

    def plot_top_words_bar(self, top_n=30):
        """高频词柱状图"""
        print("[2/6] 生成高频词统计图...")

        top_words = self.word_freq.most_common(top_n)
        words, counts = zip(*top_words)

        fig, ax = plt.subplots(figsize=(14, 11), dpi=300)

        colors = plt.cm.Blues(np.linspace(0.5, 0.9, len(words)))
        bars = ax.barh(range(len(words)), counts, color=colors,
                      edgecolor='black', linewidth=0.8)

        ax.set_yticks(range(len(words)))
        ax.set_yticklabels(words, fontsize=12)
        ax.set_xlabel('词频（次）', fontsize=15, fontweight='bold')
        ax.set_title(f'图2 南京乡村旅游点游客评论高频词TOP{top_n}',
                    fontsize=20, fontweight='bold', pad=20)

        # 添加数值标签
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count + max(counts)*0.01, i, f'{count}次',
                   va='center', fontsize=10, fontweight='bold')

        ax.invert_yaxis()
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)

        # 添加图例
        legend_elements = [
            mpatches.Patch(facecolor=plt.cm.Blues(0.7), edgecolor='black',
                          label=f'词频范围：{min(counts)}-{max(counts)}次'),
            mpatches.Patch(facecolor='none', edgecolor='none',
                          label=f'总词语数：{len(self.all_words)}个'),
            mpatches.Patch(facecolor='none', edgecolor='none',
                          label=f'不重复词语：{len(self.word_freq)}个')
        ]
        ax.legend(handles=legend_elements, loc='lower right', fontsize=11,
                 framealpha=0.9)

        # 数据来源
        fig.text(0.5, 0.02, f'数据来源：本研究（N={len(self.df)}）',
                ha='center', fontsize=12, style='italic', color='gray')

        plt.tight_layout()
        output_path = f"{self.output_dir}/图2_高频词统计图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 已保存: {output_path}")
        return self

    def build_semantic_network(self, top_n=50, min_cooccur=3):
        """语义网络分析图"""
        print("[3/6] 生成语义网络分析图...")

        top_words_list = [word for word, _ in self.word_freq.most_common(top_n)]

        # 统计共现
        cooccur_dict = Counter()
        for comment in self.df['comment_content'].dropna():
            words = jieba.lcut(str(comment))
            words = [w for w in words if w in top_words_list]
            if len(words) >= 2:
                for pair in combinations(sorted(set(words)), 2):
                    cooccur_dict[pair] += 1

        cooccur_dict = {k: v for k, v in cooccur_dict.items() if v >= min_cooccur}

        # 构建网络
        G = nx.Graph()
        for word, freq in self.word_freq.most_common(top_n):
            G.add_node(word, weight=freq)
        for (word1, word2), weight in cooccur_dict.items():
            G.add_edge(word1, word2, weight=weight)

        # 绘制
        fig = plt.figure(figsize=(22, 20), dpi=300)
        ax = plt.axes([0.05, 0.05, 0.75, 0.85])

        pos = nx.spring_layout(G, k=2.5, iterations=50, seed=42)

        node_sizes = [G.nodes[node]['weight'] * 30 for node in G.nodes()]
        node_colors = [G.nodes[node]['weight'] for node in G.nodes()]
        edge_widths = [G[u][v]['weight'] * 0.3 for u, v in G.edges()]

        # 绘制网络
        nx.draw_networkx_edges(G, pos, width=edge_widths, alpha=0.2,
                              edge_color='gray', ax=ax)

        nodes = nx.draw_networkx_nodes(G, pos, node_size=node_sizes,
                                      node_color=node_colors, cmap='YlOrRd',
                                      alpha=0.9, edgecolors='black',
                                      linewidths=1.5, ax=ax)

        nx.draw_networkx_labels(G, pos, font_size=11, font_weight='bold',
                               font_family=_font_name, ax=ax)

        ax.set_title('图3 南京乡村旅游点游客感知语义网络图',
                    fontsize=24, fontweight='bold', pad=20)
        ax.axis('off')

        # 颜色条
        sm = plt.cm.ScalarMappable(cmap='YlOrRd',
                                   norm=plt.Normalize(vmin=min(node_colors),
                                                     vmax=max(node_colors)))
        sm.set_array([])
        cbar_ax = fig.add_axes([0.82, 0.3, 0.02, 0.4])
        cbar = plt.colorbar(sm, cax=cbar_ax)
        cbar.set_label('词频', fontsize=14, fontweight='bold')

        # 图例说明
        legend_text = (
            '图例说明：\n\n'
            '节点大小 = 词频\n'
            '  （圆圈越大，词频越高）\n\n'
            '节点颜色 = 词频\n'
            '  （深红→橙→黄，频率递减）\n\n'
            '边的粗细 = 共现频率\n'
            '  （连线越粗，共同出现越多）\n\n'
            f'网络统计：\n'
            f'  节点数：{G.number_of_nodes()}\n'
            f'  连接数：{G.number_of_edges()}\n'
            f'  密度：{nx.density(G):.3f}'
        )

        fig.text(0.83, 0.75, legend_text, fontsize=12,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.4),
                verticalalignment='top')

        # 数据来源
        fig.text(0.5, 0.02, f'数据来源：本研究（N={len(self.df)}）',
                ha='center', fontsize=13, style='italic', color='gray')

        output_path = f"{self.output_dir}/图3_语义网络分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 已保存: {output_path}")

        return self, G

    def analyze_sentiment(self):
        """情感倾向分析"""
        print("[4/6] 生成情感分析图...")

        def classify_sentiment(rating):
            if rating >= 4.0: return '正面'
            elif rating >= 3.0: return '中性'
            else: return '负面'

        self.df['sentiment'] = self.df['rating'].apply(classify_sentiment)
        sentiment_counts = self.df['sentiment'].value_counts()

        fig = plt.figure(figsize=(18, 9), dpi=300)

        # 饼图
        ax1 = plt.subplot(1, 2, 1)
        colors = ['#4CAF50', '#FFC107', '#F44336']
        sentiment_labels = ['正面', '中性', '负面']
        sentiment_values = [sentiment_counts.get(label, 0) for label in sentiment_labels]

        wedges, texts, autotexts = ax1.pie(
            sentiment_values,
            labels=sentiment_labels,
            autopct='%1.1f%%',
            colors=colors,
            startangle=90,
            textprops={'fontsize': 14, 'fontproperties': _font_prop},
            explode=(0.05, 0, 0)
        )

        for text in texts:
            text.set_fontproperties(_font_prop)
            text.set_fontsize(14)

        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(16)
            autotext.set_fontproperties(_font_prop)

        ax1.set_title('游客情感倾向分布', fontsize=18, fontweight='bold', pad=15,
                      fontproperties=_font_prop)

        # 柱状图
        ax2 = plt.subplot(1, 2, 2)
        x_pos = np.arange(len(sentiment_labels))
        bars = ax2.bar(x_pos, sentiment_values, color=colors, alpha=0.8,
                      edgecolor='black', linewidth=1.5)

        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(sentiment_labels, fontsize=15, fontweight='bold',
                            fontproperties=_font_prop)
        ax2.set_ylabel('评论数量（条）', fontsize=15, fontweight='bold',
                       fontproperties=_font_prop)
        ax2.set_title('游客情感倾向统计', fontsize=18, fontweight='bold', pad=15,
                      fontproperties=_font_prop)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)

        for bar, value in zip(bars, sentiment_values):
            height = bar.get_height()
            ax2.text(
                bar.get_x() + bar.get_width() / 2.,
                height + max(sentiment_values) * 0.02,
                f'{int(value)}条\n({value / sum(sentiment_values) * 100:.1f}%)',
                ha='center',
                va='bottom',
                fontweight='bold',
                fontsize=13,
                fontproperties=_font_prop
            )

        # 总标题
        fig.suptitle('图4 南京乡村旅游点游客情感倾向分析',
                     fontsize=22, fontweight='bold', y=0.98,
                     fontproperties=_font_prop)

        # 统一底部图例
        total_sentiment = sum(sentiment_values)
        legend_elements = [
            mpatches.Patch(
                facecolor=color,
                edgecolor='black',
                label=f'{label}：{value}条（{value / total_sentiment * 100:.1f}%）'
            )
            for label, value, color in zip(sentiment_labels, sentiment_values, colors)
        ]
        legend = fig.legend(
            handles=legend_elements,
            loc='lower center',
            ncol=3,
            fontsize=13,
            framealpha=0.95,
            bbox_to_anchor=(0.5, 0.03),
            title='图例',
            title_fontsize=13,
            prop=_font_prop
        )
        legend.get_title().set_fontproperties(_font_prop)

        # 数据来源
        fig.text(0.5, 0.012, f'数据来源：本研究（N={len(self.df)}）',
                ha='center', fontsize=12, style='italic', color='gray',
                fontproperties=_font_prop)

        plt.tight_layout(rect=[0, 0.12, 1, 0.93])

        output_path = f"{self.output_dir}/图4_情感分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 已保存: {output_path}")

        return self, sentiment_counts

    def analyze_rating_distribution(self):
        """评分分布分析"""
        print("[5/6] 生成评分分布图...")

        ratings = self.df['rating'].dropna()
        mean_rating = ratings.mean()
        median_rating = ratings.median()
        quartile_1 = ratings.quantile(0.25)
        quartile_3 = ratings.quantile(0.75)
        iqr = quartile_3 - quartile_1
        whisker_low = ratings[ratings >= quartile_1 - 1.5 * iqr].min()
        whisker_high = ratings[ratings <= quartile_3 + 1.5 * iqr].max()

        fig = plt.figure(figsize=(18, 9), dpi=300)

        # 直方图
        ax1 = plt.subplot(1, 2, 1)
        ax1.hist(ratings, bins=25, color='#2196F3', alpha=0.7,
                 edgecolor='black', linewidth=1)
        ax1.axvline(mean_rating, color='red', linestyle='--', linewidth=3,
                    zorder=5)
        ax1.set_xlabel('评分', fontsize=15, fontweight='bold')
        ax1.set_ylabel('评论数量（条）', fontsize=15, fontweight='bold')
        ax1.set_title('游客评分分布直方图', fontsize=18, fontweight='bold', pad=15)
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        ax1.set_axisbelow(True)

        histogram_legend_handles = [
            mpatches.Patch(
                facecolor='#2196F3',
                edgecolor='black',
                alpha=0.7,
                label=f'评分频数：共{len(ratings)}条评论'
            ),
            Line2D(
                [0], [0], color='red', linestyle='--', linewidth=3,
                label=f'平均分：{mean_rating:.2f}分'
            )
        ]
        ax1.legend(handles=histogram_legend_handles, title='图例',
                  fontsize=12, title_fontsize=13, loc='upper left', framealpha=0.95)

        # 箱线图
        ax2 = plt.subplot(1, 2, 2)
        ax2.boxplot([ratings], vert=True, patch_artist=True,
                    boxprops=dict(facecolor='#4CAF50', alpha=0.7, linewidth=2),
                    medianprops=dict(color='red', linewidth=3),
                    whiskerprops=dict(linewidth=2),
                    capprops=dict(linewidth=2),
                    flierprops=dict(marker='o', markerfacecolor='red',
                                    markersize=5, alpha=0.5))

        ax2.set_ylabel('评分', fontsize=15, fontweight='bold')
        ax2.set_title('游客评分箱线图', fontsize=18, fontweight='bold', pad=15)
        ax2.set_xticklabels(['评分分布'], fontsize=13)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)

        boxplot_legend_handles = [
            mpatches.Patch(
                facecolor='#4CAF50', edgecolor='black', alpha=0.7,
                label=f'四分位区间：{quartile_1:.2f}–{quartile_3:.2f}分'
            ),
            Line2D([0], [0], color='red', linewidth=3,
                   label=f'中位数：{median_rating:.2f}分'),
            Line2D([0], [0], color='black', linewidth=2,
                   label=f'须线范围：{whisker_low:.2f}–{whisker_high:.2f}分')
        ]
        ax2.legend(handles=boxplot_legend_handles, title='图例',
                  fontsize=12, title_fontsize=13, loc='upper left', framealpha=0.95)

        # 统计信息
        stats_text = (
            f'【统计指标】\n\n'
            f'样本量: {len(ratings)}\n'
            f'平均分: {mean_rating:.2f}\n'
            f'中位数: {median_rating:.2f}\n'
            f'标准差: {ratings.std():.2f}\n'
            f'最大值: {ratings.max():.2f}\n'
            f'最小值: {ratings.min():.2f}\n\n'
            f'【箱线图说明】\n'
            f'红线 = 中位数\n'
            f'箱体 = 四分位距\n'
            f'须 = 1.5倍四分位距'
        )

        ax2.text(1.35, median_rating, stats_text,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                fontsize=12, verticalalignment='center', fontweight='bold')

        # 总标题
        fig.suptitle('图5 南京乡村旅游点游客评分分析',
                    fontsize=22, fontweight='bold', y=0.98)

        # 数据来源
        fig.text(0.5, 0.02, f'数据来源：本研究（N={len(self.df)}）',
                ha='center', fontsize=13, style='italic', color='gray')

        plt.tight_layout(rect=[0, 0.10, 1, 0.95])

        output_path = f"{self.output_dir}/图5_评分分布图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 已保存: {output_path}")

        return self

    def analyze_by_district(self):
        """区域对比分析"""
        print("[6/6] 生成区域对比分析图...")

        district_stats = self.df.groupby('district').agg({
            'rating': 'mean',
            'review_id': 'count'
        }).round(2)
        district_stats.columns = ['平均评分', '评论数']
        district_stats = district_stats.sort_values('评论数', ascending=False)
        district_stats['评论占比'] = district_stats['评论数'] / district_stats['评论数'].sum() * 100

        fig = plt.figure(figsize=(18, 9), dpi=300)

        # 评论数柱状图
        ax1 = plt.subplot(1, 2, 1)
        districts = district_stats.index
        counts = district_stats['评论数']
        shares = district_stats['评论占比']
        colors1 = plt.cm.Blues(np.linspace(0.5, 0.9, len(districts)))

        bars1 = ax1.bar(range(len(districts)), counts, color=colors1,
                       edgecolor='black', linewidth=1.5)
        ax1.set_xticks(range(len(districts)))
        ax1.set_xticklabels(districts, fontsize=14, fontweight='bold')
        ax1.set_ylabel('评论数量（条）', fontsize=15, fontweight='bold')
        ax1.set_title('各区域评论数量分布', fontsize=18, fontweight='bold', pad=15)
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        ax1.set_axisbelow(True)

        for bar, count, share in zip(bars1, counts, shares):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + max(counts)*0.02,
                    f'{int(count)}条\n({share:.1f}%)',
                    ha='center', va='bottom', fontweight='bold', fontsize=12)

        comment_legend_handles = [
            mpatches.Patch(facecolor=colors1[i], edgecolor='black',
                          label=f'{districts[i]}：{int(counts.iloc[i])}条（{shares.iloc[i]:.1f}%）')
            for i in range(len(districts))
        ]
        ax1.legend(handles=comment_legend_handles, title='图例',
                  fontsize=11, title_fontsize=12, loc='upper right', framealpha=0.95)

        # 平均评分柱状图
        ax2 = plt.subplot(1, 2, 2)
        district_ratings = district_stats['平均评分']
        colors2 = plt.cm.Greens(np.linspace(0.5, 0.9, len(districts)))
        overall_rating = self.df['rating'].mean()

        bars2 = ax2.bar(range(len(districts)), district_ratings, color=colors2,
                       edgecolor='black', linewidth=1.5)
        ax2.set_xticks(range(len(districts)))
        ax2.set_xticklabels(districts, fontsize=14, fontweight='bold')
        ax2.set_ylabel('平均评分', fontsize=15, fontweight='bold')
        ax2.set_title('各区域平均评分对比', fontsize=18, fontweight='bold', pad=15)
        ax2.axhline(overall_rating, color='red', linestyle='--',
                   linewidth=2.5, zorder=5)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.set_axisbelow(True)
        ax2.set_ylim([0, 5.5])

        for bar, rating in zip(bars2, district_ratings):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.12,
                    f'{rating:.2f}分',
                    ha='center', va='bottom', fontweight='bold', fontsize=13)

        rating_legend_handles = [
            mpatches.Patch(facecolor=colors2[i], edgecolor='black',
                          label=f'{districts[i]}：{district_ratings.iloc[i]:.2f}分')
            for i in range(len(districts))
        ]
        rating_legend_handles.append(
            Line2D([0], [0], color='red', linestyle='--', linewidth=2.5,
                   label=f'总体平均线：{overall_rating:.2f}分')
        )
        ax2.legend(handles=rating_legend_handles, title='图例',
                  fontsize=11, title_fontsize=12, loc='lower right', framealpha=0.95)

        # 总标题
        fig.suptitle('图6 南京乡村旅游点区域对比分析',
                    fontsize=22, fontweight='bold', y=0.98)

        # 图例说明
        legend_text = (
            '【评分标准】\n'
            '5.0分 = 非常满意\n'
            '4.0分 = 满意\n'
            '3.0分 = 一般\n'
            '2.0分 = 不满意\n'
            '1.0分 = 非常不满意'
        )
        fig.text(0.02, 0.15, legend_text, fontsize=11,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.4),
                verticalalignment='bottom')

        # 数据来源
        fig.text(0.5, 0.02, f'数据来源：本研究（N={len(self.df)}，覆盖南京5个区）',
                ha='center', fontsize=13, style='italic', color='gray')

        plt.tight_layout(rect=[0, 0.05, 1, 0.95])

        output_path = f"{self.output_dir}/图6_区域对比分析图.png"
        plt.savefig(output_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        print(f"✓ 已保存: {output_path}")

        return self

    def run_all(self):
        """运行所有分析"""
        print("\n" + "=" * 100)
        print("南京乡村旅游点游客感知网络文本分析 - 增强版（完整图例和标题）")
        print("=" * 100 + "\n")

        self.load_data()
        self.segment_words()

        print("\n开始生成论文图表...\n")
        self.generate_wordcloud(top_n=100)
        self.plot_top_words_bar(top_n=30)
        _, G = self.build_semantic_network(top_n=50, min_cooccur=3)
        _, sentiment_counts = self.analyze_sentiment()
        self.analyze_rating_distribution()
        self.analyze_by_district()

        print("\n" + "=" * 100)
        print("✅ 所有图表已生成完成！")
        print(f"📁 保存位置: {self.output_dir}")
        print("📊 所有图表均包含完整的标题、图例和数据来源说明")
        print("=" * 100 + "\n")


if __name__ == "__main__":
    data_path = "/home/bell/YJ/Result/南京乡村旅游评论数据_完整版.csv"
    output_dir = "/home/bell/YJ/paper"

    analyzer = EnhancedPaperAnalyzer(data_path, output_dir)
    analyzer.run_all()
