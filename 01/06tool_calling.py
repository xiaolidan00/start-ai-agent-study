from openai import OpenAI
import json
import re

client = OpenAI(api_key='no-key', base_url="http://127.0.0.1:8765/v1")

messages = [
    {
        "role": "system",
        "content": "你是AI助手"
    },
]


def get_weather(city: str):
    # 模拟真实 API 调用
    return {"city": city, "temperature": "25°C", "condition": "晴"}


def calculator(expression: str) -> str:
    """
    安全的数学表达式计算函数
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


# 注册工具
tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "查询指定城市的实时天气情况",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "城市名称，如：北京"
                }
            },
            "required": ["city"]
        }
    }
}, {
    "type": "function",
    "function": {
        "name": "calculator",
        "description":
        "用于执行复杂的数学计算，输入必须是合法的 Python 数学表达式，例如 '(12+8)*3' 或 '15**2 + 28/4'。",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type":
                    "string",
                    "description":
                    "需要计算的数学表达式字符串,若需提取计算公式，请进行转换，如【一百加九十九等于多少】对应公式【100+99】"
                }
            },
            "required": ["expression"]
        }
    }
}]

TOOL_MAP = {"get_weather": get_weather, "calculator": calculator}


def sendMsg(userMsg: str = ''):
    if str:
        # 用户发起问题加入到消息中
        messages.append({"role": "user", "content": userMsg})

    print("\n---------")
    # 调用大模型接口
    response = client.chat.completions.create(
        model="qwen",
        messages=messages,
        stream=False,
        tools=tools  # 注册工具
    )
    result = response.choices[0].message
    # print(result)
    if result.tool_calls:
        for tool_call in result.tool_calls:
            func_name = tool_call.function.name
            # 执行本地函数
            if func_name in TOOL_MAP:
                print(f'tool_call.id={ tool_call.id}')
                print(f'tool_call.fun={func_name}')
                print(f'tool_call.func_args={ tool_call.function.arguments}')
                # 注意：arguments 是 JSON 字符串，必须解析
                func_args = json.loads(tool_call.function.arguments)
                fun_return = TOOL_MAP[func_name](**func_args)
                print(f'return={ json.dumps(fun_return, ensure_ascii=False)}')
                messages.append({
                    "role":
                    "tool",
                    "tool_call_id":
                    tool_call.id,
                    "content":
                    json.dumps(fun_return, ensure_ascii=False)
                })
        print("\n---------")
        # 让AI整理tool_calling结果
        sendMsg()
    else:
        # 助手回答加入到历史消息中
        messages.append({"role": "assistant", "content": result.content})
        # 输出助手的回复
        print(result.content)
        print("\n---------")


# 循环
while True:
    s = input('请输入你的问题：')
    if s == 'C':
        break
    sendMsg(s)
