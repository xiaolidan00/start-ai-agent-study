import chromadb
from sentence_transformers import SentenceTransformer
import uuid
import time

"""
pip install chromadb
https://docs.chroma.org.cn/docs/overview/getting-started
"""

client = chromadb.PersistentClient(path="workspace/memory_db")
# 创建集合
collection = client.get_or_create_collection(
    name="agent_memories", metadata={"description": "AI Agent 的长期记忆"}
)
embedding_model = SentenceTransformer("bge-large-zh-v1.5")


def add_memory(content: str):
    embedding = embedding_model.encode(content).tolist()
    memory_id = str(uuid.uuid4())
    # 添加数据
    collection.add(
        embeddings=[embedding],
        documents=[content],
        metadatas=[
            {
                "timestamp": time.time(),
                "importance": 0.5,
                "content_length": len(content),
            }
        ],
        ids=[memory_id],
    )


add_memory("AI Agent开发入门学习笔记")
add_memory("Hello World")
add_memory("长期记忆就像是 Agent 的档案室，存储重要的、需要长期保留的信息。")

# 查询数据
query = "Hello"
query_embedding = embedding_model.encode(query).tolist()
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=2,
    include=["documents", "metadatas", "distances"],
)
print(results)

min_similarity = 0.3
memories = []
if results["documents"]:
    for i in range(len(results["documents"][0])):
        similarity = 1 - results["distances"][0][i]  # 转换距离为相似度

        if similarity >= min_similarity:
            memory = {
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "similarity": similarity,
                "id": results["ids"][0][i],
            }
            memories.append(memory)

# 按相似度排序
memories.sort(key=lambda x: x["similarity"], reverse=True)
print(memories)

client.delete_collection(name="agent_memories")
