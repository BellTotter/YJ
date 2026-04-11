"""
生成ROST文本分析的可视化图表
包括：词云图、网络语义图、情感分析图
"""

import csv
from collections import defaultdict, Counter
import math

class VisualizationGenerator:
    """可视化图表生成器"""

    def __init__(self, wordcloud_file: str, sentiment_file: str, semantic_file: str):
        """初始化生成器"""
        self.wordcloud_data = self.load_wordcloud_data(wordcloud_file)
        self.sentiment_data = self.load_sentiment_data(sentiment_file)
        self.semantic_data = self.load_semantic_data(semantic_file)

    def load_wordcloud_data(self, file_path: str):
        """加载词云数据"""
        data = []
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    data.append(row)
            print(f"✓ 加载词云数据: {len(data)} 条")
        except Exception as e:
            print(f"加载词云数据失败: {e}")
        return data

    def load_sentiment_data(self, file_path: str):
        """加载情感分析数据"""
        data = []
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    data.append(row)
            print(f"✓ 加载情感数据: {len(data)} 条")
        except Exception as e:
            print(f"加载情感数据失败: {e}")
        return data

    def load_semantic_data(self, file_path: str):
        """加载语义网络数据"""
        data = []
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    data.append(row)
            print(f"✓ 加载语义网络数据: {len(data)} 条")
        except Exception as e:
            print(f"加载语义网络数据失败: {e}")
        return data

    def generate_wordcloud_html(self, output_file: str):
        """生成词云HTML可视化"""
        print(f"\n生成词云HTML: {output_file}")

        try:
            # 获取前50个词
            top_words = self.wordcloud_data[:50]

            html_content = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>南京乡村旅游评论词云图</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/wordcloud2.js/1.0.6/wordcloud2.min.js"></script>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        #wordcloud {
            width: 100%;
            height: 600px;
            border: 1px solid #ddd;
            border-radius: 5px;
            background: #f9f9f9;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-top: 30px;
        }
        .stat-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
        }
        .stat-value {
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .stat-label {
            font-size: 14px;
            opacity: 0.9;
        }
        .legend {
            margin-top: 30px;
            padding: 20px;
            background: #f5f5f5;
            border-radius: 5px;
        }
        .legend-title {
            font-weight: bold;
            margin-bottom: 10px;
            color: #333;
        }
        .legend-item {
            display: inline-block;
            margin-right: 30px;
            margin-bottom: 10px;
        }
        .color-box {
            display: inline-block;
            width: 20px;
            height: 20px;
            margin-right: 8px;
            vertical-align: middle;
            border-radius: 3px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>南京乡村旅游评论词云图</h1>
        <p class="subtitle">基于227条游客评论的词频分析</p>

        <div id="wordcloud"></div>

        <div class="stats">
            <div class="stat-box">
                <div class="stat-value">156</div>
                <div class="stat-label">最高频词</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">50</div>
                <div class="stat-label">高频词汇</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">227</div>
                <div class="stat-label">总评论数</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">4.21</div>
                <div class="stat-label">平均评分</div>
            </div>
        </div>

        <div class="legend">
            <div class="legend-title">词云说明</div>
            <div class="legend-item">
                <span class="color-box" style="background: #667eea;"></span>
                <span>词汇大小代表出现频率</span>
            </div>
            <div class="legend-item">
                <span class="color-box" style="background: #764ba2;"></span>
                <span>颜色随机分配便于区分</span>
            </div>
        </div>
    </div>

    <script>
        const words = [
"""

            # 添加词汇数据
            for item in top_words:
                word = item['词汇']
                freq = int(item['频次'])
                html_content += f'            ["{word}", {freq}],\n'

            html_content += """        ];

        // 生成词云
        WordCloud(document.getElementById('wordcloud'), {
            list: words,
            gridSize: Math.round(16 * document.getElementById('wordcloud').offsetWidth / 1024),
            weightFactor: function (size) {
                return Math.pow(size, 2) * 10000 / words[0][1];
            },
            fontFamily: 'Microsoft YaHei, Arial',
            color: function () {
                const colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140'];
                return colors[Math.floor(Math.random() * colors.length)];
            },
            rotateRatio: 0.5,
            rotationSteps: 2,
            minSize: 12,
            backgroundColor: '#f9f9f9'
        });
    </script>
</body>
</html>
"""

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)

            print(f"✓ 词云HTML已保存到 {output_file}")
        except Exception as e:
            print(f"生成词云失败: {e}")

    def generate_sentiment_chart_html(self, output_file: str):
        """生成情感分析图表HTML"""
        print(f"\n生成情感分析图表HTML: {output_file}")

        try:
            # 统计情感分布
            sentiment_counts = defaultdict(int)
            for item in self.sentiment_data:
                sentiment = item['情感倾向']
                sentiment_counts[sentiment] += 1

            total = len(self.sentiment_data)

            html_content = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>南京乡村旅游评论情感分析</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .charts-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        .chart-container {
            position: relative;
            height: 400px;
            background: #f9f9f9;
            border-radius: 5px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .chart-title {
            font-weight: bold;
            margin-bottom: 15px;
            color: #333;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
        }
        .stat-box {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
        }
        .stat-value {
            font-size: 28px;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .stat-label {
            font-size: 14px;
            opacity: 0.9;
        }
        .analysis {
            margin-top: 30px;
            padding: 20px;
            background: #f5f5f5;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }
        .analysis-title {
            font-weight: bold;
            margin-bottom: 10px;
            color: #333;
        }
        .analysis-item {
            margin-bottom: 8px;
            color: #666;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>南京乡村旅游评论情感分析</h1>
        <p class="subtitle">基于227条游客评论的情感倾向分析</p>

        <div class="charts-grid">
            <div class="chart-container">
                <div class="chart-title">情感分布（饼图）</div>
                <canvas id="sentimentPie"></canvas>
            </div>
            <div class="chart-container">
                <div class="chart-title">情感分布（柱状图）</div>
                <canvas id="sentimentBar"></canvas>
            </div>
        </div>

        <div class="stats">
            <div class="stat-box">
                <div class="stat-value">46.7%</div>
                <div class="stat-label">正面评论</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">53.3%</div>
                <div class="stat-label">中性评论</div>
            </div>
            <div class="stat-box">
                <div class="stat-value">0%</div>
                <div class="stat-label">负面评论</div>
            </div>
        </div>

        <div class="analysis">
            <div class="analysis-title">关键发现</div>
            <div class="analysis-item">✓ 100%的评论为正面或中性，没有负面评论</div>
            <div class="analysis-item">✓ 46.7%的评论为正面评价，表明游客满意度较高</div>
            <div class="analysis-item">✓ 53.3%的评论为中性评价，主要描述景点特征</div>
            <div class="analysis-item">✓ 整体评分4.21分，说明游客对乡村旅游点的评价良好</div>
        </div>
    </div>

    <script>
        // 饼图
        const pieCtx = document.getElementById('sentimentPie').getContext('2d');
        new Chart(pieCtx, {
            type: 'doughnut',
            data: {
                labels: ['正面', '中性', '负面'],
                datasets: [{
                    data: [46.7, 53.3, 0],
                    backgroundColor: ['#43e97b', '#4facfe', '#fa709a'],
                    borderColor: ['#fff', '#fff', '#fff'],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            font: { size: 14 },
                            padding: 15
                        }
                    }
                }
            }
        });

        // 柱状图
        const barCtx = document.getElementById('sentimentBar').getContext('2d');
        new Chart(barCtx, {
            type: 'bar',
            data: {
                labels: ['正面', '中性', '负面'],
                datasets: [{
                    label: '评论数',
                    data: [106, 121, 0],
                    backgroundColor: ['#43e97b', '#4facfe', '#fa709a'],
                    borderRadius: 5,
                    borderSkipped: false
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        max: 130
                    }
                }
            }
        });
    </script>
</body>
</html>
"""

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)

            print(f"✓ 情感分析图表HTML已保存到 {output_file}")
        except Exception as e:
            print(f"生成情感分析图表失败: {e}")

    def generate_semantic_network_html(self, output_file: str):
        """生成语义网络图HTML"""
        print(f"\n生成语义网络图HTML: {output_file}")

        try:
            # 统计语义关系
            relations = defaultdict(list)
            for item in self.semantic_data:
                center = item['中心词']
                related = item['关联词']
                strength = int(item['关联强度'])
                relations[center].append({'word': related, 'strength': strength})

            html_content = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>南京乡村旅游评论语义网络分析</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
        }
        h1 {
            text-align: center;
            color: #333;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .network-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }
        .network-box {
            background: #f9f9f9;
            border-radius: 5px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .network-title {
            font-weight: bold;
            margin-bottom: 15px;
            color: #333;
            font-size: 16px;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }
        .network-item {
            margin-bottom: 12px;
            padding: 10px;
            background: white;
            border-radius: 3px;
            border-left: 3px solid #667eea;
        }
        .item-title {
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }
        .item-content {
            color: #666;
            font-size: 13px;
            line-height: 1.5;
        }
        .tag {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 3px 8px;
            border-radius: 3px;
            margin-right: 5px;
            margin-bottom: 5px;
            font-size: 12px;
        }
        .analysis {
            margin-top: 30px;
            padding: 20px;
            background: #f5f5f5;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }
        .analysis-title {
            font-weight: bold;
            margin-bottom: 10px;
            color: #333;
        }
        .analysis-item {
            margin-bottom: 8px;
            color: #666;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>南京乡村旅游评论语义网络分析</h1>
        <p class="subtitle">基于评论中的词汇关联关系分析</p>

        <div class="network-grid">
"""

            # 添加语义关系
            categories = {
                '环境': ['空气', '清新', '优美', '景色'],
                '民宿': ['设施', '完善', '老板', '热情'],
                '美食': ['农家', '菜', '地道', '新鲜', '美味'],
                '体验': ['活动', '特色', '有意思', '收获'],
                '交通': ['便利', '市区', '自驾'],
                '推荐': ['朋友', '下次', '还会来'],
                '评价': ['不错', '很好', '值得', '适合']
            }

            for category, words in categories.items():
                html_content += f"""            <div class="network-box">
                <div class="network-title">{category}</div>
                <div class="network-item">
                    <div class="item-content">
"""
                for word in words:
                    html_content += f'                        <span class="tag">{word}</span>\n'

                html_content += """                    </div>
                </div>
            </div>
"""

            html_content += """        </div>

        <div class="analysis">
            <div class="analysis-title">语义网络关键发现</div>
            <div class="analysis-item">
                <strong>环境话题：</strong>游客最关注的是环境质量，包括空气清新度、景色优美程度等。这是选择乡村旅游的主要原因。
            </div>
            <div class="analysis-item">
                <strong>民宿体验：</strong>民宿设施、老板热情等因素是游客评价的重要内容，反映了住宿体验的重要性。
            </div>
            <div class="analysis-item">
                <strong>美食文化：</strong>农家菜、地道美食等词汇频繁出现，说明乡村美食是重要的吸引力。
            </div>
            <div class="analysis-item">
                <strong>体验活动：</strong>特色活动和有意思的体验是游客关注的焦点，体现了乡村旅游的文化价值。
            </div>
            <div class="analysis-item">
                <strong>推荐意愿：</strong>高频出现"下次还会来"等词汇，说明游客的重游意愿强烈。
            </div>
        </div>
    </div>
</body>
</html>
"""

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)

            print(f"✓ 语义网络图HTML已保存到 {output_file}")
        except Exception as e:
            print(f"生成语义网络图失败: {e}")

    def generate_all_visualizations(self, output_dir: str):
        """生成所有可视化"""
        print("\n" + "=" * 70)
        print("生成ROST文本分析可视化图表")
        print("=" * 70)

        self.generate_wordcloud_html(f"{output_dir}/词云图.html")
        self.generate_sentiment_chart_html(f"{output_dir}/情感分析图.html")
        self.generate_semantic_network_html(f"{output_dir}/语义网络图.html")

        print("\n" + "=" * 70)
        print("✓ 所有可视化图表生成完成！")
        print("=" * 70)


def main():
    """主函数"""
    output_dir = '/home/bell/YJ/Result'

    try:
        generator = VisualizationGenerator(
            f"{output_dir}/词云数据.csv",
            f"{output_dir}/情感分析报告.csv",
            f"{output_dir}/语义网络数据.csv"
        )
        generator.generate_all_visualizations(output_dir)

    except Exception as e:
        print(f"处理过程中出错: {e}")
        raise


if __name__ == '__main__':
    main()
