from openai import OpenAI

client = OpenAI(api_key="no-key", base_url="http://127.0.0.1:8765/v1")

HISTORY_SIZE = 100
messages = [
    {"role": "system", "content": "你是AI助手"},
]


def summarizeMsg(s: str):
    if len(s) > HISTORY_SIZE:
        response = client.responses.create(
            model="qwen",
            instructions="你是AI助手,将给出内容总结成100字以内的摘要",
            input=s,
        )
        return response.output_text
    else:
        return s


def sendMsg(userMsg: str):
    # 用户发起问题加入到消息中
    newList = messages.copy()
    newList.append({"role": "user", "content": userMsg})
    print(f"message Length:{len(newList)}")
    print("\n---------")
    # 调用大模型接口
    response = client.chat.completions.create(
        model="qwen",
        messages=newList,
        stream=False,  # stream=False 非流式（一次性返回）、stream=True 流式（实时返回）
    )

    result = response.choices[0].message.content
    # 输出助手的回复
    print(result)
    messages.append({"role": "user", "content": summarizeMsg(userMsg)})
    # 助手回答加入到历史消息中
    messages.append({"role": "assistant", "content": summarizeMsg(result)})
    print("\n---------")


# 循环
while True:
    s = input("请输入你的问题：")
    if s == "C":
        break
    sendMsg(s)
