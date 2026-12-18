from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command


class ApprovalState(TypedDict):
    request: str
    approved: bool


def approval_node(state: ApprovalState) -> dict:
    decision = interrupt({
        "message": "请审批这项操作",
        "request": state["request"],
    })
    return {"approved": bool(decision)}


builder = StateGraph(ApprovalState)
builder.add_node("approval", approval_node)
builder.add_edge(START, "approval")
builder.add_edge("approval", END)

graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "approval-001"}}

# 第一次运行：执行到 interrupt 后暂停
paused = graph.invoke(
    {
        "request": "发布版本 v1.2",
        "approved": False
    },
    config=config,
)
print(paused)

# 人工确认后继续
finished = graph.invoke(
    Command(resume=True),
    config=config,
)
print(finished)
