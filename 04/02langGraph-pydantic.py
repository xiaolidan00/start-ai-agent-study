from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
"""
TypedDict 轻量、常用；
Pydantic 适合需要模型校验的场景。
State 中的字段类型应尽量明确，尤其是需要多个节点共同读写的字段。
"""


class TaskState(BaseModel):
    question: str
    answer: str = ""


def answer_node(state: TaskState) -> dict:
    return {"answer": f"收到问题：{state.question}"}


builder = StateGraph(TaskState)
builder.add_node("answer", answer_node)
builder.add_edge(START, "answer")
builder.add_edge("answer", END)

graph = builder.compile()
result = graph.invoke({"question": "什么是 LangGraph？"})
print(result)
