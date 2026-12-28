from sklearn.cluster import KMeans
import numpy as np
from openai import OpenAI
import time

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


def summarize_cluster(cluster_memories):
    """总结一个聚类的记忆"""

    if len(cluster_memories) == 1:
        # 只有一个记忆，直接返回
        return cluster_memories[0]

    # 合并所有记忆内容
    all_content = "\n".join([m["content"] for m in cluster_memories])

    # 使用LLM生成总结（这里简化实现）
    # 实际应调用LLM生成高质量的总结
    summary_content = f"相关主题的{len(cluster_memories)}条记忆摘要：{all_content[:500]}..."

    # 合并元数据
    merged_metadata = {
        "type": "cluster_summary",
        "original_count": len(cluster_memories),
        "compressed": True,
        "timestamp": time.time()
    }

    return {"content": summary_content, "metadata": merged_metadata}


def compress_by_clustering(memories, n_clusters=None):
    """通过聚类压缩记忆"""

    if len(memories) <= 3:
        return memories  # 记忆太少，不需要聚类

    # 确定聚类数量
    if n_clusters is None:
        n_clusters = min(3, len(memories) // 2)

    # 获取所有记忆的embedding
    embeddings = []
    for memory in memories:
        embedding = get_embedding_code(memory["content"])
        embeddings.append(embedding)

    embeddings = np.array(embeddings)

    # 执行K-means聚类
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(embeddings)

    # 对每个聚类进行总结
    compressed_memories = []
    for cluster_id in range(n_clusters):
        # 获取该聚类的所有记忆
        cluster_memories = [
            memories[i] for i in range(len(memories))
            if labels[i] == cluster_id
        ]

        if cluster_memories:
            # 总结该聚类的记忆
            summary = summarize_cluster(cluster_memories)
            compressed_memories.append(summary)

    return compressed_memories


conversations = [
    "你好，我叫张三，住在北京", "我喜欢编程和阅读", "我不喜欢早起", "今天天气怎么样？", "我的编程偏好是什么？"
]

print(compress_by_clustering([{'content': i} for i in conversations]))
