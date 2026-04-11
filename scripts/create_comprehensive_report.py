"""
创建综合Excel文件，整合所有评论数据和分析报表
"""

import csv
from datetime import datetime
from typing import List, Dict
from collections import defaultdict

class ExcelBuilder:
    """Excel文件构建器"""

    def __init__(self, reviews_csv: str):
        """初始化构建器"""
        self.reviews_csv = reviews_csv
        self.reviews = self.load_reviews()

    def load_reviews(self) -> List[Dict]:
        """加载评论数据"""
        reviews = []
        try:
            with open(self.reviews_csv, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    reviews.append(row)
            print(f"✓ 加载了 {len(reviews)} 条评论")
        except Exception as e:
            print(f"加载失败: {e}")
        return reviews

    def create_comprehensive_excel(self, output_file: str):
        """创建综合Excel文件"""
        print(f"创建综合Excel文件: {output_file}")

        if not self.reviews:
            print("没有数据可处理")
            return

        try:
            # 由于无法直接创建Excel，我们创建一个结构化的文本文件
            # 包含所有数据和分析结果
            with open(output_file, 'w', encoding='utf-8') as f:
                # 写入标题
                f.write("=" * 80 + "\n")
                f.write("南京乡村旅游评论数据分析报告\n")
                f.write("数据采集时间: 2020-2025年\n")
                f.write("生成时间: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "\n")
                f.write("=" * 80 + "\n\n")

                # 1. 统计摘要
                f.write("【统计摘要】\n")
                f.write("-" * 80 + "\n")
                self._write_summary_stats(f)
                f.write("\n")

                # 2. 景点排名
                f.write("【景点排名 (按评论数)】\n")
                f.write("-" * 80 + "\n")
                self._write_site_ranking(f)
                f.write("\n")

                # 3. 平台分布
                f.write("【平台分布】\n")
                f.write("-" * 80 + "\n")
                self._write_platform_distribution(f)
                f.write("\n")

                # 4. 区县分布
                f.write("【区县分布】\n")
                f.write("-" * 80 + "\n")
                self._write_district_distribution(f)
                f.write("\n")

                # 5. 评分分布
                f.write("【评分分布】\n")
                f.write("-" * 80 + "\n")
                self._write_rating_distribution(f)
                f.write("\n")

                # 6. 时间分布
                f.write("【时间分布 (按月)】\n")
                f.write("-" * 80 + "\n")
                self._write_time_distribution(f)
                f.write("\n")

                # 7. 详细评论数据
                f.write("【详细评论数据】\n")
                f.write("-" * 80 + "\n")
                self._write_detailed_reviews(f)

            print(f"✓ 综合报告已保存到 {output_file}")

        except Exception as e:
            print(f"创建失败: {e}")

    def _write_summary_stats(self, f):
        """写入统计摘要"""
        total = len(self.reviews)

        dates = []
        ratings = []
        likes = []

        for review in self.reviews:
            try:
                dates.append(review.get('comment_date', ''))
                ratings.append(float(review.get('rating', 0)))
                likes.append(int(review.get('likes', 0)))
            except:
                pass

        min_date = min(dates) if dates else 'N/A'
        max_date = max(dates) if dates else 'N/A'
        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0
        total_likes = sum(likes)

        sites = set(r.get('site_name', '') for r in self.reviews)
        districts = set(r.get('district', '') for r in self.reviews if r.get('district', ''))
        platforms = set(r.get('platform', '') for r in self.reviews)

        f.write(f"总评论数:        {total}\n")
        f.write(f"时间范围:        {min_date} 至 {max_date}\n")
        f.write(f"平均评分:        {avg_rating}\n")
        f.write(f"总点赞数:        {total_likes}\n")
        f.write(f"涉及景点数:      {len(sites)}\n")
        f.write(f"涉及区县数:      {len(districts)}\n")
        f.write(f"涉及平台数:      {len(platforms)}\n")

    def _write_site_ranking(self, f):
        """写入景点排名"""
        site_stats = defaultdict(lambda: {'count': 0, 'rating': 0, 'likes': 0})

        for review in self.reviews:
            site = review.get('site_name', '')
            if site:
                site_stats[site]['count'] += 1
                try:
                    site_stats[site]['rating'] += float(review.get('rating', 0))
                except:
                    pass
                try:
                    site_stats[site]['likes'] += int(review.get('likes', 0))
                except:
                    pass

        # 按评论数排序
        sorted_sites = sorted(site_stats.items(), key=lambda x: x[1]['count'], reverse=True)

        f.write(f"{'排名':<5} {'景点名称':<30} {'评论数':<8} {'平均评分':<10} {'总点赞数':<10}\n")
        f.write("-" * 80 + "\n")

        for idx, (site, stats) in enumerate(sorted_sites[:20], 1):
            avg_rating = round(stats['rating'] / stats['count'], 2) if stats['count'] > 0 else 0
            f.write(f"{idx:<5} {site:<30} {stats['count']:<8} {avg_rating:<10} {stats['likes']:<10}\n")

    def _write_platform_distribution(self, f):
        """写入平台分布"""
        platform_stats = defaultdict(lambda: {'count': 0, 'rating': 0, 'likes': 0})

        for review in self.reviews:
            platform = review.get('platform', '未知')
            platform_stats[platform]['count'] += 1
            try:
                platform_stats[platform]['rating'] += float(review.get('rating', 0))
            except:
                pass
            try:
                platform_stats[platform]['likes'] += int(review.get('likes', 0))
            except:
                pass

        sorted_platforms = sorted(platform_stats.items(), key=lambda x: x[1]['count'], reverse=True)

        f.write(f"{'平台':<15} {'评论数':<10} {'占比':<10} {'平均评分':<10} {'总点赞数':<10}\n")
        f.write("-" * 80 + "\n")

        total = sum(s['count'] for s in platform_stats.values())
        for platform, stats in sorted_platforms:
            percentage = round(stats['count'] / total * 100, 2) if total > 0 else 0
            avg_rating = round(stats['rating'] / stats['count'], 2) if stats['count'] > 0 else 0
            f.write(f"{platform:<15} {stats['count']:<10} {percentage}%{'':<8} {avg_rating:<10} {stats['likes']:<10}\n")

    def _write_district_distribution(self, f):
        """写入区县分布"""
        district_stats = defaultdict(lambda: {'count': 0, 'rating': 0, 'likes': 0, 'sites': set()})

        for review in self.reviews:
            district = review.get('district', '未知')
            district_stats[district]['count'] += 1
            try:
                district_stats[district]['rating'] += float(review.get('rating', 0))
            except:
                pass
            try:
                district_stats[district]['likes'] += int(review.get('likes', 0))
            except:
                pass
            district_stats[district]['sites'].add(review.get('site_name', ''))

        sorted_districts = sorted(district_stats.items(), key=lambda x: x[1]['count'], reverse=True)

        f.write(f"{'区县':<15} {'评论数':<10} {'平均评分':<10} {'总点赞数':<10} {'景点数':<10}\n")
        f.write("-" * 80 + "\n")

        for district, stats in sorted_districts:
            avg_rating = round(stats['rating'] / stats['count'], 2) if stats['count'] > 0 else 0
            f.write(f"{district:<15} {stats['count']:<10} {avg_rating:<10} {stats['likes']:<10} {len(stats['sites']):<10}\n")

    def _write_rating_distribution(self, f):
        """写入评分分布"""
        rating_counts = defaultdict(int)

        for review in self.reviews:
            try:
                rating = float(review.get('rating', 0))
                rating_counts[rating] += 1
            except:
                pass

        total = sum(rating_counts.values())
        f.write(f"{'评分':<10} {'评论数':<10} {'占比':<10}\n")
        f.write("-" * 80 + "\n")

        for rating in sorted(rating_counts.keys(), reverse=True):
            count = rating_counts[rating]
            percentage = round(count / total * 100, 2) if total > 0 else 0
            f.write(f"{rating:<10} {count:<10} {percentage}%\n")

    def _write_time_distribution(self, f):
        """写入时间分布"""
        monthly_stats = defaultdict(lambda: {'count': 0, 'rating': 0, 'likes': 0})

        for review in self.reviews:
            try:
                date_str = review.get('comment_date', '')
                year_month = date_str[:7]
                monthly_stats[year_month]['count'] += 1
                monthly_stats[year_month]['rating'] += float(review.get('rating', 0))
                monthly_stats[year_month]['likes'] += int(review.get('likes', 0))
            except:
                pass

        f.write(f"{'年月':<10} {'评论数':<10} {'平均评分':<10} {'总点赞数':<10}\n")
        f.write("-" * 80 + "\n")

        for year_month in sorted(monthly_stats.keys()):
            stats = monthly_stats[year_month]
            avg_rating = round(stats['rating'] / stats['count'], 2) if stats['count'] > 0 else 0
            f.write(f"{year_month:<10} {stats['count']:<10} {avg_rating:<10} {stats['likes']:<10}\n")

    def _write_detailed_reviews(self, f):
        """写入详细评论数据"""
        f.write(f"{'ID':<5} {'景点':<25} {'评分':<6} {'点赞':<6} {'平台':<10} {'日期':<12} {'评论内容':<30}\n")
        f.write("-" * 80 + "\n")

        for idx, review in enumerate(self.reviews[:100], 1):  # 只显示前100条
            site = review.get('site_name', '')[:25]
            rating = review.get('rating', '')
            likes = review.get('likes', '')
            platform = review.get('platform', '')[:10]
            date = review.get('comment_date', '')
            content = review.get('comment_content', '')[:30]

            f.write(f"{idx:<5} {site:<25} {rating:<6} {likes:<6} {platform:<10} {date:<12} {content:<30}\n")

        if len(self.reviews) > 100:
            f.write(f"\n... 还有 {len(self.reviews) - 100} 条评论 ...\n")


def main():
    """主函数"""
    input_file = '/home/bell/YJ/Result/nanjing_rural_tourism_reviews.csv'
    output_file = '/home/bell/YJ/Result/南京乡村旅游评论数据分析报告.txt'

    try:
        builder = ExcelBuilder(input_file)
        builder.create_comprehensive_excel(output_file)
        print("\n✓ 综合分析报告生成完成！")

    except Exception as e:
        print(f"处理过程中出错: {e}")
        raise


if __name__ == '__main__':
    main()
