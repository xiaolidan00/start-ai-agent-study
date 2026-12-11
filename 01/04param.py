from openai import OpenAI

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")
'''
| 参数 | 类型 | 说明 |
|---|---|---|
| `temperature` | `float` | 控制输出随机性。值越低越稳定、确定；值越高越发散、随机。 |
| `max_tokens` | `int` | 限制模型生成回复的最大 token 数。 |
| `top_p` | `float` | 核采样参数，也是一种控制随机性的方式。通常和 `temperature` 二选一调整。 |
| `stream` | `bool` | 是否启用流式输出。设为 `True` 时，结果会分块返回。 |
| `stop` | `str` 或 `list[str]` | 指定停止生成的标记。模型生成到这些内容时会停止。 |
| `frequency_penalty` | `float` | 降低重复内容的概率。 |
| `presence_penalty` | `float` | 鼓励模型引入新话题或新内容。 |
| `response_format` | `dict` | 控制输出格式，例如要求模型返回 JSON。 |
| `seed` | `int` | 随机种子，用于尝试获得更可复现的输出。 |
| `tools` | `list` | 定义模型可以调用的工具或函数。 |
| `tool_choice` | `str` 或 `dict` | 指定模型如何选择或是否调用工具。 |
'''

messages = [
    {
        "role": "system",
        "content": "你是AI助手"
    },
]


def sendMsg(userMsg: str):
    # 用户发起问题加入到消息中
    messages.append({"role": "user", "content": userMsg})
    print("\n---------")
    # 调用大模型接口
    response = client.chat.completions.create(
        model="qwen",
        messages=messages,
        stream=False,  # stream=False 非流式（一次性返回）、stream=True 流式（实时返回）
        max_tokens=4096,  # 需要控制输出长度
        temperature=0.8  # 控制输出随机性
    )
    result = response.choices[0].message.content
    # 助手回答加入到历史消息中
    messages.append({"role": "assistant", "content": result})
    # 输出助手的回复
    print(result)
    print("\n---------")


# 循环
while True:
    s = input('请输入你的问题：')
    if s == 'C':
        break
    sendMsg(s)
