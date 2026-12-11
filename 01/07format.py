from openai import OpenAI

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

messages = [
    {
        "role": "system",
        "content": "你是一个AI助手，将用户消息进行提取，用JSON格式返回"
    },
    {
        "role": "user",
        "content": "我叫小明，今年30岁，是一名Java后台开发工程师，喜欢跑步"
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
'''
{
  "姓名": "小明",
  "年龄": 30,
  "职业": "Java后台开发工程师",
  "兴趣爱好": ["跑步"]
}
'''
