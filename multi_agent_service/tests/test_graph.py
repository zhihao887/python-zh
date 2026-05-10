"""Graph tests."""
import pytest
from unittest.mock import AsyncMock


def test_router_node():
    """Test router node routing logic."""
    from app.graph.router import router_node

    assert router_node({"selected_agent": "qa"}) == "qa"
    assert router_node({"selected_agent": "debug"}) == "debug"
    assert router_node({"selected_agent": "hint"}) == "hint"
    assert router_node({"selected_agent": "personalized"}) == "personalized"
    assert router_node({"selected_agent": "unknown"}) == "qa"  # default


def test_analyzer_fallback():
    """Test analyzer fallback logic."""
    from app.agents.analyzer_agent import AnalyzerAgent

    agent = AnalyzerAgent()

    # Test debug detection
    result = agent._fallback_analysis(
        message="我的代码报错了",
        code="for i in range(5)",
        error_message="SyntaxError",
    )
    assert result["selected_agent"] == "debug"
    assert result["intent"] == "code_debug"

    # Test hint detection
    result = agent._fallback_analysis(
        message="这个练习卡住了",
        code=None,
        error_message=None,
    )
    assert result["selected_agent"] == "hint"
    assert result["intent"] == "exercise_hint"

    # Test default QA
    result = agent._fallback_analysis(
        message="什么是Python？",
        code=None,
        error_message=None,
    )
    assert result["selected_agent"] == "qa"
    assert result["intent"] == "learning_qa"


@pytest.mark.asyncio
async def test_init_context_node(mock_services):
    """Test init context node."""
    from app.graph.nodes.init_context import init_context_node

    state = {"user_id": "test_user", "current_session_id": ""}
    result = await init_context_node(state, mock_services)

    assert "current_session_id" in result
    assert "current_session_history" in result
    # Note: turn_id is no longer returned here - it's now set in persist_node
    # to avoid consuming turn on failed requests


@pytest.mark.asyncio
async def test_analyzer_node(mock_services):
    """Test analyzer node."""
    from app.graph.nodes.analyzer import analyzer_node

    state = {
        "user_id": "test_user",
        "message": "什么是Python？",
        "code": None,
        "error_message": None,
        "current_session_history": [],
        "trace": {},
    }
    result = await analyzer_node(state, mock_services)

    assert "intent" in result
    assert "selected_agent" in result


@pytest.mark.asyncio
async def test_qa_node(mock_services):
    """Test QA node."""
    from app.graph.nodes.qa import qa_node

    state = {
        "message": "什么是Python？",
        "current_session_history": [],
        "trace": {"used_agents": []},
    }
    result = await qa_node(state, mock_services)

    assert "final_answer" in result
    assert "trace" in result


@pytest.mark.asyncio
async def test_persist_node_uses_consistent_ids(mock_services):
    """Persist node should reuse the same IDs across storage layers and vector index."""
    from unittest.mock import patch
    from app.graph.nodes.persist import persist_node

    mock_services["vector_store_service"].index_memory = AsyncMock()

    state = {
        "user_id": "test_user",
        "current_session_id": "test_session",
        "turn_id": 1,
        "selected_agent": "qa",
        "final_answer": "Python是一种编程语言。",
        "intent": "learning_qa",
        "topic": "python",
        "message": "什么是Python？",
        "code": None,
        "error_message": None,
        "trace": {},
    }

    with patch("app.graph.nodes.persist.generate_raw_id", return_value="raw_fixed"), patch(
        "app.graph.nodes.persist.generate_memory_id", return_value="mem_fixed"
    ):
        result = await persist_node(state, mock_services)

    assert mock_services["raw_store_service"].save_interaction.await_args.kwargs["raw_id"] == "raw_fixed"
    assert mock_services["memory_store_service"].save_memory.await_args.kwargs["raw_id"] == "raw_fixed"
    assert mock_services["memory_store_service"].save_memory.await_args.kwargs["memory_id"] == "mem_fixed"
    assert mock_services["vector_store_service"].index_memory.await_args.kwargs["memory_id"] == "mem_fixed"
    assert result["raw_id"] == "raw_fixed"
    assert result["memory_id"] == "mem_fixed"


@pytest.mark.asyncio
async def test_persist_node_does_not_increment_turn_on_failure(mock_services):
    """Persist should not consume a turn when persistence fails before completion."""
    from app.graph.nodes.persist import persist_node

    mock_services["raw_store_service"].save_interaction = AsyncMock(side_effect=RuntimeError("db failed"))

    state = {
        "user_id": "test_user",
        "current_session_id": "test_session",
        "selected_agent": "qa",
        "final_answer": "answer",
        "intent": "learning_qa",
        "topic": "python",
        "message": "什么是Python？",
        "code": None,
        "error_message": None,
        "trace": {},
    }

    with pytest.raises(RuntimeError):
        await persist_node(state, mock_services)

    mock_services["session_service"].increment_turn.assert_not_awaited()


@pytest.mark.asyncio
async def test_persist_node_skips_memory_and_vector_for_personalized(mock_services):
    """Personalized summaries should only be stored in raw history."""
    from app.graph.nodes.persist import persist_node

    state = {
        "user_id": "test_user",
        "current_session_id": "test_session",
        "selected_agent": "personalized",
        "final_answer": "这是个性化总结",
        "intent": "personalized_summary",
        "topic": "python",
        "message": "总结一下我的薄弱点",
        "code": None,
        "error_message": None,
        "trace": {},
    }

    result = await persist_node(state, mock_services)

    mock_services["raw_store_service"].save_interaction.assert_awaited_once()
    mock_services["memory_store_service"].save_memory.assert_not_awaited()
    mock_services["vector_store_service"].index_memory.assert_not_awaited()
    mock_services["session_service"].increment_turn.assert_awaited_once()
    assert result["memory_id"] == ""
