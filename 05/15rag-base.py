import time
from openai import OpenAI
from sklearn.metrics.pairwise import cosine_similarity

embedding_model = OpenAI(
    api_key="no-key",
    base_url="http://127.0.0.1:8766/v1",
)
embedding_map: dict[str, list[float]] = {}


def get_embedding_code(s: str):
    global embedding_map
    try:
        t = embedding_map.get(s)
        if t:
            return t
    except Exception as e:
        print(e)

    if embedding_model:
        response = embedding_model.embeddings.create(model="bge-large-zh-v1.5",
                                                     input=s)
        v = response.data[0].embedding
        embedding_map[s] = v
        return v
    else:
        print("no embedding_model")


def select_by_relevance(history, current_query, max_items):
    """基于相关性选择"""
    # 简化实现，实际应使用向量相似度
    # 计算当前查询的向量
    query_embedding = get_embedding_code(current_query)
    scored_items = []

    for item in history:
        # 将历史对话内容转换为向量
        content_embedding = get_embedding_code(item["content"])

        # 计算余弦相似度
        similarity = cosine_similarity([query_embedding],
                                       [content_embedding])[0][0]

        scored_items.append((similarity, item))

        # 按相似度排序，选择最相关的
    scored_items.sort(key=lambda x: x[0], reverse=True)
    return [item for similarity, item in scored_items[:max_items]]


contents = [
    "你好，我叫张三，住在北京", "我喜欢编程和阅读", "我不喜欢早起", "今天天气晴，气温20度",
    'RAG 的核心思想是把"信息检索"和"语言生成"两个环节结合起来，形成一条完整的问答链路。'
]

question = '今天天气怎样？'
results = select_by_relevance([{'content': i} for i in contents], question, 2)

context = "\n".join([item['content'] for item in results])
prompt = f"基于以下内容回答问题：\n{context}\n\n问题：{question}"

client = OpenAI(api_key="no-key",
                base_url="http://127.0.0.1:8765/v1",
                timeout=900)
# 调用大模型接口
response = client.responses.create(model='qwen',
                                   instructions="你是AI助手，请用50字以内简要回答问题",
                                   input=prompt)

# 输出助手的回复
print(response.output_text)
