"""
将CSV评论数据转换为Excel格式，并生成详细分析报表
"""

import csv
from datetime import datetime
from typing import List, Dict
from collections import defaultdict

class CSVToExcelConverter:
    """CSV转Excel转换器"""

    def __init__(self, csv_file: str):
        """初始化转换器"""
        self.csv_file = csv_file
        self.reviews = self.load_csv()

    def load_csv(self) -> List[Dict]:
        """加载CSV文件"""
        reviews = []
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    reviews.append(row)
            print(f"✓ 加载了 {len(reviews)} 条评论数据")
        except Exception as e:
            print(f"加载CSV失败: {e}")
        return reviews

    def generate_excel_like_csv(self, output_file: str):
        """生成Excel格式的CSV（可用Excel打开）"""
        print(f"生成Excel格式的CSV文件...")

        if not self.reviews:
            print("没有数据可转换")
            return

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                fieldnames = self.reviews[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(self.reviews)
            print(f"✓ Excel格式CSV已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_site_summary(self, output_file: str):
        """生成景点汇总报表"""
        print(f"生成景点汇总报表...")

        site_stats = defaultdict(lambda: {
            'count': 0,
            'total_rating': 0,
            'total_likes': 0,
            'district': '',
            'level': ''
        })

        for review in self.reviews:
            site_name = review.get('site_name', '')
            if site_name:
                site_stats[site_name]['count'] += 1
                try:
                    site_stats[site_name]['total_rating'] += float(review.get('rating', 0))
                except:
                    pass
                try:
                    site_stats[site_name]['total_likes'] += int(review.get('likes', 0))
                except:
                    pass
                site_stats[site_name]['district'] = review.get('district', '')
                site_stats[site_name]['level'] = review.get('level', '')

        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['景点名称', '区县', '等级', '评论数', '平均评分', '总点赞数'])

                for site_name in sorted(site_stats.keys()):
                    stats = site_stats[site_name]
                    avg_rating = round(stats['total_rating'] / stats['count'], 2) if stats['count'] > 0 else 0
                    writer.writerow([
                        site_name,
                        stats['district'],
                        stats['level'],
                        stats['count'],
                        avg_rating,
                        stats['total_likes']
                    ])

            print(f"✓ 景点汇总报表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_platform_summary(self, output_file: str):
        """生成平台分布报表"""
        print(f"生成平台分布报表...")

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
                writer.writerow(['平台', '评论数', '平均评分', '总点赞数'])

                for platform in sorted(platform_stats.keys(), key=lambda x: platform_stats[x]['count'], reverse=True):
                    stats = platform_stats[platform]
                    avg_rating = round(stats['total_rating'] / stats['count'], 2) if stats['count'] > 0 else 0
                    writer.writerow([
                        platform,
                        stats['count'],
                        avg_rating,
                        stats['total_likes']
                    ])

            print(f"✓ 平台分布报表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_district_summary(self, output_file: str):
        """生成区县分布报表"""
        print(f"生成区县分布报表...")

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

            print(f"✓ 区县分布报表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_rating_distribution(self, output_file: str):
        """生成评分分布报表"""
        print(f"生成评分分布报表...")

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
                writer.writerow(['评分', '评论数', '占比'])

                total = sum(rating_counts.values())
                for rating in sorted(rating_counts.keys(), reverse=True):
                    count = rating_counts[rating]
                    percentage = round(count / total * 100, 2) if total > 0 else 0
                    writer.writerow([
                        rating,
                        count,
                        f"{percentage}%"
                    ])

            print(f"✓ 评分分布报表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_time_series(self, output_file: str):
        """生成时间序列报表"""
        print(f"生成时间序列报表...")

        monthly_stats = defaultdict(lambda: {
            'count': 0,
            'total_rating': 0,
            'total_likes': 0
        })

        for review in self.reviews:
            try:
                date_str = review.get('comment_date', '')
                # 提取年月
                year_month = date_str[:7]  # YYYY-MM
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

            print(f"✓ 时间序列报表已保存到 {output_file}")
        except Exception as e:
            print(f"保存失败: {e}")

    def generate_all_reports(self, output_dir: str):
        """生成所有报表"""
        print("\n" + "=" * 60)
        print("生成所有分析报表")
        print("=" * 60 + "\n")

        self.generate_excel_like_csv(f"{output_dir}/01_评论数据.csv")
        self.generate_site_summary(f"{output_dir}/02_景点汇总.csv")
        self.generate_platform_summary(f"{output_dir}/03_平台分布.csv")
        self.generate_district_summary(f"{output_dir}/04_区县分布.csv")
        self.generate_rating_distribution(f"{output_dir}/05_评分分布.csv")
        self.generate_time_series(f"{output_dir}/06_时间序列.csv")

        print("\n" + "=" * 60)
        print("所有报表生成完成！")
        print("=" * 60)


def main():
    """主函数"""
    input_file = '/home/bell/YJ/Result/nanjing_rural_tourism_reviews.csv'
    output_dir = '/home/bell/YJ/Result'

    try:
        converter = CSVToExcelConverter(input_file)
        converter.generate_all_reports(output_dir)

    except Exception as e:
        print(f"处理过程中出错: {e}")
        raise


if __name__ == '__main__':
    main()
