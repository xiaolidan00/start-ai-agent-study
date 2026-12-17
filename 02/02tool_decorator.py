import os
import subprocess
import json
import re
from openai import OpenAI

import inspect
from typing import Any, Callable, Dict, get_type_hints

TYPE_MAP = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    list: "array",
    dict: "object",
}


# 注册工具装饰器
class ToolRegistry:

    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    # 生成工具配置json
    def _build_schema(self, func: Callable, name: str, description: str):
        sig = inspect.signature(func)
        hints = get_type_hints(func)

        properties = {}
        required = []

        for param_name, param in sig.parameters.items():
            param_type = hints.get(param_name, str)
            json_type = TYPE_MAP.get(param_type, "string")

            properties[param_name] = {"type": json_type}

            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        return {
            "type": "function",
            "function": {
                "name": name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }

    # 注册工具方法
    def register(self, name: str = None, description: str = None):

        def decorator(func: Callable):
            tool_name = name or func.__name__
            tool_description = description or (func.__doc__ or "").strip()

            schema = self._build_schema(func, tool_name, tool_description)

            self.tools[tool_name] = {
                "func": func,
                "schema": schema,
            }

            return func

        return decorator

    def get_schemas(self):
        return [tool["schema"] for tool in self.tools.values()]

    def execute(self, name: str, arguments: Dict[str, Any]):
        if name not in self.tools:
            raise ValueError(f"未注册的工具: {name}")

        return self.tools[name]["func"](**arguments)


# LLM
client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

tool_registry = ToolRegistry()


@tool_registry.register()
def run_cmd(cmd: str) -> str:
    """
    执行cmd命令
    参数：
    cmd  string  命令,如`ls -l`查看目录下文件和文件夹
    """
    try:
        r = subprocess.run(cmd,
                           shell=True,
                           cwd=os.getcwd(),
                           capture_output=True,
                           text=True,
                           timeout=120)
        out = (r.stdout + r.stderr).strip()
        return out[:50000] if out else "(no output)"
    except subprocess.TimeoutExpired:
        return "Error: Timeout (120s)"
    except (FileNotFoundError, OSError) as e:
        return f"Error: {e}"


def calculator(expression: str) -> str:
    """
    用于执行复杂的数学计算，输入必须是合法的 Python 数学表达式，例如 '(12+8)*3' 或 '15**2 + 28/4'。
    参数：
    expression string 需要计算的数学表达式字符串,若需提取计算公式，请进行转换，如【一百加九十九等于多少】对应公式【100+99】
    """
    # 安全校验：只允许数字、基本运算符和括号，防止 eval 注入风险
    if not re.fullmatch(r"[0-9+\-*/().\s]+", expression):
        return "错误：表达式包含不允许的字符"
    try:
        # 使用 eval 进行计算，限制内置函数以保证安全
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"计算失败: {str(e)}"


# 工具
tools = tool_registry.get_schemas()
# 记忆
messages = [{"role": "system", "content": "你是AI助手"}]
TOOL_MAP = {"run_cmd": run_cmd, "calculator": calculator}


# 循环
def agent_loop():
    while True:
        response = client.chat.completions.create(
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
                        f'tool_call.func_args={ tool_call.function.arguments}')
                    # 注意：arguments 是 JSON 字符串，必须解析
                    func_args = json.loads(tool_call.function.arguments)
                    fun_return = TOOL_MAP[func_name](**func_args)
                    print(
                        f'return={ json.dumps(fun_return, ensure_ascii=False)}'
                    )
                    messages.append({
                        "role":
                        "tool",
                        "tool_call_id":
                        tool_call.id,
                        "content":
                        json.dumps(fun_return, ensure_ascii=False)
                    })
            print("\n---------")
        else:
            # 助手回答加入到历史消息中
            messages.append({"role": "assistant", "content": result.content})
            # 输出助手的回复
            print(result.content)
            print("\n---------")
            # 不需工具执行，跳出循环
            return


# 循环
while True:
    s = input('请输入你的问题：')
    if s == 'C':
        break
    messages.append({'role': "user", "content": s})
    agent_loop()
