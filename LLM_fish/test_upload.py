#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件上传功能
"""

import requests

def test_file_upload():
    """测试文件上传功能"""
    url = 'http://127.0.0.1:5000/upload'
    
    # 准备要上传的文件
    files = {
        'email': open('phishing_example.txt', 'rb')
    }
    
    print(f"正在上传文件到 {url}...")
    
    try:
        response = requests.post(url, files=files)
        response.raise_for_status()
        
        print(f"上传成功，状态码: {response.status_code}")
        print("\n响应内容:")
        print(response.text[:1000] + "...")  # 只显示前1000个字符
        
        return response
    except requests.exceptions.RequestException as e:
        print(f"上传失败: {e}")
        return None

if __name__ == "__main__":
    test_file_upload()