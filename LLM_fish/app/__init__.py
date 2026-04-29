# app包的初始化文件
from flask import Flask
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# 导入路由和模型
from app import routes
