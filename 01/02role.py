from openai import OpenAI

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")
'''
"system"：设置模型角色、行为规则或系统指令。
"user"：用户输入。
"assistant"：模型之前的回复，可用于保存对话历史。
"tool"：工具调用结果，具体取决于是否使用工具调用功能。
'''
messages = [
    {
        "role": "system",
        "content": "你是AI助手，请用50字以内简要回答问题"
    },
    {
        "role": "user",
        "content": "你是什么模型"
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
