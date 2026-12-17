import asyncio
import json
import os
import sys
from openai import AsyncOpenAI


class RawMCPClient:

    def __init__(self, server_script_path: str):
        self.server_script = server_script_path
        self.process = None
        self.request_id = 0

    async def start(self):
        """1. 启动 MCP 服务子进程"""
        self.process = await asyncio.create_subprocess_exec(
            sys.executable,
            self.server_script,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE)
        # 发送初始化握手请求
        await self.send_request(
            "initialize", {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "my-mcp-client",
                    "version": "1.0.0"
                }
            })
        # 发送初始化完成通知
        await self.send_notification("notifications/initialized")

    async def stop(self):
        """终止子进程"""
        if self.process:
            self.process.terminate()
            await self.process.wait()

    async def send_request(self, method: str, params: dict):
        """2. 发送 JSON-RPC 请求并等待响应"""
        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params
        }
        # 写入 stdin 并刷新
        msg = json.dumps(request, ensure_ascii=False) + "\n"
        self.process.stdin.write(msg.encode('utf-8'))
        await self.process.stdin.drain()

        # 从 stdout 读取响应
        response_line = await self.process.stdout.readline()
        if not response_line:
            stderr_output = await self.process.stderr.read()
            error_msg = stderr_output.decode('utf-8').strip()
            raise RuntimeError(f"MCP 服务进程意外退出！\n服务端错误日志:\n{error_msg}")

        response = json.loads(response_line.decode('utf-8').strip())
        print(f'MCP RESULT={response_line}')
        if "error" in response:
            raise Exception(f"JSON-RPC 错误: {response['error']}")
        return response.get("result", {})

    async def send_notification(self, method: str, params: dict = {}):
        """3. 发送 JSON-RPC 通知（无 id，不等待响应）"""
        request = {"jsonrpc": "2.0", "method": method, "params": params}
        msg = json.dumps(request, ensure_ascii=False) + "\n"
        self.process.stdin.write(msg.encode('utf-8'))
        await self.process.stdin.drain()

    async def list_tools(self):
        """获取工具列表并转换为 OpenAI Function Calling 格式"""
        result = await self.send_request("tools/list", {})
        openai_tools = []
        for tool in result.get("tools", []):
            openai_tools.append({
                "type": "function",
                "function": {
                    "name":
                    tool["name"],
                    "description":
                    tool.get("description", ""),
                    "parameters":
                    tool.get("inputSchema", {
                        "type": "object",
                        "properties": {}
                    })
                }
            })
        return openai_tools

    async def call_tool(self, name: str, arguments: dict):
        """执行具体的工具调用"""
        result = await self.send_request("tools/call", {
            "name": name,
            "arguments": arguments
        })
        # 提取文本内容
        content_text = ""
        for block in result.get("content", []):
            if block.get("type") == "text":
                content_text += block.get("text", "")
        return content_text


async def main():
    # 初始化 OpenAI 客户端 (支持任何兼容 OpenAI 格式的 API)
    openai_client = AsyncOpenAI(api_key='no-key',
                                base_url="http://127.0.0.1:8765/v1")

    # 初始化并启动 MCP 客户端
    mcp_client = RawMCPClient("03/mcp-server.py")
    await mcp_client.start()

    try:
        # 1. 从 MCP 服务获取工具列表
        tools = await mcp_client.list_tools()
        print(f"已加载 MCP 工具: {[t['function']['name'] for t in tools]}")

        # 2. 初始化对话上下文
        messages = [{
            "role": "user",
            "content": "帮我算一下 128 加上 256 等于多少，然后告诉我现在几点了"
        }]

        # 3. 进入大模型与 MCP 的交互循环
        while True:
            response = await openai_client.chat.completions.create(
                model='qwen',
                messages=messages,
                tools=tools if tools else None)

            choice = response.choices[0]
            msg = choice.message

            # 如果模型不再请求调用工具，说明得到了最终回答
            if not msg.tool_calls:
                print("\n🤖 最终回答:", msg.content)
                break

            # 将模型的工具调用请求加入上下文 (转为 dict 以便后续追加)
            messages.append(msg.model_dump(exclude_none=True))

            # 遍历并执行模型请求的所有工具调用
            for tc in msg.tool_calls:
                func_name = tc.function.name
                try:
                    func_args = json.loads(tc.function.arguments)
                except json.JSONDecodeError:
                    func_args = {}

                print(f"⚙️ 正在调用 MCP 工具: {func_name} 参数: {func_args}")

                # 通过手写的 MCP 客户端路由到服务端执行
                tool_result = await mcp_client.call_tool(func_name, func_args)

                # 将工具执行结果加入上下文
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": tool_result
                })

    finally:
        # 退出时清理子进程
        await mcp_client.stop()


if __name__ == "__main__":
    # 确保安装了 openai: pip install openai
    asyncio.run(main())
"""
python 03/mcp-server.py
"""
