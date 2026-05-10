"""LangGraph 输出节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def output_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    状态收尾节点：将图的最终状态中与外部协议相关的字段汇总传出。

    注意：完整的 HTTP 响应协议（ChatResponse）由 API 层（routes.py）负责组装，
    这里只透传 LangGraph 内部状态中与输出相关的字段，保持图层职责分离。
    """
    return {
        "final_answer": get_state_value(state, "final_answer", ""),
        "final_detail": get_state_value(state, "final_detail", {}),
        "trace": get_state_value(state, "trace", {}),
    }
