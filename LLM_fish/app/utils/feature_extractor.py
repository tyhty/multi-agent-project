import re
import string
from collections import Counter
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# 尝试下载必要的NLTK数据
# 注意：在生产环境中，建议提前手动下载这些数据

def safe_word_tokenize(text):
    """
    安全的分词函数，当NLTK数据不可用时使用备选方案
    :param text: 要分词的文本
    :return: 分词结果
    """
    try:
        return word_tokenize(text)
    except LookupError:
        # 如果NLTK数据不可用，使用简单的正则表达式分词作为备选
        return re.findall(r'\b\w+\b', text)

def safe_stopwords():
    """
    安全的停用词获取函数，当NLTK数据不可用时使用备选方案
    :return: 停用词集合
    """
    try:
        return set(stopwords.words('english'))
    except LookupError:
        # 如果NLTK数据不可用，返回一个基本的停用词列表作为备选
        return {'the', 'a', 'an', 'and', 'or', 'but', 'is', 'are', 'was', 'were', 'in', 'on', 'at', 'to', 'for', 'of'}

def extract_features(email_data):
    """
    从邮件数据中提取特征
    :param email_data: 解析后的邮件数据字典
    :return: 提取的特征字典
    """
    features = {
        'header_features': {},
        'content_features': {},
        'link_features': {},
        'attachment_features': {},
        'llm_generated_features': {},
        'hybrid_features': {}
    }
    
    # 提取邮件头部特征
    features['header_features'] = extract_header_features(email_data)
    
    # 提取邮件内容特征
    features['content_features'] = extract_content_features(email_data)
    
    # 提取链接特征
    features['link_features'] = extract_link_features(email_data)
    
    # 提取附件特征
    features['attachment_features'] = extract_attachment_features(email_data)
    
    # 提取LLM生成特征
    features['llm_generated_features'] = extract_llm_generated_features(email_data)
    
    # 提取混合特征
    features['hybrid_features'] = extract_hybrid_features(features)
    
    return features

def extract_header_features(email_data):
    """
    提取邮件头部特征
    :param email_data: 解析后的邮件数据字典
    :return: 头部特征字典
    """
    header_features = {
        'sender_contains_suspicious_domain': False,
        'sender_masquerades_famous_brand': False,
        'subject_contains_urgent_words': False,
        'subject_contains_financial_words': False,
        'subject_contains_threatening_words': False,
        'recipient_count': len(email_data.get('recipients', [])),
        'is_mass_email': False,
        'contains_spf_record': False,
        'contains_dkim_record': False,
        'contains_dmarc_record': False
    }
    
    # 检查发件人域名
    sender = email_data.get('sender', '')
    if '@' in sender:
        domain = sender.split('@')[-1]
        # 检查是否包含可疑域名
        suspicious_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'aol.com']
        header_features['sender_contains_suspicious_domain'] = domain.lower() in suspicious_domains
        
        # 检查是否伪装成知名品牌（增加中文品牌支持）
        famous_brands = ['microsoft', 'google', 'apple', 'amazon', 'paypal', 'bank', 'security', 'support', 
                        'wechat', '微信', 'alipay', '支付宝', 'taobao', '淘宝', 'baidu', '百度']
        for brand in famous_brands:
            if brand in sender.lower() or brand in sender and brand not in domain.lower():
                header_features['sender_masquerades_famous_brand'] = True
                break
    
    # 检查主题行
    subject = email_data.get('subject', '')
    
    # 紧急词语
    urgent_words = ['urgent', 'immediate', 'action required', 'important', 'priority', 'asap']
    for word in urgent_words:
        if word in subject.lower():
            header_features['subject_contains_urgent_words'] = True
            break
    
    # 金融词语
    financial_words = ['payment', 'invoice', 'bill', 'transaction', 'account', 'bank', 'money', 'deposit', 'withdraw', 'transfer']
    for word in financial_words:
        if word in subject.lower():
            header_features['subject_contains_financial_words'] = True
            break
    
    # 威胁性词语
    threatening_words = ['warning', 'alert', 'suspended', 'blocked', 'disabled', 'expired', 'compromised', 'hacked']
    for word in threatening_words:
        if word in subject.lower():
            header_features['subject_contains_threatening_words'] = True
            break
    
    # 检查是否为群发邮件
    if header_features['recipient_count'] > 1:
        header_features['is_mass_email'] = True
    
    # 检查邮件认证记录
    headers = email_data.get('headers', {})
    if 'Received-SPF' in headers:
        header_features['contains_spf_record'] = True
    if 'DKIM-Signature' in headers:
        header_features['contains_dkim_record'] = True
    if 'DMARC-Filter' in headers:
        header_features['contains_dmarc_record'] = True
    
    return header_features

def extract_content_features(email_data):
    """
    提取邮件内容特征
    :param email_data: 解析后的邮件数据字典
    :return: 内容特征字典
    """
    content_features = {
        'body_text_length': len(email_data.get('body_text', '')),
        'body_html_length': len(email_data.get('body_html', '')),
        'contains_suspicious_keywords': False,
        'contains_urgent_phrases': False,
        'contains_threats': False,
        'contains_spelling_errors': False,
        'contains_personal_info_requests': False,
        'contains_fake_urgency': False,
        'html_contains_iframe': False,
        'html_contains_javascript': False,
        'html_contains_form': False,
        'html_contains_embed': False
    }
    
    # 合并文本和HTML内容
    body_text = email_data.get('body_text', '')
    body_html = email_data.get('body_html', '')
    combined_content = body_text + ' ' + body_html
    
    # 检查可疑关键词
    suspicious_keywords = ['password', 'credit card', 'social security', 'ssn', 'account number', 'bank account', 'verify', 'confirm', 'update', 'validate']
    for keyword in suspicious_keywords:
        if keyword in combined_content.lower():
            content_features['contains_suspicious_keywords'] = True
            break
    
    # 检查紧急短语
    urgent_phrases = ['act now', 'limited time', 'don\'t delay', 'final notice', 'last chance', 'immediate action']
    for phrase in urgent_phrases:
        if phrase in combined_content.lower():
            content_features['contains_urgent_phrases'] = True
            break
    
    # 检查威胁
    threats = ['account will be suspended', 'access will be blocked', 'legal action', 'report to authorities']
    for threat in threats:
        if threat in combined_content.lower():
            content_features['contains_threats'] = True
            break
    
    # 检查个人信息请求（增加中文支持和更多关键词）
    info_requests = [
        'enter your', 'provide your', 'send your', 'submit your', 'give us your',
        '提供您的', '输入您的', '提交您的', '请提供', '请输入', '验证您的', '确认您的',
        '需要您验证', '需要您提供', '请验证', '请提供以下信息', '请输入以下信息'
    ]
    
    # 检查是否包含个人信息请求短语
    for request in info_requests:
        if request in combined_content.lower() or request in combined_content:
            content_features['contains_personal_info_requests'] = True
            break
    
    # 检查是否包含敏感信息关键词
    if not content_features['contains_personal_info_requests']:
        sensitive_info_keywords = [
            '支付密码', '银行卡号', '身份证号', '手机号码', '验证码', '登录密码',
            'password', 'bank card', 'credit card', 'id card', 'ssn', 'social security number',
            'phone number', 'verification code', 'login credentials'
        ]
        
        for keyword in sensitive_info_keywords:
            if keyword in combined_content:
                content_features['contains_personal_info_requests'] = True
                break
    
    # 检查假紧急性
    fake_urgency_phrases = ['within 24 hours', 'in the next hour', 'immediately', 'right away', 'urgent response needed']
    for phrase in fake_urgency_phrases:
        if phrase in combined_content.lower():
            content_features['contains_fake_urgency'] = True
            break
    
    # 检查HTML结构
    if body_html:
        if '<iframe' in body_html.lower():
            content_features['html_contains_iframe'] = True
        if '<script' in body_html.lower() or 'javascript:' in body_html.lower():
            content_features['html_contains_javascript'] = True
        if '<form' in body_html.lower():
            content_features['html_contains_form'] = True
        if '<embed' in body_html.lower() or '<object' in body_html.lower():
            content_features['html_contains_embed'] = True
    
    # 简单的拼写错误检测（这里使用一个简化的方法，实际应用中可以使用更复杂的拼写检查库）
    # 这里只是一个示例，实际应用中应该使用专门的拼写检查库
    # content_features['contains_spelling_errors'] = detect_spelling_errors(body_text)
    
    return content_features

def extract_link_features(email_data):
    """
    提取链接特征
    :param email_data: 解析后的邮件数据字典
    :return: 链接特征字典
    """
    links = email_data.get('links', [])
    link_features = {
        'total_links': len(links),
        'links': links,  # 保存实际链接列表
        'contains_short_links': False,
        'contains_suspicious_domains': False,
        'contains_mismatched_links': False,
        'links_to_external_domains': 0,
        'has_https_links': False,
        'has_http_links': False
    }
    
    if not links:
        return link_features
    
    # 短链接服务列表
    short_link_services = ['bit.ly', 'tinyurl.com', 'goo.gl', 'ow.ly', 't.co', 'is.gd', 'buff.ly', 'adf.ly']
    
    # 可疑域名列表
    suspicious_domains = ['login-verify.com', 'secure-update.net', 'account-alert.org', 'payment-processing.info', 'banking-verify.com']
    
    # 检查链接特征
    for link in links:
        # 检查是否为短链接
        for service in short_link_services:
            if service in link:
                link_features['contains_short_links'] = True
                break
        
        # 检查是否包含可疑域名
        for domain in suspicious_domains:
            if domain in link:
                link_features['contains_suspicious_domains'] = True
                break
        
        # 增强的可疑域名检测：检查是否包含"verify"、"login"、"security"等关键词，或域名中包含品牌名称但使用了伪装格式
        if 'verify' in link.lower() or 'login' in link.lower() or 'security' in link.lower() or 'secure' in link.lower():
            # 检查是否包含知名品牌但域名看起来不正规
            domain = link.split('//')[-1].split('/')[0] if '//' in link else link.split('/')[0]
            brands_in_link = ['wechat', 'alipay', 'taobao', 'baidu', 'microsoft', 'google', 'apple', 'amazon', 'paypal', 'bank']
            for brand in brands_in_link:
                if brand in link.lower() and not domain.lower().startswith(brand) and not domain.lower().startswith(brand + 'pay'):
                    link_features['contains_suspicious_domains'] = True
                    break
        
        # 直接检查是否包含"-fake"或"fake-"等明显的伪造域名标识
        if '-fake' in link.lower() or 'fake-' in link.lower():
            link_features['contains_suspicious_domains'] = True
            break
        
        # 检查是否使用HTTPS
        if link.startswith('https://'):
            link_features['has_https_links'] = True
        elif link.startswith('http://'):
            link_features['has_http_links'] = True
        
        # 检查是否为外部链接（这里简化处理，实际应用中应该与发件人域名比较）
        link_features['links_to_external_domains'] += 1
    
    # 检查是否包含不匹配的链接（这里简化处理，实际应用中应该比较HTML中的链接文本和实际URL）
    # link_features['contains_mismatched_links'] = check_mismatched_links(email_data.get('body_html', ''))
    
    return link_features

def extract_attachment_features(email_data):
    """
    提取附件特征
    :param email_data: 解析后的邮件数据字典
    :return: 附件特征字典
    """
    attachments = email_data.get('attachments', [])
    attachment_features = {
        'total_attachments': len(attachments),
        'contains_executable_attachments': False,
        'contains_document_attachments': False,
        'contains_archive_attachments': False,
        'contains_image_attachments': False
    }
    
    if not attachments:
        return attachment_features
    
    # 可疑文件类型
    executable_extensions = ['.exe', '.bat', '.cmd', '.com', '.pif', '.scr', '.msi', '.msp', '.js', '.jse', '.vbs', '.vbse', '.wsf', '.wsh', '.ps1', '.psm1']
    document_extensions = ['.doc', '.docx', '.pdf', '.xls', '.xlsx', '.ppt', '.pptx', '.rtf']
    archive_extensions = ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2']
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']
    
    for attachment in attachments:
        # 获取文件扩展名
        _, ext = attachment.rsplit('.', 1) if '.' in attachment else (attachment, '')
        ext = ext.lower()
        
        if ext in executable_extensions:
            attachment_features['contains_executable_attachments'] = True
        elif ext in document_extensions:
            attachment_features['contains_document_attachments'] = True
        elif ext in archive_extensions:
            attachment_features['contains_archive_attachments'] = True
        elif ext in image_extensions:
            attachment_features['contains_image_attachments'] = True
    
    return attachment_features

def extract_llm_generated_features(email_data):
    """
    提取LLM生成特征
    :param email_data: 解析后的邮件数据字典
    :return: LLM生成特征字典
    """
    body_text = email_data.get('body_text', '')
    llm_features = {
        'text_fluidity_score': 0.0,
        'contains_ai_typical_phrases': False,
        'sentence_length_variation': 0.0,
        'vocabulary_diversity': 0.0,
        'contains_perfect_grammar': False,
        'contains_unusual_formality': False
    }
    
    if not body_text:
        return llm_features
    
    # 典型的AI生成短语
    ai_phrases = ['I hope this email finds you well', 'I wanted to reach out regarding', 'As you may be aware', 'Please let me know if you have any questions', 'Thank you for your time and consideration', 'I appreciate your prompt attention to this matter']
    
    # 检查是否包含典型的AI生成短语
    for phrase in ai_phrases:
        if phrase in body_text:
            llm_features['contains_ai_typical_phrases'] = True
            break
    
    # 计算句子长度变化
    sentences = re.split(r'[.!?]+', body_text)
    sentences = [s.strip() for s in sentences if s.strip()]
    if len(sentences) > 1:
        sentence_lengths = [len(safe_word_tokenize(s)) for s in sentences]
        avg_length = sum(sentence_lengths) / len(sentence_lengths)
        variance = sum((l - avg_length) ** 2 for l in sentence_lengths) / len(sentence_lengths)
        llm_features['sentence_length_variation'] = variance
    
    # 计算词汇多样性
    words = safe_word_tokenize(body_text.lower())
    words = [w for w in words if w not in string.punctuation and w not in safe_stopwords()]
    if words:
        unique_words = len(set(words))
        total_words = len(words)
        llm_features['vocabulary_diversity'] = unique_words / total_words
    
    # 简单的文本流畅度评分（这里使用简化方法，实际应用中应该使用专门的NLP模型）
    # llm_features['text_fluidity_score'] = calculate_fluidity_score(body_text)
    
    # 检查是否包含异常的正式用语（这里简化处理）
    formal_words = ['heretofore', 'therein', 'hereinafter', 'nevertheless', 'notwithstanding', 'henceforth', 'whereas', 'thusly']
    formal_word_count = 0
    for word in formal_words:
        if word in body_text.lower():
            formal_word_count += 1
    
    if formal_word_count > 2:
        llm_features['contains_unusual_formality'] = True
    
    return llm_features

def extract_hybrid_features(all_features):
    """
    提取混合攻击特征
    :param all_features: 所有特征的字典
    :return: 混合特征字典
    """
    hybrid_features = {
        'has_traditional_phishing_signs': False,
        'has_llm_generated_signs': False,
        'is_potential_hybrid_attack': False,
        'attack_complexity_score': 0.0
    }
    
    # 检查是否有传统钓鱼攻击特征
    header_feats = all_features.get('header_features', {})
    content_feats = all_features.get('content_features', {})
    link_feats = all_features.get('link_features', {})
    attachment_feats = all_features.get('attachment_features', {})
    llm_feats = all_features.get('llm_generated_features', {})
    
    traditional_signs = [
        header_feats.get('sender_masquerades_famous_brand', False),
        header_feats.get('subject_contains_urgent_words', False),
        header_feats.get('subject_contains_financial_words', False),
        content_feats.get('contains_suspicious_keywords', False),
        content_feats.get('contains_personal_info_requests', False),
        link_feats.get('contains_short_links', False),
        link_feats.get('contains_suspicious_domains', False),
        attachment_feats.get('contains_executable_attachments', False)
    ]
    
    hybrid_features['has_traditional_phishing_signs'] = any(traditional_signs)
    
    # 检查是否有LLM生成特征
    llm_signs = [
        llm_feats.get('contains_ai_typical_phrases', False),
        llm_feats.get('contains_unusual_formality', False),
        llm_feats.get('sentence_length_variation', 0) < 10.0  # 句子长度变化小可能是AI生成特征
    ]
    
    hybrid_features['has_llm_generated_signs'] = any(llm_signs)
    
    # 检查是否为潜在的混合攻击
    if hybrid_features['has_traditional_phishing_signs'] and hybrid_features['has_llm_generated_signs']:
        hybrid_features['is_potential_hybrid_attack'] = True
    
    # 计算攻击复杂度评分（简单的加权求和）
    complexity_score = 0.0
    
    # 传统钓鱼特征权重
    if header_feats.get('sender_masquerades_famous_brand', False):
        complexity_score += 0.2
    if content_feats.get('contains_personal_info_requests', False):
        complexity_score += 0.2
    if link_feats.get('contains_suspicious_domains', False):
        complexity_score += 0.2
    
    # LLM生成特征权重
    if llm_feats.get('contains_ai_typical_phrases', False):
        complexity_score += 0.2
    if llm_feats.get('contains_unusual_formality', False):
        complexity_score += 0.1
    
    # 混合特征权重
    if hybrid_features['is_potential_hybrid_attack']:
        complexity_score += 0.3
    
    hybrid_features['attack_complexity_score'] = min(complexity_score, 1.0)  # 限制最大值为1.0
    
    return hybrid_features

def detect_spelling_errors(text):
    """
    检测文本中的拼写错误（简化实现）
    :param text: 要检查的文本
    :return: 是否包含拼写错误
    """
    # 这里使用一个简化的方法，实际应用中应该使用专门的拼写检查库
    # 例如：pyspellchecker或textblob
    return False

def check_mismatched_links(html_content):
    """
    检查HTML中的链接是否与显示文本不匹配
    :param html_content: HTML内容
    :return: 是否包含不匹配的链接
    """
    # 这里简化处理，实际应用中应该解析HTML并比较链接文本和实际URL
    return False

def calculate_fluidity_score(text):
    """
    计算文本流畅度评分（简化实现）
    :param text: 要检查的文本
    :return: 流畅度评分（0-1之间）
    """
    # 这里使用一个简化的方法，实际应用中应该使用专门的NLP模型
    return 0.5
