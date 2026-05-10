"""LangGraph 个性化检索节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel
from app.services.retrieval_service import RetrievalService


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def personalized_retrieve_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    个性化智能体阶段 1：结构化粗粒度检索。
    基于结构化过滤器检索候选记忆。
    """
    retrieval_service: RetrievalService = services["retrieval_service"]

    message = get_state_value(state, "message", "")
    topic = get_state_value(state, "topic")
    subtopic = get_state_value(state, "subtopic")

    # Stage 1: Structured coarse retrieval
    candidates = await retrieval_service.coarse_retrieve_for_personalized(
        user_id=get_state_value(state, "user_id", ""),
        message=message,
        topic=topic,
        subtopic=subtopic,
        agent_type=None,
        error_type=get_state_value(state, "error_type"),
        limit=50,
    )

    # Update trace with coarse retrieval info
    trace = get_state_value(state, "trace", {})
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["personalized_retrieve"]
        trace["coarse_retrieval_count"] = len(candidates)
    else:
        trace = {"used_agents": ["personalized_retrieve"], "coarse_retrieval_count": len(candidates)}

    # Candidates are already dicts with coarse_score included from retrieval_service
    return {
        "structured_candidates": candidates,
        "trace": trace,
    }
