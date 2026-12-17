import sys
import json
from datetime import datetime


# ===================== 1. 自定义工具实现 =====================
def add(a: int, b: int) -> int:
    """计算两个整数的和"""
    return a + b


def get_time() -> str:
    """返回当前系统时间"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# 工具注册表
TOOLS = {"add": add, "get_time": get_time}


# ===================== 2. 协议核心方法实现 =====================
def get_tool_definitions():
    """生成 MCP 标准格式的工具描述（供大模型识别）"""
    return [{
        "name": "add",
        "description": "计算两个整数的和",
        "inputSchema": {
            "type": "object",
            "properties": {
                "a": {
                    "type": "integer",
                    "description": "第一个整数"
                },
                "b": {
                    "type": "integer",
                    "description": "第二个整数"
                }
            },
            "required": ["a", "b"]
        }
    }, {
        "name": "get_time",
        "description": "获取当前系统时间",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    }]


def send_response(response: dict):
    """将 JSON-RPC 响应写入标准输出，并立即刷新缓冲区"""
    sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_request(request: dict):
    """处理 JSON-RPC 2.0 请求"""
    method = request.get("method")
    req_id = request.get("id")
    params = request.get("params", {})

    # 1. 初始化握手 (MCP 客户端连接时必调)
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",  # 协议版本
                "capabilities": {
                    "tools": {}
                },  # 声明支持工具能力
                "serverInfo": {
                    "name": "raw-mcp-server",
                    "version": "1.0.0"
                }
            }
        }

    # 2. 获取工具列表
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": get_tool_definitions()
            }
        }

    # 3. 调用具体工具
    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        if tool_name not in TOOLS:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {
                    "code": -32602,
                    "message": f"Unknown tool: {tool_name}"
                }
            }

        try:
            # 执行本地函数
            result = TOOLS[tool_name](**arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": str(result)
                    }]
                }
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {
                    "code": -32603,
                    "message": f"Tool execution failed: {str(e)}"
                }
            }

    # 4. 处理通知 (如 initialized，无需返回响应)
    elif method == "notifications/initialized":

        return None

    # 未知方法
    else:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32601,
                "message": f"Method not found: {method}"
            }
        }


# ===================== 3. 主循环 (Stdio 传输层) =====================
def main():
    sys.stderr.write("MCP Server 启动中...\n")  # 启动日志走 stderr
    # 持续监听标准输入
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            # 解析 JSON-RPC 请求
            request = json.loads(line)
            # 处理并获取响应
            response = handle_request(request)
            # 如果是通知（无 id），则不需要返回响应
            if response is not None:
                send_response(response)
        except json.JSONDecodeError as e:
            # 解析失败，返回 JSON-RPC 标准解析错误
            sys.stderr.write(f"服务端内部错误: {str(e)}\n")
            send_response({
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32700,
                    "message": "Parse error"
                }
            })
        except Exception as e:
            # 内部错误
            sys.stderr.write(f"服务端内部错误: {str(e)}\n")
            send_response({
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32603,
                    "message": f"Internal error: {str(e)}"
                }
            })


if __name__ == "__main__":
    main()
