import asyncio
import json
from openai import OpenAI
from mcp import Client

model = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")
messages: list[dict] = []


async def agent_loop():
    global messages
    async with Client("http://127.0.0.1:9191/mcp") as mcp_client:
        TOOL_MAP: dict[str, str] = {}
        tools: list[dict] = []
        mcp_tools = await mcp_client.list_tools()

        for tool in mcp_tools.tools:
            TOOL_MAP[tool.name] = tool.name
            tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema
                }
            })

        while True:
            try:
                response = model.chat.completions.create(
                    model="qwen",
                    messages=messages,
                    stream=False,
                    tools=tools  # 注册工具
                )
                result = response.choices[0].message
                if result.tool_calls:
                    for tool_call in result.tool_calls:
                        func_name = tool_call.function.name
                        # 执行本地函数
                        if func_name in TOOL_MAP:
                            print(f'tool_call.fun={func_name}')
                            print(
                                f'tool_call.func_args={ tool_call.function.arguments}'
                            )
                            # 注意：arguments 是 JSON 字符串，必须解析
                            func_args = json.loads(
                                tool_call.function.arguments)
                            fun_return = await mcp_client.call_tool(
                                func_name, func_args)
                            fun_result = fun_return.structured_content[
                                'result']

                            print(
                                f'return={ json.dumps(fun_result, ensure_ascii=False)}'
                            )
                            messages.append({
                                "role":
                                "tool",
                                "tool_call_fun":
                                func_name,
                                "tool_call_args":
                                tool_call.function.arguments,
                                "tool_call_id":
                                tool_call.id,
                                "content":
                                json.dumps(fun_result, ensure_ascii=False)
                            })
                    print("\n---------")
                else:
                    # 助手回答加入到历史消息中
                    messages.append({
                        "role": "assistant",
                        "content": result.content
                    })
                    # 输出助手的回复
                    print(result.content)
                    print("\n---------")
                    # 不需工具执行，跳出循环
                    return
            except Exception as e:
                print(f'Error:{e}')


if __name__ == "__main__":

    # 循环
    while True:
        s = input('请输入你的任务：')
        if s == 'C':
            break
        messages.append({'role': "user", "content": s})
        asyncio.run(agent_loop())
"""
pip install mcp

文档
https://py.sdk.modelcontextprotocol.io/zh/get-started/first-steps/

python 03/mcp-server1.py

帮我算一下 128 加上 256 等于多少，然后告诉我现在几点了
"""
