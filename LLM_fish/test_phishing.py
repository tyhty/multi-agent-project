import os
import sys
import json

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app.utils.email_parser import parse_email
from app.utils.feature_extractor import extract_features
from app.models.phishing_detector import detect_phishing

# 测试用例1: 使用test_email.txt进行测试
def test_with_sample_email():
    print("=== 测试1: 使用示例钓鱼邮件进行测试 ===")
    try:
        # 解析邮件
        print("1. 解析邮件...")
        email_data = parse_email('test_email.txt')
        print("   ✓ 邮件解析成功")
        
        # 提取特征
        print("2. 提取特征...")
        features = extract_features(email_data)
        print("   ✓ 特征提取成功")
        
        # 检测钓鱼邮件
        print("3. 检测钓鱼邮件...")
        result = detect_phishing(email_data, features)
        print("   ✓ 钓鱼邮件检测完成")
        
        # 打印结果
        print("\n=== 检测结果 ===")
        print(f"是否为钓鱼邮件: {'是' if result['is_phishing'] else '否'}")
        print(f"钓鱼类型: {result['phishing_type']}")
        print(f"置信度: {result['confidence_score']:.2f}")
        print(f"关键恶意特征: {', '.join(result['key_malicious_features'])}")
        print("\n详细分析:")
        print(result['analysis'])
        
        return True
        
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

# 测试用例2: 测试空邮件处理
def test_empty_email():
    print("\n=== 测试2: 测试空邮件处理 ===")
    try:
        # 创建一个空文件
        with open('test_empty.txt', 'w') as f:
            f.write('')
        
        email_data = parse_email('test_empty.txt')
        features = extract_features(email_data)
        result = detect_phishing(email_data, features)
        
        # 清理临时文件
        import os
        os.remove('test_empty.txt')
        
        print("   ✓ 空邮件处理成功")
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始运行钓鱼邮件检测系统测试...")
    
    # 运行测试用例
    test1_result = test_with_sample_email()
    test2_result = test_empty_email()
    
    # 汇总测试结果
    print("\n=== 测试总结 ===")
    print(f"测试1 (示例钓鱼邮件): {'通过' if test1_result else '失败'}")
    print(f"测试2 (空邮件处理): {'通过' if test2_result else '失败'}")
    
    if test1_result and test2_result:
        print("\n🎉 所有测试通过！")
        sys.exit(0)
    else:
        print("\n❌ 部分测试失败！")
        sys.exit(1)