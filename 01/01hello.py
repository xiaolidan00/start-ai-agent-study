from openai import OpenAI

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

# 调用大模型接口
response = client.responses.create(model='qwen',
                                   instructions="你是AI助手，请用50字以内简要回答问题",
                                   input='你是什么模型')

# 输出助手的回复
print(response.output_text)
