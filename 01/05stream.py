from openai import OpenAI

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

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
    stream = client.chat.completions.create(
        model="qwen",
        messages=messages,
        stream=True  # stream=True 流式（实时返回）
    )
    # 流式输出
    result = ""
    for chunk in stream:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            result += content
            print(content, end="", flush=True)
    # 助手回答加入到历史消息中
    messages.append({"role": "assistant", "content": result})
    # 输出助手的回复
    print("\n---------")


# 循环
while True:
    s = input('请输入你的问题：')
    if s == 'C':
        break
    sendMsg(s)
