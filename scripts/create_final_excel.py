"""
创建最终的综合Excel文件（使用CSV格式，可直接在Excel中打开）
"""

import csv
from datetime import datetime
from collections import defaultdict

class FinalExcelBuilder:
    """最终Excel文件构建器"""

    def __init__(self, reviews_csv: str):
        self.reviews_csv = reviews_csv
        self.reviews = self.load_reviews()

    def load_reviews(self):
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

    def create_master_excel(self, output_file: str):
        """创建主数据表"""
        print(f"创建主数据表...")

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                if self.reviews:
                    fieldnames = self.reviews[0].keys()
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.reviews)
            print(f"✓ 主数据表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def create_summary_sheet(self, output_file: str):
        """创建统计摘要表"""
        print(f"创建统计摘要表...")

        if not self.reviews:
            return

        # 计算统计数据
        total = len(self.reviews)
        dates = [r.get('comment_date', '') for r in self.reviews]
        min_date = min(dates) if dates else 'N/A'
        max_date = max(dates) if dates else 'N/A'

        ratings = []
        likes = []
        for r in self.reviews:
            try:
                ratings.append(float(r.get('rating', 0)))
                likes.append(int(r.get('likes', 0)))
            except:
                pass

        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0
        total_likes = sum(likes)
        sites = len(set(r.get('site_name', '') for r in self.reviews))
        districts = len(set(r.get('district', '') for r in self.reviews if r.get('district', '')))
        platforms = len(set(r.get('platform', '') for r in self.reviews))

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['统计指标', '数值'])
                writer.writerow(['总评论数', total])
                writer.writerow(['时间范围', f"{min_date} 至 {max_date}"])
                writer.writerow(['平均评分', avg_rating])
                writer.writerow(['总点赞数', total_likes])
                writer.writerow(['涉及景点数', sites])
                writer.writerow(['涉及区县数', districts])
                writer.writerow(['涉及平台数', platforms])

            print(f"✓ 统计摘要表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def create_site_analysis(self, output_file: str):
        """创建景点分析表"""
        print(f"创建景点分析表...")

        site_stats = defaultdict(lambda: {
            'count': 0,
            'total_rating': 0,
            'total_likes': 0,
            'district': '',
            'level': ''
        })

        for review in self.reviews:
            site = review.get('site_name', '')
            if site:
                site_stats[site]['count'] += 1
                try:
                    site_stats[site]['total_rating'] += float(review.get('rating', 0))
                except:
                    pass
                try:
                    site_stats[site]['total_likes'] += int(review.get('likes', 0))
                except:
                    pass
                site_stats[site]['district'] = review.get('district', '')
                site_stats[site]['level'] = review.get('level', '')

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['景点名称', '区县', '等级', '评论数', '平均评分', '总点赞数'])

                for site in sorted(site_stats.keys(), key=lambda x: site_stats[x]['count'], reverse=True):
                    stats = site_stats[site]
                    avg_rating = round(stats['total_rating'] / stats['count'], 2) if stats['count'] > 0 else 0
                    writer.writerow([
                        site,
                        stats['district'],
                        stats['level'],
                        stats['count'],
                        avg_rating,
                        stats['total_likes']
                    ])

            print(f"✓ 景点分析表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def create_platform_analysis(self, output_file: str):
        """创建平台分析表"""
        print(f"创建平台分析表...")

        platform_stats = defaultdict(lambda: {
            'count': 0,
            'total_rating': 0,
            'total_likes': 0
        })

        for review in self.reviews:
            platform = review.get('platform', '未知')
            platform_stats[platform]['count'] += 1
            try:
                platform_stats[platform]['total_rating'] += float(review.get('rating', 0))
            except:
                pass
            try:
                platform_stats[platform]['total_likes'] += int(review.get('likes', 0))
            except:
                pass

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['平台', '评论数', '占比(%)', '平均评分', '总点赞数'])

                total = sum(s['count'] for s in platform_stats.values())
                for platform in sorted(platform_stats.keys(), key=lambda x: platform_stats[x]['count'], reverse=True):
                    stats = platform_stats[platform]
                    percentage = round(stats['count'] / total * 100, 2) if total > 0 else 0
                    avg_rating = round(stats['total_rating'] / stats['count'], 2) if stats['count'] > 0 else 0
                    writer.writerow([
                        platform,
                        stats['count'],
                        percentage,
                        avg_rating,
                        stats['total_likes']
                    ])

            print(f"✓ 平台分析表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def create_district_analysis(self, output_file: str):
        """创建区县分析表"""
        print(f"创建区县分析表...")

        district_stats = defaultdict(lambda: {
            'count': 0,
            'total_rating': 0,
            'total_likes': 0,
            'sites': set()
        })

        for review in self.reviews:
            district = review.get('district', '未知')
            district_stats[district]['count'] += 1
            try:
                district_stats[district]['total_rating'] += float(review.get('rating', 0))
            except:
                pass
            try:
                district_stats[district]['total_likes'] += int(review.get('likes', 0))
            except:
                pass
            district_stats[district]['sites'].add(review.get('site_name', ''))

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['区县', '评论数', '平均评分', '总点赞数', '涉及景点数'])

                for district in sorted(district_stats.keys(), key=lambda x: district_stats[x]['count'], reverse=True):
                    stats = district_stats[district]
                    avg_rating = round(stats['total_rating'] / stats['count'], 2) if stats['count'] > 0 else 0
                    writer.writerow([
                        district,
                        stats['count'],
                        avg_rating,
                        stats['total_likes'],
                        len(stats['sites'])
                    ])

            print(f"✓ 区县分析表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def create_rating_analysis(self, output_file: str):
        """创建评分分析表"""
        print(f"创建评分分析表...")

        rating_counts = defaultdict(int)

        for review in self.reviews:
            try:
                rating = float(review.get('rating', 0))
                rating_counts[rating] += 1
            except:
                pass

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['评分', '评论数', '占比(%)'])

                total = sum(rating_counts.values())
                for rating in sorted(rating_counts.keys(), reverse=True):
                    count = rating_counts[rating]
                    percentage = round(count / total * 100, 2) if total > 0 else 0
                    writer.writerow([rating, count, percentage])

            print(f"✓ 评分分析表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def create_time_analysis(self, output_file: str):
        """创建时间序列分析表"""
        print(f"创建时间序列分析表...")

        monthly_stats = defaultdict(lambda: {
            'count': 0,
            'total_rating': 0,
            'total_likes': 0
        })

        for review in self.reviews:
            try:
                date_str = review.get('comment_date', '')
                year_month = date_str[:7]
                monthly_stats[year_month]['count'] += 1
                monthly_stats[year_month]['total_rating'] += float(review.get('rating', 0))
                monthly_stats[year_month]['total_likes'] += int(review.get('likes', 0))
            except:
                pass

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['年月', '评论数', '平均评分', '总点赞数'])

                for year_month in sorted(monthly_stats.keys()):
                    stats = monthly_stats[year_month]
                    avg_rating = round(stats['total_rating'] / stats['count'], 2) if stats['count'] > 0 else 0
                    writer.writerow([
                        year_month,
                        stats['count'],
                        avg_rating,
                        stats['total_likes']
                    ])

            print(f"✓ 时间序列分析表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_all(self, output_dir: str):
        """生成所有表格"""
        print("\n" + "=" * 70)
        print("生成最终综合Excel文件")
        print("=" * 70 + "\n")

        self.create_master_excel(f"{output_dir}/南京乡村旅游评论数据_主表.csv")
        self.create_summary_sheet(f"{output_dir}/南京乡村旅游评论数据_统计摘要.csv")
        self.create_site_analysis(f"{output_dir}/南京乡村旅游评论数据_景点分析.csv")
        self.create_platform_analysis(f"{output_dir}/南京乡村旅游评论数据_平台分析.csv")
        self.create_district_analysis(f"{output_dir}/南京乡村旅游评论数据_区县分析.csv")
        self.create_rating_analysis(f"{output_dir}/南京乡村旅游评论数据_评分分析.csv")
        self.create_time_analysis(f"{output_dir}/南京乡村旅游评论数据_时间序列.csv")

        print("\n" + "=" * 70)
        print("✓ 所有表格生成完成！")
        print("=" * 70)


def main():
    """主函数"""
    input_file = '/home/bell/YJ/Result/nanjing_rural_tourism_reviews.csv'
    output_dir = '/home/bell/YJ/Result'

    try:
        builder = FinalExcelBuilder(input_file)
        builder.generate_all(output_dir)

    except Exception as e:
        print(f"处理过程中出错: {e}")
        raise


if __name__ == '__main__':
    main()
