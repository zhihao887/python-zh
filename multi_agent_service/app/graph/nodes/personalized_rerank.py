"""LangGraph 个性化重排序节点"""
from typing import Dict, Any, Union, List
from pydantic import BaseModel
from app.services.rerank_service import RerankService
from app.config import TOP_K


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def personalized_rerank_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    个性化智能体阶段 2：向量细粒度检索 + 重排序。
    在候选集合内应用加权评分公式。
    """
    rerank_service: RerankService = services["rerank_service"]
    vector_store = services["vector_store_service"]
    embedding_model = services["embedding_model"]

    candidates = get_state_value(state, "structured_candidates", [])
    if not candidates:
        return {
            "retrieved_histories": [],
            "trace": get_state_value(state, "trace", {}),
        }

    candidate_ids = [c.get("memory_id") for c in candidates if isinstance(c, dict) and c.get("memory_id")]

    # Get query embedding using the real embedding model
    message = get_state_value(state, "message", "")
    query_embedding = await embedding_model.aembed_query(message)

    # Stage 2: Vector search within candidates - get ALL candidates for proper reranking
    # Do NOT truncate before reranking - compute scores for all, then rerank, then truncate
    vector_results = vector_store.search_in_candidates(
        query_embedding=query_embedding,
        candidate_ids=candidate_ids,
        top_k=len(candidate_ids),  # Get ALL candidates to compute semantic scores for all
    )

    # Build semantic scores map
    semantic_scores_map = {doc_id: score for doc_id, score in vector_results}

    # Add semantic scores to ALL candidates
    for c in candidates:
        if isinstance(c, dict):
            c["score"] = semantic_scores_map.get(c.get("memory_id"), 0.0)

    # Apply weighted reranking
    query_topic = get_state_value(state, "topic", "")
    selected_agent = get_state_value(state, "selected_agent", "")
    query_agent = "" if selected_agent == "personalized" else selected_agent
    query_error = get_state_value(state, "error_type")

    reranked = rerank_service.rerank(
        retrieved_items=candidates,
        query_topic=query_topic,
        query_subtopic=get_state_value(state, "subtopic"),
        query_agent=query_agent,
        query_error=query_error,
        semantic_scores=[c.get("score", 0.0) for c in candidates if isinstance(c, dict)],
    )

    # Update trace with rerank scores for observability
    trace = get_state_value(state, "trace", {})
    rerank_trace = {
        "total_candidates": len(candidates),
        "reranked_count": len(reranked),
        "top_scores": [
            {
                "memory_id": r.get("memory_id"),
                "rerank_score": r.get("rerank_score", 0),
                "s_sem": r.get("score_breakdown", {}).get("s_sem", 0),
                "s_topic": r.get("score_breakdown", {}).get("s_topic", 0),
                "s_error": r.get("score_breakdown", {}).get("s_error", 0),
                "s_status": r.get("score_breakdown", {}).get("s_status", 0),
            }
            for r in reranked[:3]  # Top 3 for debugging
        ],
    }
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["personalized_rerank"]
        trace["rerank_info"] = rerank_trace
    else:
        trace = {"used_agents": ["personalized_rerank"], "rerank_info": rerank_trace}

    return {
        "retrieved_histories": reranked[:TOP_K],
        "trace": trace,
    }
