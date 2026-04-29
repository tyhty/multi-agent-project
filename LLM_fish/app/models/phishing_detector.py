import os
from openai import OpenAI
from openai import APIError
from config import Config

# 配置智谱API
def configure_api():
    """
    配置智谱API密钥
    """
    if Config.ZHIPU_API_KEY:
        # 创建OpenAI客户端实例
        client = OpenAI(
            api_key=Config.ZHIPU_API_KEY,
            base_url=Config.API_BASE_URL
        )
        return client
    else:
        raise ValueError("未找到智谱API密钥。请在环境变量或配置文件中设置ZHIPU_API_KEY。")

def detect_phishing(email_data, features):
    """
    使用大模型检测钓鱼邮件
    :param email_data: 解析后的邮件数据字典
    :param features: 提取的特征字典
    :return: 检测结果字典
    """
    try:
        # 配置智谱API
        client = configure_api()
        
        # 构建提示词
        prompt = build_prompt(email_data, features)
        
        # 调用智谱API（使用OpenAI兼容接口）
        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[
                {"role": "system", "content": "你是一个专业的网络安全专家，擅长检测钓鱼邮件、LLM生成的恶意邮件以及混合攻击。请分析以下邮件内容和提取的特征，判断这是否是一封钓鱼邮件，并提供详细的分析。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,  # 降低温度以获得更确定性的结果
            max_tokens=1000   # 设置最大令牌数
        )
        
        # 解析响应
        analysis = response.choices[0].message.content.strip()
        
        # 生成检测结果
        result = generate_detection_result(analysis, features)
        
        return result
    
    except APIError as e:
        print(f"智谱API调用错误: {e}")
        # 提供基于特征的回退检测
        return fallback_detection(features)
    
    except Exception as e:
        print(f"检测过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        # 提供基于特征的回退检测
        return fallback_detection(features)

def build_prompt(email_data, features):
    """
    构建用于大模型的提示词
    :param email_data: 解析后的邮件数据字典
    :param features: 提取的特征字典
    :return: 构建好的提示词字符串
    """
    # 邮件基本信息
    prompt = f"邮件发件人: {email_data.get('sender', '未知')}\n"
    prompt += f"邮件主题: {email_data.get('subject', '无主题')}\n"
    prompt += f"邮件日期: {email_data.get('date', '未知')}\n\n"
    
    # 邮件内容预览（限制长度）
    body_preview = email_data.get('body_text', '')[:500]  # 只取前500个字符
    if len(email_data.get('body_text', '')) > 500:
        body_preview += "...（内容过长，已截断）"
    prompt += f"邮件内容预览:\n{body_preview}\n\n"
    
    # 提取的特征
    prompt += "提取的特征:\n"
    
    # 头部特征
    header_feats = features.get('header_features', {})
    prompt += "1. 邮件头部特征:\n"
    prompt += f"   - 发件人伪装知名品牌: {'是' if header_feats.get('sender_masquerades_famous_brand', False) else '否'}\n"
    prompt += f"   - 主题包含紧急词语: {'是' if header_feats.get('subject_contains_urgent_words', False) else '否'}\n"
    prompt += f"   - 主题包含金融词语: {'是' if header_feats.get('subject_contains_financial_words', False) else '否'}\n"
    prompt += f"   - 收件人数量: {header_feats.get('recipient_count', 0)}\n"
    
    # 内容特征
    content_feats = features.get('content_features', {})
    prompt += "2. 邮件内容特征:\n"
    prompt += f"   - 包含可疑关键词: {'是' if content_feats.get('contains_suspicious_keywords', False) else '否'}\n"
    prompt += f"   - 请求个人信息: {'是' if content_feats.get('contains_personal_info_requests', False) else '否'}\n"
    prompt += f"   - 包含紧急短语: {'是' if content_feats.get('contains_urgent_phrases', False) else '否'}\n"
    prompt += f"   - HTML包含表单: {'是' if content_feats.get('html_contains_form', False) else '否'}\n"
    
    # 链接特征
    link_feats = features.get('link_features', {})
    prompt += "3. 链接特征:\n"
    prompt += f"   - 链接总数: {link_feats.get('total_links', 0)}\n"
    prompt += f"   - 包含短链接: {'是' if link_feats.get('contains_short_links', False) else '否'}\n"
    prompt += f"   - 包含可疑域名: {'是' if link_feats.get('contains_suspicious_domains', False) else '否'}\n"
    prompt += f"   - 包含HTTP链接: {'是' if link_feats.get('has_http_links', False) else '否'}\n"
    
    # 附件特征
    attachment_feats = features.get('attachment_features', {})
    prompt += "4. 附件特征:\n"
    prompt += f"   - 附件总数: {attachment_feats.get('total_attachments', 0)}\n"
    prompt += f"   - 包含可执行文件: {'是' if attachment_feats.get('contains_executable_attachments', False) else '否'}\n"
    
    # LLM生成特征
    llm_feats = features.get('llm_generated_features', {})
    prompt += "5. LLM生成特征:\n"
    prompt += f"   - 包含AI典型短语: {'是' if llm_feats.get('contains_ai_typical_phrases', False) else '否'}\n"
    prompt += f"   - 异常正式用语: {'是' if llm_feats.get('contains_unusual_formality', False) else '否'}\n"
    
    # 混合特征
    hybrid_feats = features.get('hybrid_features', {})
    prompt += "6. 混合攻击特征:\n"
    prompt += f"   - 包含传统钓鱼特征: {'是' if hybrid_feats.get('has_traditional_phishing_signs', False) else '否'}\n"
    prompt += f"   - 包含LLM生成特征: {'是' if hybrid_feats.get('has_llm_generated_signs', False) else '否'}\n"
    prompt += f"   - 潜在混合攻击: {'是' if hybrid_feats.get('is_potential_hybrid_attack', False) else '否'}\n"
    prompt += f"   - 攻击复杂度评分: {hybrid_feats.get('attack_complexity_score', 0):.2f}\n"
    
    # 询问大模型
    prompt += "\n请根据以上信息回答以下问题：\n"
    prompt += "1. 这封邮件是否是钓鱼邮件？请回答'是'或'否'。\n"
    prompt += "2. 如果是钓鱼邮件，它属于哪种类型？（传统钓鱼、LLM生成、混合攻击）\n"
    prompt += "3. 请详细分析邮件中的恶意特征和行为。\n"
    prompt += "4. 请提供针对性的防护建议。\n"
    
    return prompt

def generate_detection_result(analysis, features):
    """
    从大模型的分析中生成结构化的检测结果
    :param analysis: 大模型的分析结果
    :param features: 提取的特征字典
    :return: 检测结果字典
    """
    # 初始化结果
    result = {
        'is_phishing': False,
        'phishing_type': '未知',
        'confidence_score': 0.0,
        'analysis': analysis,
        'key_malicious_features': [],
        '防护建议': '',
        '原始特征': features
    }
    
    # 解析大模型的回答
    lines = analysis.split('\n')
    
    for i, line in enumerate(lines):
        line_lower = line.lower()
        
        # 检测是否为钓鱼邮件
        if '1.' in line_lower or '是否是钓鱼邮件' in line_lower:
            if '是' in line_lower:
                result['is_phishing'] = True
                # 设置置信度分数
                result['confidence_score'] = calculate_confidence_score(features)
            elif '否' in line_lower:
                result['is_phishing'] = False
                result['confidence_score'] = 0.0
        
        # 检测钓鱼邮件类型
        elif '2.' in line_lower or '类型' in line_lower:
            if '传统钓鱼' in line_lower:
                result['phishing_type'] = '传统钓鱼'
            elif 'llm生成' in line_lower or 'ai生成' in line_lower or '人工智能生成' in line_lower:
                result['phishing_type'] = 'LLM生成'
            elif '混合攻击' in line_lower:
                result['phishing_type'] = '混合攻击'
        
        # 提取防护建议
        elif '4.' in line_lower or '防护建议' in line_lower:
            # 获取后续行作为防护建议
            suggestions = []
            for j in range(i+1, len(lines)):
                if lines[j].startswith('1.') or lines[j].startswith('2.') or lines[j].startswith('3.') or lines[j].startswith('4.'):
                    break
                suggestions.append(lines[j].strip())
            result['防护建议'] = '\n'.join(suggestions)
    
    # 提取关键恶意特征
    result['key_malicious_features'] = extract_key_malicious_features(analysis)
    
    return result

def extract_key_malicious_features(analysis):
    """
    从大模型的分析中提取关键恶意特征
    :param analysis: 大模型的分析结果
    :return: 关键恶意特征列表
    """
    key_features = []
    
    # 查找包含"特征"、"恶意"、"钓鱼"等关键词的行
    lines = analysis.split('\n')
    
    for line in lines:
        if any(keyword in line.lower() for keyword in ['特征', '恶意', '钓鱼', '可疑', '危险', '风险']):
            key_features.append(line.strip())
    
    return key_features

def calculate_confidence_score(features):
    """
    基于提取的特征计算置信度分数
    :param features: 提取的特征字典
    :return: 置信度分数（0-1之间）
    """
    score = 0.0
    
    # 权重配置
    weights = {
        '传统钓鱼特征': 0.3,
        'LLM生成特征': 0.3,
        '混合攻击特征': 0.4
    }
    
    # 计算传统钓鱼特征分数
    traditional_score = 0.0
    header_feats = features.get('header_features', {})
    content_feats = features.get('content_features', {})
    link_feats = features.get('link_features', {})
    
    if header_feats.get('sender_masquerades_famous_brand', False):
        traditional_score += 0.3
    if content_feats.get('contains_personal_info_requests', False):
        traditional_score += 0.3
    if link_feats.get('contains_suspicious_domains', False):
        traditional_score += 0.4
    
    # 计算LLM生成特征分数
    llm_score = 0.0
    llm_feats = features.get('llm_generated_features', {})
    
    if llm_feats.get('contains_ai_typical_phrases', False):
        llm_score += 0.5
    if llm_feats.get('contains_unusual_formality', False):
        llm_score += 0.5
    
    # 计算混合攻击特征分数
    hybrid_feats = features.get('hybrid_features', {})
    hybrid_score = hybrid_feats.get('attack_complexity_score', 0)
    
    # 计算总分数
    score = (
        traditional_score * weights['传统钓鱼特征'] +
        llm_score * weights['LLM生成特征'] +
        hybrid_score * weights['混合攻击特征']
    )
    
    # 确保分数在0-1之间
    score = max(0.0, min(1.0, score))
    
    return score

def fallback_detection(features):
    """
    当大模型检测失败时，基于特征的回退检测
    :param features: 提取的特征字典
    :return: 回退检测结果
    """
    result = {
        'is_phishing': False,
        'phishing_type': '未知',
        'confidence_score': 0.0,
        'analysis': "由于API调用失败，使用基于特征的回退检测。",
        'key_malicious_features': [],
        '防护建议': "无法获取详细防护建议。请使用其他方法进一步分析此邮件。",
        '原始特征': features
    }
    
    # 计算置信度分数
    confidence_score = calculate_confidence_score(features)
    result['confidence_score'] = confidence_score
    
    # 根据分数判断是否为钓鱼邮件
    if confidence_score >= Config.PHISHING_THRESHOLD:
        result['is_phishing'] = True
        
        # 判断钓鱼邮件类型
        hybrid_feats = features.get('hybrid_features', {})
        if hybrid_feats.get('is_potential_hybrid_attack', False):
            result['phishing_type'] = '混合攻击'
        elif hybrid_feats.get('has_llm_generated_signs', False):
            result['phishing_type'] = 'LLM生成'
        else:
            result['phishing_type'] = '传统钓鱼'
        
        # 提取关键恶意特征
        result['key_malicious_features'] = extract_key_features_from_features(features)
        
    return result

def extract_key_features_from_features(features):
    """
    从提取的特征中提取关键恶意特征
    :param features: 提取的特征字典
    :return: 关键恶意特征列表
    """
    key_features = []
    
    # 检查头部特征
    header_feats = features.get('header_features', {})
    if header_feats.get('sender_masquerades_famous_brand', False):
        key_features.append("发件人伪装成知名品牌")
    if header_feats.get('subject_contains_urgent_words', False):
        key_features.append("主题包含紧急词语")
    if header_feats.get('subject_contains_financial_words', False):
        key_features.append("主题包含金融词语")
    
    # 检查内容特征
    content_feats = features.get('content_features', {})
    if content_feats.get('contains_suspicious_keywords', False):
        key_features.append("内容包含可疑关键词")
    if content_feats.get('contains_personal_info_requests', False):
        key_features.append("请求个人敏感信息")
    if content_feats.get('contains_urgent_phrases', False):
        key_features.append("内容包含紧急短语")
    
    # 检查链接特征
    link_feats = features.get('link_features', {})
    if link_feats.get('contains_short_links', False):
        key_features.append("包含短链接")
    if link_feats.get('contains_suspicious_domains', False):
        key_features.append("包含可疑域名链接")
    if link_feats.get('has_http_links', False):
        key_features.append("包含不安全的HTTP链接")
    
    # 检查附件特征
    attachment_feats = features.get('attachment_features', {})
    if attachment_feats.get('contains_executable_attachments', False):
        key_features.append("包含可执行文件附件")
    
    # 检查LLM生成特征
    llm_feats = features.get('llm_generated_features', {})
    if llm_feats.get('contains_ai_typical_phrases', False):
        key_features.append("包含典型的AI生成短语")
    if llm_feats.get('contains_unusual_formality', False):
        key_features.append("包含异常正式的用语")
    
    return key_features
