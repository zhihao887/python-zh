"""Storage tests."""
import pytest
import numpy as np
from datetime import datetime
from unittest.mock import MagicMock


def test_raw_interaction_model():
    """Test RawInteraction model."""
    from app.schemas.storage import RawInteraction

    interaction = RawInteraction(
        raw_id="raw_123",
        user_id="user_1",
        session_id="sess_456",
        turn_id=1,
        user_query="什么是Python？",
        code_input=None,
        error_input=None,
        agent_type="qa",
        agent_answer="Python是一种编程语言。",
        created_at=datetime.now(),
    )

    assert interaction.raw_id == "raw_123"
    assert interaction.user_id == "user_1"
    assert interaction.user_query == "什么是Python？"
    assert interaction.code_input is None


def test_structured_memory_model():
    """Test StructuredMemory model."""
    from app.schemas.storage import StructuredMemory

    memory = StructuredMemory(
        memory_id="mem_123",
        user_id="user_1",
        session_id="sess_456",
        raw_id="raw_789",
        topic="python",
        subtopic="basics",
        agent_type="qa",
        intent="learning_qa",
        error_type=None,
        knowledge_tags=["programming", "python"],
        question_summary="什么是Python",
        answer_summary="Python是一种高级编程语言",
        problem_status="solved",
        mastery_signal="good",
        created_at=datetime.now(),
    )

    assert memory.topic == "python"
    assert memory.knowledge_tags == ["programming", "python"]
    assert memory.problem_status == "solved"


def test_session_record_model():
    """Test SessionRecord model."""
    from app.schemas.storage import SessionRecord

    session = SessionRecord(
        session_id="sess_123",
        user_id="user_1",
        current_turn=5,
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )

    assert session.current_turn == 5


def test_vector_document_model():
    """Test VectorDocument model."""
    from app.schemas.storage import VectorDocument

    doc = VectorDocument(
        doc_id="vec_123",
        text="用户问题: 什么是Python\n回答: Python是一种编程语言",
        metadata={"topic": "python"},
    )

    assert doc.doc_id == "vec_123"
    assert "topic" in doc.metadata


def test_id_generation():
    """Test ID generation utilities."""
    from app.utils.ids import generate_raw_id, generate_memory_id, generate_session_id

    raw_id = generate_raw_id()
    assert raw_id.startswith("raw_")
    assert len(raw_id) > 4

    memory_id = generate_memory_id()
    assert memory_id.startswith("mem_")

    session_id = generate_session_id()
    assert session_id.startswith("sess_")


def test_time_utilities():
    """Test time utilities."""
    from app.utils.time import time_decay_score, get_current_time

    # Current time should give high score
    now = get_current_time()
    score = time_decay_score(now)
    assert score == 1.0

    # Very old should give low score
    from datetime import timedelta
    old = now - timedelta(days=365)
    score = time_decay_score(old)
    assert score < 0.1


def test_text_utilities():
    """Test text utilities."""
    from app.utils.text import truncate_text, build_vector_text, summarize_for_storage

    # Truncate
    long_text = "a" * 1000
    truncated = truncate_text(long_text, 100)
    assert len(truncated) == 100
    assert truncated.endswith("...")

    # Build vector text
    text = build_vector_text(
        question_summary="什么是Python",
        code_input="print('hello')",
        error_input=None,
        answer_summary="Python是一种编程语言",
        topic="python",
        knowledge_tags=["编程", "语言"],
    )
    assert "用户问题摘要: 什么是Python" in text
    assert "用户代码: print('hello')" in text
    assert "主题: python" in text


@pytest.mark.asyncio
async def test_vector_store_service_indexes_memory_with_trace_metadata():
    """Test indexed memory keeps traceable IDs in vector metadata."""
    from app.services.vector_store_service import VectorStoreService

    service = VectorStoreService()
    service.repo.add_document = MagicMock()

    embedding = np.array([0.1, 0.2], dtype=np.float32)

    await service.index_memory(
        memory_id="mem_123",
        raw_id="raw_456",
        question_summary="什么是Python",
        code_input=None,
        error_input=None,
        answer_summary="Python是一种编程语言",
        topic="python",
        knowledge_tags=["编程"],
        embedding=embedding,
    )

    doc = service.repo.add_document.call_args.args[0]
    stored_embedding = service.repo.add_document.call_args.args[1]

    assert doc.doc_id == "mem_123"
    assert doc.metadata["memory_id"] == "mem_123"
    assert doc.metadata["raw_id"] == "raw_456"
    assert stored_embedding is embedding
