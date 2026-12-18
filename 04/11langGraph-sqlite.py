import os
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
# 初始化 LLM（使用 DeepSeek）
llm = ChatOpenAI(api_key='no-key',
                 base_url="http://127.0.0.1:8765/v1",
                 model='qwen')

SYSTEM_PROMPT = """你是AI助手，尽量在100字内简要回答问题"""


def chatbot_node(state: MessagesState) -> dict:
    """核心对话节点"""
    system = SystemMessage(content=SYSTEM_PROMPT)
    messages = [system] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


# 构建图
builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot_node)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

# 数据持久化到文件，程序重启后对话历史仍存在
with SqliteSaver.from_conn_string("./chat_memory.db") as checkpointer:
    graph = builder.compile(checkpointer=checkpointer)

    config = {"configurable": {"thread_id": "persistent-chat"}}

    # 第一次运行
    graph.invoke({"messages": [HumanMessage(content="我叫张三，我喜欢吃苹果")]},
                 config=config)

    # 程序重启后再次运行，记忆仍然存在
    result = graph.invoke(
        {"messages": [HumanMessage(content="我名字是什么，喜欢吃什么水果")]}, config=config)
    print(f"AI回答: {result['messages'][-1].content}")

    # 获取某个 thread 的完整状态历史
    history = list(graph.get_state_history(config))

    for snapshot in history:
        print("-" * 20)
        print(f"时间: {snapshot.created_at}")
        print(f"消息数: {len(snapshot.values['messages'])}")

    # 获取当前状态
    current_state = graph.get_state(config)
    print(f"当前消息数: {len(current_state.values['messages'])}")
