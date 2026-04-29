import nltk

# 下载必要的NLTK数据
print("正在下载NLTK数据...")
nltk.download('punkt')
nltk.download('stopwords')

# 测试分词功能
print("\n测试分词功能:")
from nltk.tokenize import word_tokenize
test_text = "This is a test sentence for NLTK tokenization."
tokens = word_tokenize(test_text)
print(f"分词结果: {tokens}")

# 测试停用词功能
print("\n测试停用词功能:")
from nltk.corpus import stopwords
stop_words = set(stopwords.words('english'))
filtered_tokens = [w for w in tokens if not w in stop_words]
print(f"去除停用词后: {filtered_tokens}")

print("\nNLTK测试完成!")
