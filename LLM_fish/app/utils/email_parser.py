import email
import os
import re
from bs4 import BeautifulSoup
import chardet

def parse_email(filepath):
    """
    解析邮件文件，支持EML、TXT和HTML格式
    :param filepath: 邮件文件路径
    :return: 解析后的邮件数据字典
    """
    email_data = {
        'sender': '',
        'recipients': [],
        'subject': '',
        'date': '',
        'body_text': '',
        'body_html': '',
        'links': [],
        'attachments': [],
        'headers': {},
        'raw_content': ''
    }
    
    # 读取文件内容
    with open(filepath, 'rb') as f:
        raw_content = f.read()
    
    # 检测编码
    encoding_result = chardet.detect(raw_content)
    encoding = encoding_result['encoding'] or 'utf-8'
    
    # 保存原始内容
    email_data['raw_content'] = raw_content.decode(encoding, errors='replace')
    
    # 根据文件扩展名选择解析方式
    ext = os.path.splitext(filepath)[1].lower()
    
    if ext == '.eml':
        # 解析EML格式
        msg = email.message_from_bytes(raw_content)
        email_data = parse_eml(msg, email_data)
    elif ext == '.html':
        # 解析HTML格式（简单处理，假设是邮件的HTML内容）
        email_data['body_html'] = email_data['raw_content']
        email_data['body_text'] = extract_text_from_html(email_data['body_html'])
        email_data['links'] = extract_links(email_data['body_html'])
    else:  # .txt
        # 解析TXT格式（简单处理，假设是邮件的文本内容）
        email_data['body_text'] = email_data['raw_content']
        
        # 尝试从文本中提取发件人信息
        sender_match = re.search(r'From:\s*(.*)', email_data['body_text'], re.IGNORECASE)
        if sender_match:
            email_data['sender'] = sender_match.group(1).strip()
        else:
            # 如果没有明确的From字段，尝试从内容中推断
            email_data['sender'] = email_data['raw_content'].split('\n')[0].strip() if email_data['raw_content'] else ''
        
        # 检查是否包含HTML内容
        if '<html>' in email_data['body_text'].lower() or '<body>' in email_data['body_text'].lower():
            email_data['body_html'] = email_data['body_text']
            email_data['body_text'] = extract_text_from_html(email_data['body_html'])
        
        # 提取链接 - 同时从文本和HTML中提取
        email_data['links'] = []
        if email_data['body_html']:
            email_data['links'].extend(extract_links(email_data['body_html']))
        if email_data['body_text']:
            email_data['links'].extend(extract_links(email_data['body_text']))
        
        # 去重链接
        email_data['links'] = list(set(email_data['links']))
    
    return email_data

def parse_eml(msg, email_data):
    """
    解析EML格式的邮件
    :param msg: email.message.Message对象
    :param email_data: 邮件数据字典
    :return: 更新后的邮件数据字典
    """
    # 解析基本头部信息
    email_data['subject'] = decode_header(msg['Subject'])
    email_data['sender'] = decode_header(msg['From'])
    email_data['date'] = decode_header(msg['Date'])
    
    # 解析收件人
    if msg['To']:
        email_data['recipients'] = [decode_header(recipient.strip()) for recipient in msg['To'].split(',')]
    
    # 解析其他头部信息
    for header_name, header_value in msg.items():
        if header_name not in ['From', 'To', 'Subject', 'Date']:
            email_data['headers'][header_name] = decode_header(header_value)
    
    # 解析邮件体和附件
    parse_eml_parts(msg, email_data)
    
    return email_data

def parse_eml_parts(msg, email_data):
    """
    解析邮件的各个部分
    :param msg: email.message.Message对象
    :param email_data: 邮件数据字典
    """
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get('Content-Disposition'))
            
            try:
                # 获取邮件内容
                body = part.get_payload(decode=True)
                if body:
                    # 检测编码
                    encoding_result = chardet.detect(body)
                    encoding = encoding_result['encoding'] or 'utf-8'
                    body = body.decode(encoding, errors='replace')
                    
                    # 根据内容类型处理
                    if content_type == 'text/plain' and 'attachment' not in content_disposition:
                        email_data['body_text'] += body
                    elif content_type == 'text/html' and 'attachment' not in content_disposition:
                        email_data['body_html'] += body
            except Exception as e:
                print(f"解析邮件部分时出错: {e}")
            
            # 处理附件
            if 'attachment' in content_disposition:
                filename = part.get_filename()
                if filename:
                    email_data['attachments'].append(decode_header(filename))
    else:
        # 单部分邮件
        content_type = msg.get_content_type()
        try:
            body = msg.get_payload(decode=True)
            if body:
                encoding_result = chardet.detect(body)
                encoding = encoding_result['encoding'] or 'utf-8'
                body = body.decode(encoding, errors='replace')
                
                if content_type == 'text/plain':
                    email_data['body_text'] = body
                elif content_type == 'text/html':
                    email_data['body_html'] = body
                    email_data['body_text'] = extract_text_from_html(body)
        except Exception as e:
            print(f"解析单部分邮件时出错: {e}")
    
    # 提取链接
    if email_data['body_html']:
        email_data['links'].extend(extract_links(email_data['body_html']))
    if email_data['body_text']:
        email_data['links'].extend(extract_links(email_data['body_text']))
    
    # 去重链接
    email_data['links'] = list(set(email_data['links']))

def decode_header(header):
    """
    解码邮件头部信息
    :param header: 需要解码的头部字符串
    :return: 解码后的字符串
    """
    if not header:
        return ''
    
    try:
        if isinstance(header, str):
            return header
        elif hasattr(email.header, 'decode_header'):
            decoded_parts = email.header.decode_header(header)
            decoded_str = ''
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    decoded_str += part.decode(encoding or 'utf-8', errors='replace')
                else:
                    decoded_str += part
            return decoded_str
        else:
            return str(header)
    except Exception as e:
        print(f"解码头部时出错: {e}")
        return str(header)

def extract_text_from_html(html_content):
    """
    从HTML内容中提取纯文本
    :param html_content: HTML内容
    :return: 提取的纯文本
    """
    if not html_content:
        return ''
    
    try:
        soup = BeautifulSoup(html_content, 'html.parser')
        return soup.get_text(separator=' ', strip=True)
    except Exception as e:
        print(f"从HTML提取文本时出错: {e}")
        return html_content

def extract_links(content):
    """
    从内容中提取链接
    :param content: 邮件内容（文本或HTML）
    :return: 提取的链接列表
    """
    links = []
    if not content:
        return links
    
    # 先使用BeautifulSoup解析HTML内容中的链接
    try:
        soup = BeautifulSoup(content, 'html.parser')
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href'].strip()
            if href and href not in links:
                links.append(href)
    except Exception as e:
        print(f"使用BeautifulSoup解析链接时出错: {e}")
    
    # 然后使用正则表达式提取文本中的链接
    # 匹配URL的正则表达式（改进版，支持更多URL格式）
    url_pattern = re.compile(r'https?://[\w\-\.]+(?:\.[a-zA-Z]{2,})+(?:/[\w\-\./?%&=\-_\~\+\!\*\'\(\)\,]*)*', re.IGNORECASE)
    
    # 查找所有匹配的URL
    matches = url_pattern.findall(content)
    for match in matches:
        if match not in links:
            links.append(match)
    
    # 额外查找可能的URL格式（如不带http://前缀的）
    alt_url_pattern = re.compile(r'[a-zA-Z0-9\-\.]+\.(?:com|org|net|edu|gov|mil|int|biz|info|name|pro|museum|coop|aero|xyz|cn|io|app)(?:/[\w\-\./?%&=\-_\~\+\!\*\'\(\)\,]*)*', re.IGNORECASE)
    alt_matches = alt_url_pattern.findall(content)
    
    # 过滤掉已存在的链接和明显不是URL的匹配
    for match in alt_matches:
        if match not in links and not match.startswith('http'):
            # 简单验证是否是有效的URL部分
            if len(match) > 5 and '.' in match:
                links.append(match)
    
    return links
