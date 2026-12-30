from fastapi import FastAPI, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from fastapi.middleware.cors import CORSMiddleware
import json
import time
from openai import OpenAI
from pydantic import BaseModel

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

messages = [{"role": "system", "content": "你是一个AI助手"}]
'''
pip install fastapi 
pip install "fastapi[standard]"
# 生产模式启动（自动优化性能，不带热重载）
fastapi run 04stream-interrupt.py

# 开发模式启动（自带热重载）
fastapi dev 04stream-interrupt.py
'''
app = FastAPI()

# 配置跨域中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有域名（开发环境使用）
    allow_credentials=True,  # 允许携带 Cookie 等凭证
    allow_methods=["*"],  # 允许所有 HTTP 方法 (GET, POST, OPTIONS 等)
    allow_headers=["*"],  # 允许所有请求头
)


class MsgBody(BaseModel):
    msg: str  # 必填：商品名称


stream = None


@app.post('/ask')
async def start_ask(inputMsg: MsgBody):
    messages.append({"role": "user", "content": inputMsg.msg})
    return inputMsg.model_dump()


@app.delete('/stop')
async def stop_ask():
    global stream
    if stream is not None:
        stream.close()
    return json.dumps({'msg': "关闭", 'ok': True})


idx = 0


@app.get("/stream", response_class=EventSourceResponse)
async def stream_events(request: Request):
    global stream
    global idx
    try:
        output = ''
        count = 0
        print(messages)
        stream = client.chat.completions.create(
            model="qwen",
            messages=messages,
            stream=True,  # 开启流式输出
            max_completion_tokens=4096  # 限制最大输出，防止成本失控
        )
        for chunk in stream:
            if await request.is_disconnected():
                break
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                output += content
                count += 1
                yield {"data": content}
                # 制造流式传输中断
                if idx % 2 == 0 and count == 100:
                    stream.close()
                    return

        yield ServerSentEvent(
            data="DONE",
            event="message",  # 或者自定义为 "done"
            id=str(count))
        messages.append({"role": 'assistant', "content": output})
    except Exception as e:
        print(f'流式传输错误:{e}')

    finally:
        idx += 1
        stream.close()
