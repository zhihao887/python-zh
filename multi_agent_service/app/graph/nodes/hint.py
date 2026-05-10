"""LangGraph 提示节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel
from app.agents.hint_agent import HintAgent


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def hint_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    提示智能体节点。
    为练习提供渐进式提示（从不给出完整答案）。
    """
    hint_agent: HintAgent = services["hint_agent"]

    result = await hint_agent.generate_hint(
        message=get_state_value(state, "message", ""),
        code=get_state_value(state, "code"),
        history=get_state_value(state, "current_session_history", []),
    )

    # Update trace
    trace = get_state_value(state, "trace", {})
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["hint"]
    else:
        trace = {"used_agents": ["hint"]}

    return {
        "final_answer": result.get("answer", ""),
        "final_detail": result.get("detail", {}),
        "trace": trace,
    }
