"""LangGraph 构建器"""
from typing import Dict, Any
from langgraph.graph import StateGraph, END

from app.graph.nodes import (
    init_context_node,
    analyzer_node,
    qa_node,
    debug_node,
    hint_node,
    personalized_retrieve_node,
    personalized_rerank_node,
    personalized_summary_node,
    persist_node,
    output_node,
)
from app.graph.router import router_node


def build_agent_graph(services: Dict[str, Any]):
    """构建 LangGraph 状态机。"""
    return create_graph_with_services(services)


def create_graph_with_services(services: Dict[str, Any]):
    """
    创建带有注入服务的图运行器。
    返回一个接受状态并返回最终状态的函数。
    """

    def wrap_node(node_func):
        async def wrapped(state):
            return await node_func(state, services)
        return wrapped

    from typing import Dict, Any
    from langgraph.graph import StateGraph, END
    from app.schemas.state import AgentState

    graph = StateGraph(state_schema=AgentState)

    graph.add_node("init_context", wrap_node(init_context_node))
    graph.add_node("analyzer", wrap_node(analyzer_node))
    graph.add_node("qa", wrap_node(qa_node))
    graph.add_node("debug", wrap_node(debug_node))
    graph.add_node("hint", wrap_node(hint_node))
    graph.add_node("personalized_retrieve", wrap_node(personalized_retrieve_node))
    graph.add_node("personalized_rerank", wrap_node(personalized_rerank_node))
    graph.add_node("personalized_summary", wrap_node(personalized_summary_node))
    graph.add_node("persist", wrap_node(persist_node))
    graph.add_node("output", wrap_node(output_node))

    graph.add_edge("init_context", "analyzer")

    def _router(state):
        return router_node(state)

    graph.add_conditional_edges(
        "analyzer",
        _router,
        {
            "qa": "qa",
            "debug": "debug",
            "hint": "hint",
            "personalized": "personalized_retrieve",
        }
    )

    graph.add_edge("personalized_retrieve", "personalized_rerank")
    graph.add_edge("personalized_rerank", "personalized_summary")
    graph.add_edge("qa", "persist")
    graph.add_edge("debug", "persist")
    graph.add_edge("hint", "persist")
    graph.add_edge("personalized_summary", "persist")
    graph.add_edge("persist", "output")
    graph.add_edge("output", END)

    graph.set_entry_point("init_context")

    return graph.compile()
