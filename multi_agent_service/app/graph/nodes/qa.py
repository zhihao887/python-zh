"""LangGraph QA 节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel
from app.agents.qa_agent import QAAgent


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def qa_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    QA 智能体节点。
    使用当前会话上下文来回答学习问题。
    """
    qa_agent: QAAgent = services["qa_agent"]

    result = await qa_agent.answer(
        message=get_state_value(state, "message", ""),
        history=get_state_value(state, "current_session_history", []),
    )

    # Update trace
    trace = get_state_value(state, "trace", {})
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["qa"]
    else:
        trace = {"used_agents": ["qa"]}

    return {
        "final_answer": result.get("answer", ""),
        "final_detail": result.get("detail", {}),
        "trace": trace,
    }
