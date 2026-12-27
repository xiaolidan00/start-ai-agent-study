import tiktoken


def get_encoding(model: str = "gpt-5"):
    try:
        return tiktoken.encoding_for_model(model)
    except KeyError:
        return tiktoken.get_encoding("o200k_base")  # 新模型兜底


def count_tokens(text: str, model: str = "gpt-5") -> int:
    return len(get_encoding(model).encode(text))


print(count_tokens("用 tiktoken 估算 token 消耗"))


def is_chinese(text):
    """判断文本是否主要为中文"""
    chinese_chars = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
    return chinese_chars / max(len(text), 1) > 0.3


def count_token_num(text: str):
    """粗略估计文本的token数量（实际应用中应使用准确的tokenizer）"""
    # 简单估算：英文约0.75单词/token，中文约1-2字符/token
    if is_chinese(text):
        return len(text) // 2  # 中文每2字符约1个token
    else:
        words = len(text)
        return int(words * 1.3)  # 英文每单词约1.3个token


print(count_token_num("你好，我叫小明！Hello World"))
