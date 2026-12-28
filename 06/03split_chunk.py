"""
切分策略的常见选择：

固定长度切分：实现简单、结果稳定，适合快速基线。
递归字符切分：优先按段落、句子、空格等边界切分，适合一般文档。
语义切分：计算相邻句子的语义相似度，在主题发生明显变化的位置断开；效果取决于 Embedding 模型和阈值，需要实测。
"""


def split_text(text: str, size: int = 800, overlap: int = 120) -> list[str]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("要求 size > 0 且 0 <= overlap < size")

    text = text.strip()
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + size, len(text))

        if end < len(text):
            # 优先在自然边界切分，避免切断句子
            for separator in ("\n\n", "\n", "。", ". ", " "):
                boundary = text.rfind(separator, start + size // 2, end)
                if boundary > start:
                    end = boundary + len(separator)
                    break

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break
        start = max(start + 1, end - overlap)

    return chunks
