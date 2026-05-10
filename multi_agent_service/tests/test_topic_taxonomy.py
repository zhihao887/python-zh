"""Tests for topic normalization and retrieval filtering."""
from datetime import datetime, timedelta
from unittest.mock import AsyncMock

import pytest

from app.schemas.storage import StructuredMemory


def _memory(
    *,
    memory_id: str,
    topic: str,
    subtopic: str | None,
    agent_type: str,
    intent: str,
    question_summary: str,
    knowledge_tags: list[str],
    error_type: str | None = None,
):
    return StructuredMemory(
        memory_id=memory_id,
        user_id="u1",
        session_id="s1",
        raw_id=f"raw_{memory_id}",
        topic=topic,
        subtopic=subtopic,
        agent_type=agent_type,
        intent=intent,
        error_type=error_type,
        knowledge_tags=knowledge_tags,
        question_summary=question_summary,
        answer_summary="answer",
        problem_status="solved",
        mastery_signal="normal",
        created_at=datetime.now() - timedelta(days=1),
    )


def test_infer_learning_context_for_loop_debug():
    """Analyzer normalization should detect the control-flow topic for loop syntax issues."""
    from app.utils.topic_taxonomy import infer_learning_context

    context = infer_learning_context(
        message="我这个 for 循环为什么报错？",
        code="for i in range(5)\n    print(i)",
        error_message="SyntaxError: expected ':'",
        error_type="SyntaxError",
    )

    assert context["topic"] == "control_flow"
    assert context["subtopic"] == "for_loop"
    assert "syntax_error" in context["knowledge_tags"]


def test_infer_learning_context_list_tuple():
    """List vs tuple questions should normalize to the data-structure taxonomy."""
    from app.utils.topic_taxonomy import infer_learning_context

    context = infer_learning_context(
        message="列表和元组的区别是什么？",
    )

    assert context["topic"] == "data_structures"
    assert context["subtopic"] == "list_tuple"


@pytest.mark.asyncio
async def test_coarse_retrieve_filters_personalized_and_prefers_subtopic():
    """Personalized summaries should be excluded and exact subtopic matches should rank first."""
    from app.services.retrieval_service import RetrievalService

    memory_store = type("MemoryStoreStub", (), {})()
    # coarse_retrieve returns empty to trigger fallback to get_user_memories
    memory_store.coarse_retrieve = AsyncMock(return_value=[])
    memory_store.get_user_memories = AsyncMock(return_value=[
        _memory(
            memory_id="m1",
            topic="data_structures",
            subtopic="list_tuple",
            agent_type="qa",
            intent="learning_qa",
            question_summary="列表和元组的区别",
            knowledge_tags=["data_structures", "list_tuple", "列表", "元组"],
        ),
        _memory(
            memory_id="m2",
            topic="data_structures",
            subtopic="dictionary",
            agent_type="qa",
            intent="learning_qa",
            question_summary="字典怎么遍历",
            knowledge_tags=["data_structures", "dictionary", "字典"],
        ),
        _memory(
            memory_id="m3",
            topic="data_structures",
            subtopic="list_tuple",
            agent_type="personalized",
            intent="personalized_summary",
            question_summary="总结列表和元组",
            knowledge_tags=["data_structures", "list_tuple"],
        ),
    ])
    vector_store = object()
    service = RetrievalService(memory_store=memory_store, vector_store=vector_store)

    results = await service.coarse_retrieve_for_personalized(
        user_id="u1",
        message="结合我之前的学习记录，总结一下列表和元组最容易混淆的点",
        topic="data_structures",
        subtopic="list_tuple",
        limit=10,
    )

    assert [r["memory_id"] for r in results] == ["m1", "m2"]
