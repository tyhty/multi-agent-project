#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
综合测试脚本：完整展示钓鱼邮件检测流程
"""

import os
import sys
from app.utils.email_parser import parse_email
from app.utils.feature_extractor import extract_features

# 设置项目根目录
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_comprehensive_detection():
    """测试完整的邮件检测流程"""
    print("=" * 60)
    print("综合测试：钓鱼邮件检测流程")
    print("=" * 60)
    
    # 1. 测试邮件路径
    test_email_path = "phishing_example.txt"
    print(f"\n1. 测试邮件文件: {test_email_path}")
    
    # 2. 解析邮件
    print("\n2. 开始解析邮件...")
    email_data = parse_email(test_email_path)
    
    print("   ✅ 邮件解析完成")
    print(f"   - 发件人: {email_data.get('sender')}")
    print(f"   - 收件人: {email_data.get('recipients')}")
    print(f"   - 主题: {email_data.get('subject')}")
    print(f"   - 正文长度: {len(email_data.get('body_text', ''))} 字符")
    print(f"   - 链接数量: {len(email_data.get('links', []))}")
    
    # 3. 提取特征
    print("\n3. 开始提取特征...")
    features = extract_features(email_data)
    
    print("   ✅ 特征提取完成")
    
    # 4. 展示特征检测结果
    print("\n4. 特征检测结果:")
    
    # 头部特征
    print("\n   📧 头部特征:")
    for key, value in features.get('header_features', {}).items():
        print(f"      - {key}: {value}")
    
    # 内容特征  
    print("\n   📝 内容特征:")
    for key, value in features.get('content_features', {}).items():
        print(f"      - {key}: {value}")
    
    # 链接特征
    print("\n   🔗 链接特征:")
    link_features = features.get('link_features', {})
    for key, value in link_features.items():
        if key != 'links':  # 不打印完整链接列表（会很长）
            print(f"      - {key}: {value}")
    print(f"      - 链接列表: {link_features.get('links', [])}")
    
    # 混合特征
    print("\n   🧪 混合特征:")
    for key, value in features.get('hybrid_features', {}).items():
        print(f"      - {key}: {value}")
    
    # 5. 总结检测结果
    print("\n5. 检测总结:")
    
    # 计算可疑评分
    score = 0
    if features.get('header_features', {}).get('sender_impersonates_brand', False):
        score += 25
    if features.get('content_features', {}).get('contains_personal_info_requests', False):
        score += 25
    if features.get('link_features', {}).get('contains_suspicious_domains', False):
        score += 25
    if features.get('hybrid_features', {}).get('has_traditional_phishing_signs', False):
        score += 25
    
    print(f"   - 综合可疑评分: {score}/100")
    
    if score >= 75:
        print("   - 检测结论: 该邮件高度疑似钓鱼邮件！")
    elif score >= 50:
        print("   - 检测结论: 该邮件可疑，建议谨慎处理！")
    elif score >= 25:
        print("   - 检测结论: 该邮件有潜在风险，需注意！")
    else:
        print("   - 检测结论: 该邮件暂未发现钓鱼特征。")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_comprehensive_detection()