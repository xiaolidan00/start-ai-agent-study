from openai import OpenAI
import json

client = OpenAI(api_key="no-key", base_url="http://127.0.0.1:8765/v1")


def loadHistory():
    try:
        with open("store.json", "r+") as fo:
            txt = fo.read()
            h = json.loads(txt)
            return h
    except FileNotFoundError:
        print("File is not found.")
        return [
            {"role": "system", "content": "你是AI助手"},
        ]


messages = loadHistory()


def writeHistory():
    with open("store.json", "w") as fo:
        fo.write(json.dumps(messages, ensure_ascii=False))


def sendMsg(userMsg: str):
    # 用户发起问题加入到消息中
    messages.append({"role": "user", "content": userMsg})
    writeHistory()
    print("\n---------")
    # 调用大模型接口
    response = client.chat.completions.create(
        model="qwen",
        messages=messages,
        stream=False,  # stream=False 非流式（一次性返回）、stream=True 流式（实时返回）
    )

    result = response.choices[0].message.content
    # 输出助手的回复
    print(result)
    # 助手回答加入到历史消息中
    messages.append({"role": "assistant", "content": result})
    writeHistory()
    print("\n---------")


# 循环
while True:
    s = input("请输入你的问题：")
    if s == "C":
        break
    sendMsg(s)
