from openai import OpenAI
import json

client = OpenAI(api_key="no-key", base_url="http://127.0.0.1:8765/v1")

HISTORY_NUM = 4
messages = [
    {"role": "system", "content": "你是AI助手，请用50字以内简要回答问题"},
]


def sendMsg(userMsg: str):
    # 用户发起问题加入到消息中
    messages.append({"role": "user", "content": userMsg})
    l = len(messages)
    if l > HISTORY_NUM:
        a = l - HISTORY_NUM
        for i in range(a):
            d = messages.pop(0)
            print(f"delete-->{json.dumps(d, ensure_ascii=False)}")

    print(f"message Length:{len(messages)}")
    print("\n---------")
    # 调用大模型接口
    response = client.chat.completions.create(
        model="qwen",
        messages=messages,
        stream=False,  # stream=False 非流式（一次性返回）、stream=True 流式（实时返回）
    )
    result = response.choices[0].message.content
    # 助手回答加入到历史消息中
    messages.append({"role": "assistant", "content": result})
    # 输出助手的回复
    print(result)
    print("\n---------")


# 循环
while True:
    s = input("请输入你的问题：")
    if s == "C":
        break
    sendMsg(s)
