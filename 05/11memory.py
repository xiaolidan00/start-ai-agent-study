import time
from openai import OpenAI
from sklearn.metrics.pairwise import cosine_similarity
"""
pip install scikit-learn
"""
# LLM
client = OpenAI(api_key="no-key",
                base_url="http://127.0.0.1:8765/v1",
                timeout=900)
embedding_model = OpenAI(
    api_key="no-key",
    base_url="http://127.0.0.1:8766/v1",
)
# 记忆
messages: list[dict] = []

MAX_TOKEN = 1024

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


def select_history(history, current_query, max_context_length=3000):
    """智能选择历史对话"""

    selected = []
    current_length = 0

    # 策略1：总是包含最近的一轮对话
    if history:
        recent = history[-1]
        recent_length = len(recent)
        if recent_length <= max_context_length:
            selected.append(recent)
            current_length += recent_length

    # 策略2：基于相关性的选择
    if len(history) > 1:
        relevant = select_by_relevance(history[:-1], current_query, 3)
        for item in relevant:
            item_length = len(item)
            if current_length + item_length <= max_context_length:
                selected.append(item)
                current_length += item_length

    # # 策略3：如果还有空间，按时间顺序添加
    # remaining_space = max_context_length - current_length
    # if remaining_space > 100:  # 至少100token的空间
    #     for item in history:
    #         if item not in selected:
    #             item_length = len(item)
    #             if item_length <= remaining_space:
    #                 selected.append(item)
    #                 remaining_space -= item_length

    # 按时间顺序排序
    selected.sort(key=lambda x: x["timestamp"])
    return selected


# 循环
def start_agent(s: str):
    global messages
    msgList = [{
        "role": "system",
        "content": "你是AI助手，尽量用中文回答问题",
        "timestamp": time.time(),
    }]
    selected = select_history(messages, s, MAX_TOKEN)
    msgList.extend(selected)
    print(f"selectedLen={len(selected)},all={len(messages)}")
    messages.append({"role": "user", "content": s, "timestamp": time.time()})
    msgList.append({"role": "user", "content": s, "timestamp": time.time()})

    response = None
    try:
        response = client.chat.completions.create(model="qwen",
                                                  messages=msgList,
                                                  stream=False,
                                                  timeout=900)
        if response:
            for msg in response.choices:
                result = msg.message
                # 助手回答加入到历史消息中
                messages.append({
                    "role": "assistant",
                    "content": result.content,
                    "timestamp": time.time(),
                })
                # 输出助手的回复
                print(result.content)
    except Exception as e:
        print(e)
        # 报错降级处理
        response = client.responses.create(
            model="qwen",
            instructions="你是AI助手，尽量用中文回答问题",
            input=s,
        )
        messages.append({
            "role": "assistant",
            "content": response.output_text,
            "timestamp": time.time(),
        })
        print(response.output_text)

    print("\n---------")


# 循环
while True:
    s = input("请输入你的任务：")
    if s == "C":
        break

    start_agent(s)
"""
你是什么模型
我叫小明，今年30岁，是一名python开发
我是什么职业
什么是LLM
什么是AI Agent
python的特点是什么
我叫什么名字
"""
