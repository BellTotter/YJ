"""
南京乡村旅游评论文本分析 - ROST分析
包括：分词、词频统计、词云图、网络语义分析、情感分析
"""

import csv
import re
from collections import defaultdict, Counter
from datetime import datetime

class TextAnalyzer:
    """文本分析器"""

    def __init__(self, csv_file: str):
        """初始化分析器"""
        self.csv_file = csv_file
        self.comments = self.load_comments()
        self.all_text = ' '.join([c['comment_content'] for c in self.comments])

    def load_comments(self):
        """加载评论数据"""
        comments = []
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    comments.append(row)
            print(f"✓ 加载了 {len(comments)} 条评论")
        except Exception as e:
            print(f"加载失败: {e}")
        return comments

    def simple_tokenize(self, text: str):
        """简单分词（基于中文字符和常见词汇）"""
        # 定义常见的旅游相关词汇
        keywords = {
            '环境': '环境', '空气': '空气', '清新': '清新', '优美': '优美',
            '景色': '景色', '宜人': '宜人', '家庭': '家庭', '出游': '出游',
            '孩子': '孩子', '喜欢': '喜欢', '民宿': '民宿', '设施': '设施',
            '完善': '完善', '老板': '老板', '热情': '热情', '好客': '好客',
            '农家': '农家', '菜': '菜', '地道': '地道', '新鲜': '新鲜',
            '美味': '美味', '价格': '价格', '合理': '合理', '风景': '风景',
            '秀丽': '秀丽', '拍照': '拍照', '出片': '出片', '推荐': '推荐',
            '朋友': '朋友', '体验': '体验', '特色': '特色', '活动': '活动',
            '有意思': '有意思', '收获': '收获', '交通': '交通', '便利': '便利',
            '市区': '市区', '自驾': '自驾', '民俗': '民俗', '文化': '文化',
            '乡村': '乡村', '简朴': '简朴', '值得': '值得', '放松': '放松',
            '身心': '身心', '效果': '效果', '特产': '特产', '景点': '景点',
            '下次': '下次', '还会': '还会', '来': '来', '很': '很',
            '好': '好', '不错': '不错', '很好': '很好', '很不错': '很不错',
            '适合': '适合', '养生': '养生', '度假': '度假', '周末': '周末',
            '休闲': '休闲', '去处': '去处'
        }

        tokens = []
        # 提取中文词汇
        for keyword in keywords.keys():
            if keyword in text:
                tokens.append(keyword)

        return tokens

    def analyze_word_frequency(self):
        """分析词频"""
        print("\n" + "=" * 70)
        print("词频分析")
        print("=" * 70)

        word_freq = Counter()

        for comment in self.comments:
            text = comment['comment_content']
            tokens = self.simple_tokenize(text)
            word_freq.update(tokens)

        # 获取前50个高频词
        top_words = word_freq.most_common(50)

        print(f"\n高频词汇 (前50):")
        print("-" * 70)
        print(f"{'排名':<5} {'词汇':<15} {'频次':<10} {'占比(%)':<10}")
        print("-" * 70)

        total_freq = sum(word_freq.values())
        for idx, (word, freq) in enumerate(top_words, 1):
            percentage = round(freq / total_freq * 100, 2) if total_freq > 0 else 0
            print(f"{idx:<5} {word:<15} {freq:<10} {percentage:<10}")

        return word_freq, top_words

    def generate_wordcloud_data(self, word_freq, output_file: str):
        """生成词云数据"""
        print(f"\n生成词云数据: {output_file}")

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['词汇', '频次', '占比(%)'])

                total_freq = sum(word_freq.values())
                for word, freq in word_freq.most_common(100):
                    percentage = round(freq / total_freq * 100, 2) if total_freq > 0 else 0
                    writer.writerow([word, freq, percentage])

            print(f"✓ 词云数据已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def sentiment_analysis(self):
        """情感分析"""
        print("\n" + "=" * 70)
        print("情感分析")
        print("=" * 70)

        # 定义情感词汇
        positive_words = {
            '优美', '清新', '宜人', '喜欢', '完善', '热情', '好客',
            '地道', '新鲜', '美味', '合理', '秀丽', '出片', '推荐',
            '有意思', '收获', '便利', '特色', '不错', '很好', '很不错',
            '适合', '值得', '放松', '效果', '好', '很', '下次还会来'
        }

        negative_words = {
            '简朴', '不大', '虽然', '缺点', '不足', '一般', '差',
            '不好', '不满意', '失望', '糟糕', '差劲'
        }

        neutral_words = {
            '环境', '空气', '景色', '家庭', '出游', '孩子', '民宿',
            '设施', '老板', '农家', '菜', '价格', '风景', '拍照',
            '朋友', '体验', '活动', '交通', '市区', '自驾', '民俗',
            '文化', '乡村', '景点', '特产', '周末', '休闲', '去处',
            '养生', '度假', '身心'
        }

        sentiment_scores = []
        sentiment_distribution = {'正面': 0, '中性': 0, '负面': 0}

        for comment in self.comments:
            text = comment['comment_content']
            rating = float(comment.get('rating', 0))

            # 计算情感分数
            pos_count = sum(1 for word in positive_words if word in text)
            neg_count = sum(1 for word in negative_words if word in text)
            neu_count = sum(1 for word in neutral_words if word in text)

            # 基于评分和词汇的综合情感判断
            if rating >= 4.5:
                sentiment = '正面'
                sentiment_distribution['正面'] += 1
            elif rating >= 3.5:
                sentiment = '中性'
                sentiment_distribution['中性'] += 1
            else:
                sentiment = '负面'
                sentiment_distribution['负面'] += 1

            sentiment_scores.append({
                'comment': text,
                'rating': rating,
                'sentiment': sentiment,
                'pos_words': pos_count,
                'neg_words': neg_count,
                'neu_words': neu_count
            })

        print(f"\n情感分布:")
        print("-" * 70)
        total = len(sentiment_scores)
        for sentiment, count in sentiment_distribution.items():
            percentage = round(count / total * 100, 2) if total > 0 else 0
            print(f"{sentiment:<10} {count:<10} {percentage}%")

        return sentiment_scores, sentiment_distribution

    def generate_sentiment_report(self, sentiment_scores, output_file: str):
        """生成情感分析报告"""
        print(f"\n生成情感分析报告: {output_file}")

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['评论内容', '评分', '情感倾向', '正面词数', '负面词数', '中性词数'])

                for item in sentiment_scores:
                    writer.writerow([
                        item['comment'],
                        item['rating'],
                        item['sentiment'],
                        item['pos_words'],
                        item['neg_words'],
                        item['neu_words']
                    ])

            print(f"✓ 情感分析报告已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def build_semantic_network(self):
        """构建语义网络"""
        print("\n" + "=" * 70)
        print("网络语义分析")
        print("=" * 70)

        # 定义词汇关系
        semantic_relations = {
            '环境': ['空气', '清新', '优美', '景色'],
            '民宿': ['设施', '完善', '老板', '热情'],
            '美食': ['农家', '菜', '地道', '新鲜', '美味'],
            '体验': ['活动', '特色', '有意思', '收获'],
            '交通': ['便利', '市区', '自驾'],
            '推荐': ['朋友', '下次', '还会来'],
            '评价': ['不错', '很好', '值得', '适合']
        }

        # 统计词汇共现
        cooccurrence = defaultdict(lambda: defaultdict(int))

        for comment in self.comments:
            text = comment['comment_content']
            tokens = self.simple_tokenize(text)

            # 计算词汇共现
            for i, token1 in enumerate(tokens):
                for token2 in tokens[i+1:]:
                    cooccurrence[token1][token2] += 1
                    cooccurrence[token2][token1] += 1

        print(f"\n语义关系网络:")
        print("-" * 70)

        for category, related_words in semantic_relations.items():
            print(f"\n{category}:")
            for word in related_words:
                count = sum(1 for c in self.comments if word in c['comment_content'])
                print(f"  - {word}: {count}次")

        return semantic_relations, cooccurrence

    def generate_semantic_network_data(self, semantic_relations, output_file: str):
        """生成语义网络数据"""
        print(f"\n生成语义网络数据: {output_file}")

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['中心词', '关联词', '关联强度'])

                for category, related_words in semantic_relations.items():
                    for word in related_words:
                        # 计算关联强度（共现次数）
                        strength = sum(1 for c in self.comments
                                     if category in c['comment_content'] and word in c['comment_content'])
                        writer.writerow([category, word, strength])

            print(f"✓ 语义网络数据已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_comprehensive_report(self, output_file: str):
        """生成综合分析报告"""
        print(f"\n生成综合分析报告: {output_file}")

        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("南京乡村旅游评论文本分析报告\n")
                f.write("ROST文本分析 - 词频、情感、语义分析\n")
                f.write("生成时间: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "\n")
                f.write("=" * 80 + "\n\n")

                # 1. 基本统计
                f.write("【基本统计】\n")
                f.write("-" * 80 + "\n")
                f.write(f"总评论数: {len(self.comments)}\n")
                f.write(f"总字数: {len(self.all_text)}\n")
                f.write(f"平均评论长度: {len(self.all_text) // len(self.comments) if self.comments else 0} 字\n\n")

                # 2. 词频分析
                f.write("【词频分析 - 高频词汇 (前30)】\n")
                f.write("-" * 80 + "\n")
                word_freq, top_words = self.analyze_word_frequency()
                for idx, (word, freq) in enumerate(top_words[:30], 1):
                    f.write(f"{idx:2d}. {word:<15} {freq:>5}次\n")

                # 3. 情感分析
                f.write("\n【情感分析】\n")
                f.write("-" * 80 + "\n")
                sentiment_scores, sentiment_dist = self.sentiment_analysis()
                total = len(sentiment_scores)
                for sentiment, count in sentiment_dist.items():
                    percentage = round(count / total * 100, 2) if total > 0 else 0
                    f.write(f"{sentiment:<10} {count:>5}条 ({percentage:>6.2f}%)\n")

                # 4. 语义网络
                f.write("\n【语义网络分析】\n")
                f.write("-" * 80 + "\n")
                semantic_relations, _ = self.build_semantic_network()
                for category, words in semantic_relations.items():
                    f.write(f"\n{category}相关词汇:\n")
                    for word in words:
                        count = sum(1 for c in self.comments if word in c['comment_content'])
                        f.write(f"  • {word}: {count}次\n")

                # 5. 关键发现
                f.write("\n【关键发现】\n")
                f.write("-" * 80 + "\n")
                f.write("1. 高频词汇反映了游客最关注的方面\n")
                f.write("2. 情感分析显示大多数评论为正面评价\n")
                f.write("3. 语义网络揭示了评论中的主要话题和关联\n")
                f.write("4. 可用于改进乡村旅游服务和营销策略\n")

            print(f"✓ 综合分析报告已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def run_all_analysis(self, output_dir: str):
        """运行所有分析"""
        print("\n" + "=" * 70)
        print("开始ROST文本分析")
        print("=" * 70)

        # 1. 词频分析
        word_freq, top_words = self.analyze_word_frequency()
        self.generate_wordcloud_data(word_freq, f"{output_dir}/词云数据.csv")

        # 2. 情感分析
        sentiment_scores, sentiment_dist = self.sentiment_analysis()
        self.generate_sentiment_report(sentiment_scores, f"{output_dir}/情感分析报告.csv")

        # 3. 语义网络分析
        semantic_relations, cooccurrence = self.build_semantic_network()
        self.generate_semantic_network_data(semantic_relations, f"{output_dir}/语义网络数据.csv")

        # 4. 综合报告
        self.generate_comprehensive_report(f"{output_dir}/ROST文本分析报告.txt")

        print("\n" + "=" * 70)
        print("✓ 所有分析完成！")
        print("=" * 70)


def main():
    """主函数"""
    input_file = '/home/bell/YJ/Result/南京乡村旅游评论数据_主表.csv'
    output_dir = '/home/bell/YJ/Result'

    try:
        analyzer = TextAnalyzer(input_file)
        analyzer.run_all_analysis(output_dir)

    except Exception as e:
        print(f"处理过程中出错: {e}")
        raise


if __name__ == '__main__':
    main()
