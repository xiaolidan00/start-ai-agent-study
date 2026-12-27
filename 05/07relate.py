from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

embedding_model = SentenceTransformer("bge-large-zh-v1.5")
history = ["Hello World", "我叫小明，今年30岁", "什么是LLM", "学习Python,有什么建议吗"]
current_query = "小明"
# 计算当前查询的向量
query_embedding = embedding_model.encode(current_query)

scored_items = []
max_items = 2

for item in history:
    # 将历史对话内容转换为向量
    content_embedding = embedding_model.encode(item)

    # 计算余弦相似度
    similarity = cosine_similarity([query_embedding], [content_embedding])[0][0]

    scored_items.append((similarity, item))

    # 按相似度排序，选择最相关的
scored_items.sort(key=lambda x: x[0], reverse=True)
print([item for similarity, item in scored_items[:max_items]])
