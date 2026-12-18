import os
from langgraph.graph import StateGraph, START, END, MessagesState
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

# 初始化 LLM
llm = ChatOpenAI(api_key='no-key',
                 base_url="http://127.0.0.1:8765/v1",
                 model='qwen')


# 路由函数
def classify_intent(state: MessagesState) -> str:
    """根据用户意图路由到不同的 Agent"""
    last_message = state["messages"][-1]
    content = last_message.content.lower()

    if "我叫" in content or "名字" in content:
        return "hello_agent"
    elif "代码" in content or "编程" in content:
        return "code_agent"
    elif "再见" in content or "退出" in content:
        return "farewell"
    else:
        return "general_agent"


# 定义各个 Agent 节点
def router_node(state: MessagesState) -> dict:
    """路由节点：不做处理，只用于触发路由判断"""
    return {}


def hello_agent(state: MessagesState) -> dict:
    """欢迎节点：生成问候语"""
    response = llm.invoke(
        [SystemMessage(content="你是打招呼助手，提取用户名字，生成招呼"), *state["messages"]])
    return {"messages": [response]}


def code_node(state: MessagesState) -> dict:
    """代码 Agent"""
    response = llm.invoke([
        SystemMessage(content="你是一个编程助手，擅长解答代码问题并给出清晰的代码示例。"),
        *state["messages"]
    ])
    return {"messages": [response]}


def general_node(state: MessagesState) -> dict:
    """通用 Agent"""
    response = llm.invoke(
        [SystemMessage(content="你是一个友善的 AI 助手，可以回答各种问题。"), *state["messages"]])
    return {"messages": [response]}


def farewell_node(state: MessagesState) -> dict:
    """告别节点"""
    return {"messages": [{"role": "assistant", "content": "再见！期待下次与你交流。"}]}


# 构建图
builder = StateGraph(MessagesState)

# 添加节点
builder.add_node("router", router_node)
builder.add_node("hello_agent", hello_agent)
builder.add_node("code_agent", code_node)
builder.add_node("general_agent", general_node)
builder.add_node("farewell", farewell_node)

# 添加边
builder.add_edge(START, "router")
builder.add_conditional_edges(
    "router", classify_intent, {
        "hello_agent": "hello_agent",
        "code_agent": "code_agent",
        "general_agent": "general_agent",
        "farewell": "farewell",
    })

# 所有 agent 节点处理完后结束
for node in ["hello_agent", "code_agent", "general_agent", "farewell"]:
    builder.add_edge(node, END)

# 编译图
graph = builder.compile()

# 测试不同意图
test_inputs = ["我叫小明", "生成一个c++的hello word代码", "你是什么模型", "再见啦！"]

for user_input in test_inputs:
    print(f"\n用户: {user_input}")
    result = graph.invoke({"messages": [HumanMessage(content=user_input)]})
    print(f"助手: {result['messages'][-1].content}")
    print("-" * 50)
