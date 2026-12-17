from mcp.server import MCPServer
from datetime import datetime

server = MCPServer("MY_MCP")


@server.tool()
def add(a: int, b: int) -> int:
    """计算两个整数的和"""
    return a + b


@server.tool()
def get_time() -> str:
    """返回当前系统时间"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


if __name__ == "__main__":
    # 以标准 I/O 方式运行
    server.run(transport="streamable-http", port=9191)
