import time
import requests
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


def req_rerank(query: str, docs: list[str], limit: int):
    """调用rerank模型接口"""
    url = "http://127.0.0.1:8777/v1/rerank"
    response = requests.post(url,
                             json={
                                 "query": query,
                                 "documents": docs,
                                 "top_n": limit
                             })
    if response.status_code == 200:
        data = response.json()
        v = data["results"]
        print(f"获取成功，相关性评分：{v}")
        return [docs[i['index']] for i in v]
    else:
        print(f"请求失败：{response.text}")


contents = [
    "你好，我叫张三，住在北京", "我喜欢编程和阅读", "我不喜欢下雨天", "今天天气晴，气温20度",
    'RAG 的核心思想是把"信息检索"和"语言生成"两个环节结合起来，形成一条完整的问答链路。'
]

initial_k = 4
final_k = 2

question = '今天天气怎样？'
# 用向量相似度快速召回一批候选文本（速度快，精度一般）
results = select_by_relevance([{
    'content': i
} for i in contents], question, initial_k)
print(f'相关性筛选:{results}')

# 交叉编码器会同时编码问题和文档，能更精确地判断两者的相关性
reranked = req_rerank(question, [item['content'] for item in results], final_k)
print(f'重排序筛选:{reranked}')
context = "\n".join([item for item in reranked])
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
