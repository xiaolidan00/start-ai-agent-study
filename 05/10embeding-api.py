from openai import OpenAI
import requests

"""
llama serve -m ./models/bge-large-zh-v1.5-q4_k_m.gguf --port 8766 --embedding
"""

current_query = "Hello aaa"


def query_embedding(s: str):
    embedding_model = OpenAI(
        api_key="no-key",
        base_url="http://127.0.0.1:8766/v1",
    )

    response = embedding_model.embeddings.create(model="bge-large-zh-v1.5", input=s)
    v = response.data[0].embedding
    print(len(v))
    return v


query_embedding(current_query)


def req_embedding(s: str):
    url = "http://127.0.0.1:8766/embedding"
    response = requests.post(url, json={"content": s})
    if response.status_code == 200:
        data = response.json()
        v = data[0]["embedding"][0]
        print(f"获取成功，向量维度：{len(v)}")
        return v
    else:
        print(f"请求失败：{response.text}")


req_embedding(current_query)
