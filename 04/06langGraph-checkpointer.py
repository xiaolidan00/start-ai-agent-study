from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
"""
Checkpointer 会保存图执行过程中的状态快照。给每个会话设置 thread_id，LangGraph 就能区分不同会话的状态。

InMemorySaver 适合本地开发和演示；进程结束后，内存中的 checkpoint 不适合当作长期持久化存储。生产环境通常应配置持久化 checkpointer，并遵循对应后端的初始化和部署要求。

恢复时，要使用相同的 thread_id。持久化状态并不意味着任意新的 invoke() 输入都会自动接着上一轮对话；如何提供后续输入，取决于图的状态设计和调用方式。
"""


# Step 1: 定义 State
class SimpleState(TypedDict):
    message: str
    processed: bool


# Step 2: 定义节点函数
def greet_node(state: SimpleState) -> dict:
    """欢迎节点：生成问候语"""
    print(f"[greet_node] 收到消息: {state['message']}")
    return {"message": f"你好！{state['message']}"}


def process_node(state: SimpleState) -> dict:
    """处理节点：标记为已处理"""
    print(f"[process_node] 处理消息: {state['message']}")
    return {"processed": True}


# Step 3: 构建图
builder = StateGraph(SimpleState)

# 添加节点
builder.add_node("greet", greet_node)
builder.add_node("process", process_node)

# 添加边
builder.add_edge(START, "greet")
builder.add_edge("greet", "process")
builder.add_edge("process", END)

checkpointer = InMemorySaver()
# Step 4: 编译图
graph = builder.compile(checkpointer=checkpointer)

config = {"configurable": {"thread_id": "conversation-001"}}

result = graph.invoke(
    {"message": "Python"},
    config=config,
)

print(f"\n最终结果: {result}")
