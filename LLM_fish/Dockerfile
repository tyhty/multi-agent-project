# 使用Python 3.8作为基础镜像
FROM python:3.8-slim

# 设置工作目录
WORKDIR /app

# 更新包列表并安装必要的系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制requirements.txt并安装项目依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目的所有文件到工作目录
COPY . .

# 设置环境变量
ENV FLASK_APP=app
ENV FLASK_ENV=production
ENV PORT=5000

# 创建uploads目录
RUN mkdir -p uploads

# 暴露端口
EXPOSE $PORT

# 设置启动命令
CMD ["python", "run.py"]