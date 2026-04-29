from app.utils.email_parser import parse_email, extract_links

# 解析钓鱼邮件
email_data = parse_email('phishing_example.txt')

# 直接测试链接提取函数
with open('phishing_example.txt', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 直接测试链接提取 ===")
direct_links = extract_links(content)
print("直接提取的链接:", direct_links)

# 打印所有解析的邮件数据
print("\n=== 邮件解析结果 ===")
print("发件人:", email_data.get('sender', '未找到'))
print("收件人:", email_data.get('to', '未找到'))
print("主题:", email_data.get('subject', '未找到'))
print("正文文本:", email_data.get('body_text', '')[:100] + '...')
print("是否包含HTML:", '是' if email_data.get('body_html', '') else '否')
print("提取的链接数量:", len(email_data.get('links', [])))
print("提取的链接:", email_data.get('links', []))
