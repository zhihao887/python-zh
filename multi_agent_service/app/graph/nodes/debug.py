"""LangGraph 调试节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel
from app.agents.debug_agent import DebugAgent


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def debug_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    调试智能体节点。
    使用当前会话上下文 + 代码 + 错误信息来分析并修复错误。
    """
    debug_agent: DebugAgent = services["debug_agent"]

    result = await debug_agent.debug(
        message=get_state_value(state, "message", ""),
        code=get_state_value(state, "code"),
        error_message=get_state_value(state, "error_message"),
        history=get_state_value(state, "current_session_history", []),
    )

    # Update trace
    trace = get_state_value(state, "trace", {})
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["debug"]
    else:
        trace = {"used_agents": ["debug"]}

    return {
        "final_answer": result.get("answer", ""),
        "final_detail": result.get("detail", {}),
        "trace": trace,
    }
