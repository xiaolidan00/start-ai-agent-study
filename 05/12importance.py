import time


def evaluate_importance(memory):
    """评估记忆的重要性"""
    content = memory["content"]
    metadata = memory.get("metadata", {})

    # 基于规则的重要性评估
    importance_score = 0.0

    # 1. 基于类型
    memory_type = metadata.get("type", "")
    if memory_type == "personal_info":  # 个人信息
        importance_score += 0.8
    elif memory_type == "preference":  # 偏好设置
        importance_score += 0.7
    elif memory_type == "fact":  # 事实
        importance_score += 0.5
    elif memory_type == "conversation":  # 对话
        importance_score += 0.3

    # 2. 基于长度（适中的长度可能更重要）
    content_length = len(content)
    if 50 <= content_length <= 500:
        importance_score += 0.2
    elif content_length > 500:
        importance_score += 0.1

    # 3. 基于时间衰减（越新的记忆越重要）
    timestamp = metadata.get("timestamp", 0)
    if timestamp > 0:
        age_days = (time.time() - timestamp) / (24 * 3600)
        recency_score = max(0, 1 - age_days / 30)  # 30天内线性衰减
        importance_score += recency_score * 0.5

    # 4. 基于显式重要性标记
    explicit_importance = metadata.get("importance", 0.5)
    importance_score += explicit_importance * 0.5

    return min(importance_score, 1.0)  # 归一化到0-1


print(
    evaluate_importance({
        'content': "我叫小明，今年30岁，是一名Python开发",
        'metadata': {
            'type': 'conversation',
            'timestamp': time.time() - 3600,
            'importance': 0
        }
    }))
