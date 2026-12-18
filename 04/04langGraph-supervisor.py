from typing import Literal, TypedDict
from langgraph.graph import StateGraph, START, END


class TeamState(TypedDict):
    task: str
    result: str


def supervisor(state: TeamState) -> dict:
    print('supervisor')
    return {}


def choose_worker(state: TeamState) -> Literal["researcher", "writer"]:
    print('choose_worker')
    if "研究" in state["task"]:
        return "researcher"
    return "writer"


def researcher(state: TeamState) -> dict:
    print('researcher')
    return {"result": f"研究结果：{state['task']}"}


def writer(state: TeamState) -> dict:
    print('writer')
    return {"result": f"写作结果：{state['task']}"}


builder = StateGraph(TeamState)
builder.add_node("supervisor", supervisor)
builder.add_node("researcher", researcher)
builder.add_node("writer", writer)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    choose_worker,
    {
        "researcher": "researcher",
        "writer": "writer"
    },
)
builder.add_edge("researcher", END)
builder.add_edge("writer", END)

team_graph = builder.compile()

result = team_graph.invoke({"task": "写报告", "result": ''})

print(f"\n最终结果: {result}")

result = team_graph.invoke({"task": "研究", "result": ''})

print(f"\n最终结果: {result}")
