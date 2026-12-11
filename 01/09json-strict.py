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
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "user_profile",
            "strict": True,  # 核心开关：开启严格模式
            "schema": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string"
                    },
                    "age": {
                        "type": "integer"
                    },
                    "occupation": {
                        "type": "string",
                        "enum": ["程序员", "医生", "教师"]
                    }
                },
                "required": ["name", "age", "occupation"],
                "additionalProperties": False  # 严格模式必填项
            }
        }
    })

# 输出助手的回复
print(response.choices[0].message.content)
'''
{
  "name": "小明",
  "age": 30,
  "occupation": "程序员"
}
'''
