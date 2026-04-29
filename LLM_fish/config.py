import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    # Flask 配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key'
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
    ALLOWED_EXTENSIONS = {'eml', 'txt', 'html'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # 模型配置
    ZHIPU_API_KEY = os.environ.get('ZHIPU_API_KEY')
    MODEL_NAME = 'glm-4'  # 智谱的模型名称，可根据需要更换为其他模型
    API_BASE_URL = 'https://open.bigmodel.cn/api/paas/v4/'  # 智谱API的基础URL
    
    # 特征提取配置
    FEATURES_TO_EXTRACT = [
        'sender_info', 'recipient_info', 'subject', 'body_text',
        'links', 'attachments', 'headers', 'html_structure'
    ]
    
    # 检测阈值
    PHISHING_THRESHOLD = 0.7

# 创建上传目录（如果不存在）
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
