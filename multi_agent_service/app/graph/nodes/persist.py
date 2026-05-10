"""LangGraph 持久化节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel
from app.services.raw_store_service import RawStoreService
from app.services.memory_store_service import MemoryStoreService
from app.services.vector_store_service import VectorStoreService
from app.services.session_service import SessionService
from app.utils.ids import generate_raw_id, generate_memory_id
from app.utils.text import summarize_for_storage, build_vector_text, extract_keywords
from app.utils.topic_taxonomy import infer_learning_context


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def persist_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    持久化节点：保存原始交互 + 结构化记忆 + 向量索引。
    - 保存原始交互单元
    - 生成结构化记忆记录
    - 更新向量索引

    注意：Turn 编号在持久化成功后才更新，避免请求失败时仍消耗轮次。
    """
    raw_store: RawStoreService = services["raw_store_service"]
    memory_store: MemoryStoreService = services["memory_store_service"]
    vector_store: VectorStoreService = services["vector_store_service"]
    embedding_model = services["embedding_model"]
    session_service: SessionService = services["session_service"]

    user_id = get_state_value(state, "user_id", "")
    session_id = get_state_value(state, "current_session_id", "")
    agent_type = get_state_value(state, "selected_agent", "")
    final_answer = get_state_value(state, "final_answer", "")
    intent = get_state_value(state, "intent", "")
    topic = get_state_value(state, "topic")
    subtopic = get_state_value(state, "subtopic")
    error_type = get_state_value(state, "error_type")

    # Generate IDs
    raw_id = generate_raw_id()
    current_turn = await session_service.get_current_turn(session_id)
    turn_id = current_turn + 1

    # Summarize for storage
    message = get_state_value(state, "message", "")
    question_summary = summarize_for_storage(message)
    answer_summary = summarize_for_storage(final_answer)
    inferred_context = infer_learning_context(
        message=message,
        code=get_state_value(state, "code"),
        error_message=get_state_value(state, "error_message"),
        llm_topic=topic,
        llm_subtopic=subtopic,
        error_type=error_type,
    )
    topic = topic or inferred_context["topic"] or "general"
    subtopic = subtopic or inferred_context["subtopic"]
    knowledge_tags = list(get_state_value(state, "knowledge_tags", []) or [])
    knowledge_tags.extend(inferred_context["knowledge_tags"])
    knowledge_tags.extend(
        extract_keywords(
            " ".join(filter(None, [topic, subtopic or "", error_type or "", question_summary, answer_summary])),
            top_n=5,
        )
    )
    deduped_tags = []
    seen_tags = set()
    for tag in knowledge_tags:
        if tag and tag not in seen_tags:
            seen_tags.add(tag)
            deduped_tags.append(tag)
    knowledge_tags = deduped_tags[:10]

    if agent_type == "hint":
        problem_status = "unsolved"
        mastery_signal = "weak"
    elif agent_type == "debug":
        problem_status = "solved" if final_answer else "unknown"
        mastery_signal = "normal"
    elif agent_type == "personalized":
        problem_status = "unknown"
        mastery_signal = "unknown"
    else:
        problem_status = "solved" if final_answer else "unknown"
        mastery_signal = "normal" if final_answer else "unknown"

    # Save raw interaction
    await raw_store.save_interaction(
        user_id=user_id,
        session_id=session_id,
        turn_id=turn_id,
        user_query=message,
        code_input=get_state_value(state, "code"),
        error_input=get_state_value(state, "error_message"),
        agent_type=agent_type,
        agent_answer=final_answer,
        raw_id=raw_id,
    )

    # Personalized summaries should remain available in raw history, but should not
    # create structured memories or vector entries because retrieval excludes them.
    if agent_type == "personalized":
        await session_service.increment_turn(session_id)

        # Update trace
        trace = get_state_value(state, "trace", {})
        if isinstance(trace, dict):
            trace["used_agents"] = trace.get("used_agents", []) + ["persist"]
        else:
            trace = {"used_agents": ["persist"]}

        return {
            "raw_id": raw_id,
            "memory_id": "",
            "trace": trace,
        }

    memory_id = generate_memory_id()

    # Save structured memory
    await memory_store.save_memory(
        memory_id=memory_id,
        user_id=user_id,
        session_id=session_id,
        raw_id=raw_id,
        topic=topic,
        agent_type=agent_type,
        intent=intent,
        question_summary=question_summary,
        answer_summary=answer_summary,
        subtopic=subtopic,
        error_type=error_type,
        knowledge_tags=knowledge_tags,
        problem_status=problem_status,
        mastery_signal=mastery_signal,
    )

    # Build text for embedding
    text_for_embedding = build_vector_text(
        question_summary=question_summary,
        code_input=get_state_value(state, "code"),
        error_input=get_state_value(state, "error_message"),
        answer_summary=answer_summary,
        topic=topic,
        knowledge_tags=knowledge_tags,
    )

    # Get real embedding using the embedding model
    embedding = await embedding_model.aembed_query(text_for_embedding)

    await vector_store.index_memory(
        memory_id=memory_id,
        raw_id=raw_id,
        question_summary=question_summary,
        code_input=get_state_value(state, "code"),
        error_input=get_state_value(state, "error_message"),
        answer_summary=answer_summary,
        topic=topic,
        knowledge_tags=knowledge_tags,
        embedding=embedding,
    )

    await session_service.increment_turn(session_id)

    # Update trace
    trace = get_state_value(state, "trace", {})
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["persist"]
    else:
        trace = {"used_agents": ["persist"]}

    return {
        "raw_id": raw_id,
        "memory_id": memory_id,
        "trace": trace,
    }
