# 🔍 钓鱼邮件检测系统

基于大模型的智能钓鱼邮件检测工具，支持传统钓鱼攻击、LLM生成攻击和混合攻击链的检测。

## 🎯 功能特点

- **多类型检测**：支持传统钓鱼攻击、LLM生成攻击和混合攻击链的检测
- **特征提取**：自动提取邮件头部、内容和链接特征
- **智能分析**：基于大模型和机器学习算法进行综合分析
- **可视化展示**：直观展示检测结果和提取的特征
- **文件支持**：支持 `.eml`, `.txt`, `.html` 等多种邮件格式
- **Docker支持**：提供Docker容器化部署方案，一键运行

## 🛠️ 技术栈

- **后端框架**：Flask 2.0+
- **编程语言**：Python 3.8+
- **依赖库**：
  - email-parser：邮件解析
  - feature-extractor：特征提取
  - phishing-detector：钓鱼邮件检测
  - flask：Web框架
  - python-dotenv：环境变量管理

## 📦 安装指南

### 方式一：直接安装

1. **克隆项目**
   ```bash
   git clone <项目地址>
   cd LLM_fish
   ```

2. **创建虚拟环境（可选但推荐）**
   ```bash
   # 使用Python内置虚拟环境
   python -m venv venv
   
   # 激活虚拟环境
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **配置环境变量（可选）**
   ```bash
   cp .env.example .env
   # 编辑.env文件，根据需要调整配置
   ```

5. **启动应用**
   ```bash
   python run.py
   ```

6. **访问应用**
   打开浏览器访问：`http://127.0.0.1:5000`

### 方式二：Docker安装

1. **确保Docker已安装**
   - 检查Docker版本：`docker --version`
   - 检查Docker Compose版本：`docker-compose --version`

2. **构建Docker镜像**
   ```bash
   docker build -t llm-fish-detector .
   ```

3. **运行Docker容器**
   ```bash
   docker run -d -p 5000:5000 --name llm-fish-container llm-fish-detector
   ```

4. **访问应用**
   打开浏览器访问：`http://127.0.0.1:5000`

### 方式三：Docker Compose安装（推荐）

1. **创建docker-compose.yml文件**
   ```yaml
   version: '3.8'
   
   services:
     llm-fish:
       build: .
       ports:
         - "5000:5000"
       volumes:
         - ./uploads:/app/uploads
       env_file:
         - .env
       restart: unless-stopped
   ```

2. **启动服务**
   ```bash
   docker-compose up -d
   ```

3. **访问应用**
   打开浏览器访问：`http://127.0.0.1:5000`

## 🚀 使用说明

1. **上传邮件文件**
   - 点击或拖拽文件到上传区域
   - 支持的文件格式：`.eml`, `.txt`, `.html`
   - 可以使用项目中的 `phishing_example.txt` 文件进行测试

2. **查看检测结果**
   - 上传后，系统会自动解析邮件、提取特征并显示检测结果
   - 检测结果包含：
     - 检测状态（正常/可疑/恶意）
     - 置信度评分
     - 详细的特征分析
     - 防护建议

3. **特征展示**
   - 页面会展示系统提取的所有特征，包括：
     - 邮件头部特征
     - 邮件内容特征
     - 链接特征
     - 混合特征

## 📁 项目结构

```
LLM_fish/
├── app/                     # 应用主目录
│   ├── __init__.py          # Flask应用初始化
│   ├── routes.py            # 路由定义
│   ├── models/              # 模型目录
│   │   └── phishing_detector.py  # 钓鱼邮件检测模型
│   ├── utils/               # 工具目录
│   │   ├── email_parser.py  # 邮件解析工具
│   │   └── feature_extractor.py  # 特征提取工具
│   ├── static/              # 静态文件目录
│   └── templates/           # 模板目录
│       ├── index.html       # 上传页面
│       └── result.html      # 结果展示页面
├── uploads/                 # 上传文件目录
├── .env                     # 环境变量文件
├── .env.example             # 环境变量示例文件
├── Dockerfile               # Docker配置文件
├── docker-compose.yml       # Docker Compose配置文件
├── requirements.txt         # 依赖列表
├── run.py                   # 应用启动文件
├── README.md                # 项目说明文档
└── test_*.py                # 测试脚本
```

## 🧪 开发和测试

### 运行测试
```bash
# 运行所有测试
python -m pytest

# 运行特定测试
python test_email_parser.py
python test_features.py
python test_phishing.py
python comprehensive_test.py
```

### 开发模式
```bash
# 设置开发环境
export FLASK_ENV=development

# 启动开发服务器
flask run
```

**网安技术与工程-唐艺桁-2025226245093**