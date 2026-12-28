import requests
"""llama serve -m ./models/bge-reranker-large-q4_k_m.gguf --port 8777 --reranking"""


def req_rerank(query: str, docs: list[str]):
    """调用rerank模型接口"""
    url = "http://127.0.0.1:8777/v1/rerank"
    response = requests.post(url,
                             json={
                                 "query": query,
                                 "documents": docs,
                                 "top_n": 2
                             })
    if response.status_code == 200:
        data = response.json()
        v = data["results"]
        print(f"获取成功，相关性评分：{v}")
        return v
    else:
        print(f"请求失败：{response.text}")


contents = [
    "你好，我叫张三，住在北京", "我喜欢编程和阅读", "我不喜欢早起", "今天天气晴，气温20度",
    'RAG 的核心思想是把"信息检索"和"语言生成"两个环节结合起来，形成一条完整的问答链路。'
]

req_rerank('今天天气怎样？', contents)
