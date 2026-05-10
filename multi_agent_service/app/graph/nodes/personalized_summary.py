"""LangGraph 个性化摘要节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel
from app.agents.personalized_agent import PersonalizedAgent


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def personalized_summary_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    个性化智能体阶段 3：基于 Top-K 检索历史生成摘要。
    """
    personalized_agent: PersonalizedAgent = services["personalized_agent"]

    result = await personalized_agent.summarize(
        message=get_state_value(state, "message", ""),
        topic=get_state_value(state, "topic"),
        retrieved_histories=get_state_value(state, "retrieved_histories", []),
    )

    # Update trace
    trace = get_state_value(state, "trace", {})
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["personalized_summary"]
    else:
        trace = {"used_agents": ["personalized_summary"]}

    return {
        "final_answer": result.get("answer", ""),
        "final_detail": result.get("detail", {}),
        "trace": trace,
    }
