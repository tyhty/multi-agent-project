# 应用程序的路由定义
from flask import render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import os
from app import app
from app.utils.email_parser import parse_email
from app.utils.feature_extractor import extract_features
from app.models.phishing_detector import detect_phishing

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_email():
    if 'email' not in request.files:
        flash('没有文件部分')
        return redirect(url_for('index'))
    
    file = request.files['email']
    
    if file.filename == '':
        flash('没有选择文件')
        return redirect(url_for('index'))
    
    if file and '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # 解析邮件
        email_data = parse_email(filepath)
        
        # 提取特征
        features = extract_features(email_data)
        
        # 检测恶意
        result = detect_phishing(email_data, features)
        
        return render_template('result.html', result=result, email_data=email_data, features=features)
    else:
        flash('不支持的文件类型')
        return redirect(url_for('index'))
