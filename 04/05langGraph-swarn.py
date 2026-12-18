from typing import Literal, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command


class SwarmState(TypedDict):
    task: str
    result: str


def researcher(state: SwarmState, ) -> Command[Literal["writer", "__end__"]]:
    print('researcher')
    if "写报告" in state["task"]:
        return Command(
            update={"result": "研究材料已准备"},
            goto="writer",
        )
    return Command(
        update={"result": "研究完成"},
        goto=END,
    )


def writer(state: SwarmState) -> dict:
    print('writer')
    return {"result": f"报告草稿：{state['result']}"}


builder = StateGraph(SwarmState)
builder.add_node("researcher", researcher)
builder.add_node("writer", writer)
builder.add_edge(START, "researcher")
builder.add_edge("writer", END)

swarm_graph = builder.compile()
result = swarm_graph.invoke({"task": "写报告", "result": ''})

print(f"\n最终结果: {result}")

result = swarm_graph.invoke({"task": "研究", "result": ''})

print(f"\n最终结果: {result}")
