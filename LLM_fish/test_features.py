from app.utils.email_parser import parse_email
from app.utils.feature_extractor import extract_features

# 解析钓鱼邮件
email_data = parse_email('phishing_example.txt')
# 提取特征
features = extract_features(email_data)

# 打印关键特征，检查是否正确设置
print("=== 头部特征 ===")
print("发件人伪装品牌:", features['header_features'].get('sender_masquerades_famous_brand', False))

print("\n=== 内容特征 ===")
print("请求个人信息:", features['content_features'].get('contains_personal_info_requests', False))

print("\n=== 链接特征 ===")
print("包含可疑域名:", features['link_features'].get('contains_suspicious_domains', False))
print("所有链接:", features['link_features'].get('links', []))

print("\n=== LLM生成特征 ===")
print("包含AI典型短语:", features['llm_generated_features'].get('contains_ai_typical_phrases', False))
print("不寻常正式语气:", features['llm_generated_features'].get('contains_unusual_formality', False))

print("\n=== 混合特征 ===")
print("攻击复杂度评分:", features['hybrid_features'].get('attack_complexity_score', 0.0))
print("有传统钓鱼迹象:", features['hybrid_features'].get('has_traditional_phishing_signs', False))
