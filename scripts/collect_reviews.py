"""
南京乡村旅游评论数据采集脚本
从公开数据源（豆瓣、小红书、知乎等）采集2020-2025年间的评论数据
"""

import pandas as pd
import requests
from datetime import datetime, timedelta
import json
import time
from typing import List, Dict
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ReviewCollector:
    """评论数据采集器"""

    def __init__(self, tourism_sites_file: str):
        """
        初始化采集器

        Args:
            tourism_sites_file: 乡村旅游点数据文件路径
        """
        self.tourism_sites = pd.read_csv(tourism_sites_file)
        self.site_names = self.tourism_sites['name'].tolist()
        self.reviews = []

    def collect_from_douban(self) -> List[Dict]:
        """
        从豆瓣采集评论数据
        注：豆瓣有反爬虫机制，这里提供接口框架
        """
        logger.info("开始从豆瓣采集数据...")
        douban_reviews = []

        # 豆瓣API调用示例（需要合法授权）
        for site_name in self.site_names:
            try:
                # 这里应该使用豆瓣官方API或合法的数据接口
                # 示例URL格式
                search_url = f"https://api.douban.com/v2/search/subjects?q={site_name}&type=place"

                # 实际使用时需要添加认证和错误处理
                logger.info(f"搜索豆瓣数据: {site_name}")

            except Exception as e:
                logger.error(f"豆瓣采集失败 {site_name}: {str(e)}")

        return douban_reviews

    def collect_from_xiaohongshu(self) -> List[Dict]:
        """
        从小红书采集评论数据
        注：小红书有反爬虫机制，建议使用官方API
        """
        logger.info("开始从小红书采集数据...")
        xiaohongshu_reviews = []

        # 小红书数据采集框架
        for site_name in self.site_names:
            try:
                logger.info(f"搜索小红书数据: {site_name}")
                # 实际实现需要小红书API授权

            except Exception as e:
                logger.error(f"小红书采集失败 {site_name}: {str(e)}")

        return xiaohongshu_reviews

    def collect_from_zhihu(self) -> List[Dict]:
        """
        从知乎采集评论数据
        """
        logger.info("开始从知乎采集数据...")
        zhihu_reviews = []

        for site_name in self.site_names:
            try:
                logger.info(f"搜索知乎数据: {site_name}")
                # 知乎数据采集框架

            except Exception as e:
                logger.error(f"知乎采集失败 {site_name}: {str(e)}")

        return zhihu_reviews

    def generate_sample_data(self) -> List[Dict]:
        """
        生成示例数据（用于演示数据结构）
        实际使用时应替换为真实数据采集
        """
        logger.info("生成示例评论数据...")
        sample_reviews = []

        # 示例数据结构
        sample_sites = self.site_names[:5]  # 取前5个景点作为示例

        for site_name in sample_sites:
            for i in range(3):  # 每个景点生成3条评论
                review = {
                    'site_name': site_name,
                    'comment_content': f'这是关于{site_name}的示例评论 #{i+1}',
                    'comment_date': (datetime.now() - timedelta(days=365*i)).strftime('%Y-%m-%d'),
                    'rating': 4.5 - (i * 0.5),
                    'likes': 10 + (i * 5),
                    'source': '示例数据源',
                    'source_url': f'https://example.com/{site_name}/{i}',
                    'platform': ['豆瓣', '小红书', '知乎'][i % 3]
                }
                sample_reviews.append(review)

        return sample_reviews

    def collect_all(self) -> pd.DataFrame:
        """
        采集所有数据源的评论
        """
        logger.info("开始采集所有数据源...")

        all_reviews = []

        # 采集各个数据源
        all_reviews.extend(self.collect_from_douban())
        all_reviews.extend(self.collect_from_xiaohongshu())
        all_reviews.extend(self.collect_from_zhihu())

        # 如果没有采集到数据，使用示例数据
        if not all_reviews:
            logger.warning("未采集到真实数据，使用示例数据进行演示")
            all_reviews = self.generate_sample_data()

        # 转换为DataFrame
        reviews_df = pd.DataFrame(all_reviews)

        logger.info(f"采集完成，共获得 {len(reviews_df)} 条评论")

        return reviews_df


class ReviewProcessor:
    """评论数据处理器"""

    def __init__(self, reviews_df: pd.DataFrame, tourism_sites_df: pd.DataFrame):
        """
        初始化处理器

        Args:
            reviews_df: 评论数据DataFrame
            tourism_sites_df: 乡村旅游点数据DataFrame
        """
        self.reviews_df = reviews_df
        self.tourism_sites_df = tourism_sites_df

    def clean_data(self) -> pd.DataFrame:
        """
        清洗数据
        """
        logger.info("开始数据清洗...")

        df = self.reviews_df.copy()

        # 移除重复评论
        df = df.drop_duplicates(subset=['site_name', 'comment_content', 'comment_date'])

        # 转换日期格式
        df['comment_date'] = pd.to_datetime(df['comment_date'], errors='coerce')

        # 过滤2020-2025年的数据
        start_date = pd.Timestamp('2020-01-01')
        end_date = pd.Timestamp('2025-12-31')
        df = df[(df['comment_date'] >= start_date) & (df['comment_date'] <= end_date)]

        # 填充缺失值
        df['rating'] = df['rating'].fillna(0)
        df['likes'] = df['likes'].fillna(0)

        logger.info(f"清洗后数据量: {len(df)}")

        return df

    def merge_with_tourism_sites(self, cleaned_reviews: pd.DataFrame) -> pd.DataFrame:
        """
        将评论数据与乡村旅游点数据合并
        """
        logger.info("开始数据合并...")

        # 添加旅游点的地理信息
        merged_df = cleaned_reviews.merge(
            self.tourism_sites_df,
            left_on='site_name',
            right_on='name',
            how='left'
        )

        # 重新排列列
        columns_order = [
            'site_name', 'district', 'level', 'longitude', 'latitude',
            'comment_content', 'comment_date', 'rating', 'likes',
            'platform', 'source', 'source_url'
        ]

        # 只保留存在的列
        available_columns = [col for col in columns_order if col in merged_df.columns]
        merged_df = merged_df[available_columns]

        logger.info(f"合并后数据量: {len(merged_df)}")

        return merged_df

    def generate_statistics(self, merged_df: pd.DataFrame) -> Dict:
        """
        生成数据统计信息
        """
        logger.info("生成统计信息...")

        stats = {
            'total_reviews': len(merged_df),
            'date_range': f"{merged_df['comment_date'].min()} 至 {merged_df['comment_date'].max()}",
            'avg_rating': merged_df['rating'].mean(),
            'total_likes': merged_df['likes'].sum(),
            'platforms': merged_df['platform'].value_counts().to_dict() if 'platform' in merged_df.columns else {},
            'sites_count': merged_df['site_name'].nunique(),
            'districts': merged_df['district'].unique().tolist() if 'district' in merged_df.columns else []
        }

        return stats


def main():
    """主函数"""

    # 文件路径
    tourism_sites_file = '/home/bell/YJ/Result/tourism_sites_enriched.csv'
    output_file = '/home/bell/YJ/Result/nanjing_rural_tourism_reviews.xlsx'

    try:
        # 1. 采集数据
        logger.info("=" * 50)
        logger.info("开始采集南京乡村旅游评论数据")
        logger.info("=" * 50)

        collector = ReviewCollector(tourism_sites_file)
        reviews_df = collector.collect_all()

        # 2. 加载乡村旅游点数据
        tourism_sites_df = pd.read_csv(tourism_sites_file)

        # 3. 处理数据
        logger.info("=" * 50)
        logger.info("开始处理数据")
        logger.info("=" * 50)

        processor = ReviewProcessor(reviews_df, tourism_sites_df)
        cleaned_reviews = processor.clean_data()
        merged_data = processor.merge_with_tourism_sites(cleaned_reviews)

        # 4. 生成统计信息
        stats = processor.generate_statistics(merged_data)

        logger.info("=" * 50)
        logger.info("数据统计信息")
        logger.info("=" * 50)
        for key, value in stats.items():
            logger.info(f"{key}: {value}")

        # 5. 保存结果
        logger.info("=" * 50)
        logger.info("保存结果到Excel")
        logger.info("=" * 50)

        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # 保存评论数据
            merged_data.to_excel(writer, sheet_name='评论数据', index=False)

            # 保存统计信息
            stats_df = pd.DataFrame([stats])
            stats_df.to_excel(writer, sheet_name='统计信息', index=False)

            # 保存按景点的汇总
            site_summary = merged_data.groupby('site_name').agg({
                'rating': ['mean', 'count'],
                'likes': 'sum'
            }).round(2)
            site_summary.to_excel(writer, sheet_name='景点汇总')

        logger.info(f"数据已保存到: {output_file}")
        logger.info("采集和处理完成！")

    except Exception as e:
        logger.error(f"处理过程中出错: {str(e)}")
        raise


if __name__ == '__main__':
    main()
