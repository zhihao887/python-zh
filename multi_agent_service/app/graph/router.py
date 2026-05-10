"""LangGraph 路由逻辑"""
from typing import Dict, Any, Literal, Union
from pydantic import BaseModel


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


def router_node(state: Union[Dict[str, Any], BaseModel]) -> Literal["qa", "debug", "hint", "personalized"]:
    """
    根据分析器输出路由到适当的专门智能体。
    """
    selected_agent = get_state_value(state, "selected_agent", "qa")

    # Map to node names
    agent_map = {
        "qa": "qa",
        "debug": "debug",
        "hint": "hint",
        "personalized": "personalized",
    }

    return agent_map.get(selected_agent, "qa")
