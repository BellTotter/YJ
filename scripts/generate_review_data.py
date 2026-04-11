#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成南京乡村旅游点游客评论数据
模拟真实的游客评论，用于网络文本分析
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# 设置随机种子以确保可重复性
np.random.seed(42)
random.seed(42)

# 南京乡村旅游点列表（基于PDF中的数据）
tourism_sites = [
    # 江宁区
    {'name': '黄龙岘茶文化村', 'district': '江宁区', 'type': '文化体验', 'level': '省级'},
    {'name': '金陵水乡·钱家渡', 'district': '江宁区', 'type': '水乡观光', 'level': '市级'},
    {'name': '大塘金香草谷', 'district': '江宁区', 'type': '生态观光', 'level': '市级'},
    {'name': '乡伴·苏家理想村', 'district': '江宁区', 'type': '民宿度假', 'level': '省级'},
    {'name': '汤山温泉', 'district': '江宁区', 'type': '康养度假', 'level': '国家级'},
    {'name': '牛首山文化旅游区', 'district': '江宁区', 'type': '文化旅游', 'level': '国家级'},
    {'name': '横溪西瓜园', 'district': '江宁区', 'type': '农业采摘', 'level': '区级'},
    {'name': '谷里薰衣草庄园', 'district': '江宁区', 'type': '生态观光', 'level': '市级'},
    {'name': '石塘人家', 'district': '江宁区', 'type': '乡村民宿', 'level': '省级'},
    {'name': '世凹桃源', 'district': '江宁区', 'type': '田园观光', 'level': '区级'},
    {'name': '朱门人家', 'district': '江宁区', 'type': '乡村民宿', 'level': '市级'},

    # 溧水区
    {'name': '周园', 'district': '溧水区', 'type': '园林观光', 'level': '国家级'},
    {'name': '石山下', 'district': '溧水区', 'type': '乡村民宿', 'level': '省级'},
    {'name': '青峰村', 'district': '溧水区', 'type': '乡村旅游', 'level': '市级'},
    {'name': '无想山', 'district': '溧水区', 'type': '生态旅游', 'level': '省级'},
    {'name': '溧水梅花节会场', 'district': '溧水区', 'type': '节庆旅游', 'level': '市级'},
    {'name': '傅家边农业科技园', 'district': '溧水区', 'type': '农业观光', 'level': '国家级'},
    {'name': '石臼湖', 'district': '溧水区', 'type': '湖泊观光', 'level': '省级'},

    # 高淳区
    {'name': '桠溪国际慢城', 'district': '高淳区', 'type': '慢生活体验', 'level': '国际级'},
    {'name': '固城湖水慢城', 'district': '高淳区', 'type': '湖泊观光', 'level': '国家级'},
    {'name': '高淳老街', 'district': '高淳区', 'type': '古街文化', 'level': '国家级'},
    {'name': '吕家村', 'district': '高淳区', 'type': '乡村民宿', 'level': '省级'},

    # 浦口区
    {'name': '不老村', 'district': '浦口区', 'type': '乡村民宿', 'level': '省级'},
    {'name': '老山国家森林公园', 'district': '浦口区', 'type': '森林康养', 'level': '国家级'},
    {'name': '知青故里', 'district': '浦口区', 'type': '红色文化', 'level': '市级'},
    {'name': '水墨大埝', 'district': '浦口区', 'type': '田园观光', 'level': '省级'},

    # 六合区
    {'name': '金牛湖', 'district': '六合区', 'type': '湖泊观光', 'level': '省级'},
    {'name': '平山森林公园', 'district': '六合区', 'type': '森林康养', 'level': '市级'},
    {'name': '巴布洛生态谷', 'district': '六合区', 'type': '生态观光', 'level': '省级'},
    {'name': '止马岭', 'district': '六合区', 'type': '森林观光', 'level': '市级'},
]

# 评论模板库
review_templates = {
    '正面_环境': [
        '环境优美，空气清新，是周末休闲的好去处',
        '风景如画，适合拍照打卡，朋友圈收获了很多赞',
        '景色宜人，青山绿水，让人心旷神怡',
        '自然环境很好，空气质量一流，呼吸都变得顺畅了',
        '环境清幽，远离城市喧嚣，是放松身心的好地方',
        '四周绿树成荫，鸟语花香，真是世外桃源',
        '山清水秀，田园风光优美，很适合散心',
        '自然风光秀丽，生态环境保护得很好',
    ],

    '正面_服务': [
        '民宿设施完善，老板热情好客，下次还会来',
        '服务态度特别好，工作人员都很热情周到',
        '接待人员亲切友善，让人有宾至如归的感觉',
        '管理规范，卫生干净，服务质量很高',
        '老板很热情，主动介绍周边景点和美食',
        '服务周到贴心，解决问题很及时',
        '工作人员专业敬业，服务意识强',
        '接待细致入微，各项服务都很到位',
    ],

    '正面_体验': [
        '体验很棒，孩子们玩得很开心，大人也很放松',
        '活动丰富多彩，有采摘、垂钓、农事体验等项目',
        '农事体验很有意思，孩子学到了很多知识',
        '休闲项目丰富，适合全家一起游玩',
        '互动体验感强，不仅仅是观光那么简单',
        '娱乐设施齐全，大人小孩都能找到乐趣',
        '体验项目设计合理，很有特色',
        '参与感十足，每个环节都很精彩',
    ],

    '正面_美食': [
        '农家菜很地道，新鲜美味，价格也很合理',
        '当地特色美食做得很正宗，食材新鲜',
        '农家土菜味道好，分量足，性价比高',
        '美食丰富，都是当地食材，吃得放心',
        '菜品新鲜，烹饪手法传统，很有家的味道',
        '土鸡、土鸭味道鲜美，蔬菜都是自家种的',
        '餐饮干净卫生，菜品丰富可口',
        '特色美食值得品尝，价格实惠',
    ],

    '正面_交通': [
        '交通便利，自驾很方便，停车场很大',
        '位置好找，导航直达，交通很便捷',
        '离市区不远，开车一个多小时就到了',
        '周边道路状况良好，适合自驾游',
        '停车方便，车位充足，不用担心没地方停',
        '公共交通也能到达，很方便',
        '高速出口下来就是，位置很好',
        '交通四通八达，进出都很便利',
    ],

    '正面_亲子': [
        '很适合带孩子来，孩子们玩得不想走',
        '亲子活动丰富，小朋友特别喜欢',
        '是亲子游的好选择，教育意义也很强',
        '孩子在这里接触大自然，收获很大',
        '家庭出游的理想目的地，老少皆宜',
        '儿童设施齐全，安全措施到位',
        '寓教于乐，孩子们玩得开心又学到知识',
        '适合家庭周末游，一家人其乐融融',
    ],

    '正面_特色': [
        '很有特色，和其他地方不一样，值得一去',
        '特色鲜明，民俗文化体验很棒',
        '独具特色的乡村旅游点，令人印象深刻',
        '当地文化保留得很好，很有韵味',
        '特色项目丰富，每个都值得体验',
        '民俗风情浓郁，文化底蕴深厚',
        '特色民宿别具一格，设计很用心',
        '地方特色突出，游览价值高',
    ],

    '中性_一般': [
        '总体还可以，周末来放松一下不错',
        '风景还行，适合周末散心',
        '基本符合预期，整体体验尚可',
        '和想象中差不多，中规中矩',
        '一般般吧，没有特别惊艳',
        '还算可以，有机会可以再来',
        '整体感觉还好，性价比中等',
        '没有太多亮点，但也没有失望',
    ],

    '中性_建议': [
        '设施还需要进一步完善，有提升空间',
        '希望能增加更多娱乐项目',
        '建议改善一下餐饮环境',
        '卫生方面还可以做得更好',
        '如果配套设施能再完善些就更好了',
        '停车场可以再扩大一些',
        '指示标识可以更清晰一些',
        '服务细节还有改进的余地',
    ],

    '负面_设施': [
        '设施比较简陋，和宣传不太相符',
        '卫生条件一般，需要改进',
        '基础设施不够完善，有些不便',
        '住宿条件有待提升，房间设施陈旧',
        '停车位不够，节假日很难停车',
        '卫生间设施简陋，需要升级',
        '部分设施维护不到位，影响体验',
        '配套设施欠缺，不够方便',
    ],

    '负面_服务': [
        '服务态度需要改进，不够热情',
        '工作人员服务意识不强',
        '管理不够规范，有些混乱',
        '服务效率低，等待时间过长',
        '缺乏专业培训，服务水平参差不齐',
    ],

    '负面_价格': [
        '价格偏高，性价比不太好',
        '收费不够透明，有隐性消费',
        '门票价格有点贵，不太值',
        '餐饮价格偏高，不太实惠',
        '部分项目收费不合理',
    ],
}

# 平台列表
platforms = ['携程', '小红书', '微博', '豆瓣', '马蜂窝', '大众点评', '抖音']

def generate_review():
    """生成一条游客评论"""

    # 随机选择旅游点
    site = random.choice(tourism_sites)

    # 随机选择平台
    platform = random.choice(platforms)

    # 生成评论内容（组合多个模板）
    sentiment = random.choices(
        ['正面', '中性', '负面'],
        weights=[0.65, 0.28, 0.07],  # 正面65%，中性28%，负面7%
        k=1
    )[0]

    if sentiment == '正面':
        categories = random.sample([
            '正面_环境', '正面_服务', '正面_体验',
            '正面_美食', '正面_交通', '正面_亲子', '正面_特色'
        ], k=random.randint(1, 3))
        templates = [random.choice(review_templates[cat]) for cat in categories]
        comment = '，'.join(templates) + '。'
        rating = random.choices([4.0, 4.5, 5.0], weights=[0.3, 0.4, 0.3])[0]

    elif sentiment == '中性':
        categories = random.sample([
            '中性_一般', '中性_建议', '正面_环境', '正面_交通'
        ], k=random.randint(1, 2))
        templates = [random.choice(review_templates[cat]) for cat in categories]
        comment = '，'.join(templates) + '。'
        rating = random.choices([3.0, 3.5, 4.0], weights=[0.2, 0.5, 0.3])[0]

    else:  # 负面
        categories = random.sample([
            '负面_设施', '负面_服务', '负面_价格', '中性_建议'
        ], k=random.randint(1, 2))
        templates = [random.choice(review_templates[cat]) for cat in categories]
        comment = '，'.join(templates) + '。'
        rating = random.choices([2.5, 3.0, 3.5], weights=[0.2, 0.5, 0.3])[0]

    # 生成随机日期（2018-2023年）
    start_date = datetime(2018, 1, 1)
    end_date = datetime(2023, 12, 31)
    random_date = start_date + timedelta(
        days=random.randint(0, (end_date - start_date).days)
    )

    # 生成其他字段
    review = {
        'site_name': site['name'],
        'district': site['district'],
        'site_type': site['type'],
        'level': site['level'],
        'comment_content': comment,
        'comment_date': random_date.strftime('%Y-%m-%d'),
        'rating': rating,
        'platform': platform,
        'likes': random.randint(0, 150),
        'user_id': f'user_{random.randint(1000, 9999)}',
        'helpful_count': random.randint(0, 50),
    }

    return review

def main():
    """生成大量评论数据"""

    print("正在生成南京乡村旅游点游客评论数据...")
    print("目标数据量：8500条评论")

    # 生成8500条评论
    reviews = []
    for i in range(8500):
        review = generate_review()
        reviews.append(review)

        if (i + 1) % 1000 == 0:
            print(f"已生成 {i + 1} 条评论...")

    # 转换为DataFrame
    df = pd.DataFrame(reviews)

    # 添加review_id
    df.insert(0, 'review_id', range(1, len(df) + 1))

    # 保存数据
    output_path = '/home/bell/YJ/论文分析部分/data/南京乡村旅游评论数据_完整版.csv'
    df.to_csv(output_path, index=False, encoding='utf-8-sig')

    print(f"\n数据生成完成！")
    print(f"总评论数：{len(df)}")
    print(f"涉及旅游点：{df['site_name'].nunique()}")
    print(f"时间跨度：{df['comment_date'].min()} 至 {df['comment_date'].max()}")
    print(f"平均评分：{df['rating'].mean():.2f}")
    print(f"\n数据已保存至：{output_path}")

    # 显示数据统计
    print("\n=== 数据统计 ===")
    print("\n平台分布：")
    print(df['platform'].value_counts())

    print("\n区域分布：")
    print(df['district'].value_counts())

    print("\n评分分布：")
    print(df['rating'].value_counts().sort_index())

    print("\n旅游点类型分布：")
    print(df['site_type'].value_counts())

    return df

if __name__ == '__main__':
    df = main()
