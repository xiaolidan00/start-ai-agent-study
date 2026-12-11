from openai import OpenAI

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

messages = [
    {
        "role": "system",
        "content": "你是一个AI助手"
    },
    {
        "role": "user",
        "content": "什么是LLM"
    },
]
# 调用大模型接口
response = client.chat.completions.create(
    model="qwen",
    messages=messages,
    stream=False  # stream=False 非流式（一次性返回）、stream=True 流式（实时返回）
)

# 输出助手的回复
print(response.choices[0].message.content)
print("\n---------")
# token使用情况
# print(response.usage.completion_tokens)
# print(response.usage.prompt_tokens)
print(response.usage.total_tokens)
