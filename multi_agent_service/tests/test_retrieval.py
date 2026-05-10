"""Retrieval tests."""
import pytest
from datetime import datetime


def test_rerank_service_topic_score():
    """Test topic scoring."""
    from app.services.rerank_service import RerankService

    service = RerankService()

    # Exact match
    assert service.calculate_topic_score("python", "python") == 1.0

    # Partial match
    assert service.calculate_topic_score("python", "python basics") == 0.5

    # No match
    assert service.calculate_topic_score("java", "python") == 0.0


def test_rerank_service_error_score():
    """Test error type scoring."""
    from app.services.rerank_service import RerankService

    service = RerankService()

    # Exact match
    assert service.calculate_error_score("SyntaxError", "SyntaxError") == 1.0

    # No match
    assert service.calculate_error_score("TypeError", "SyntaxError") == 0.0

    # None inputs
    assert service.calculate_error_score(None, "SyntaxError") == 0.0


def test_rerank_service_agent_score():
    """Test agent type scoring."""
    from app.services.rerank_service import RerankService

    service = RerankService()

    assert service.calculate_agent_score("debug", "debug") == 1.0
    assert service.calculate_agent_score("qa", "debug") == 0.0


def test_rerank_service_time_score():
    """Test time decay scoring."""
    from app.services.rerank_service import RerankService
    from app.utils.time import get_current_time

    service = RerankService()

    # Recent = high score
    recent = get_current_time()
    assert service.calculate_time_score(recent) > 0.9

    # Old = low score
    old = datetime(2020, 1, 1)
    score = service.calculate_time_score(old)
    assert 0 <= score <= 1


def test_rerank_service_status_score():
    """Test problem status scoring."""
    from app.services.rerank_service import RerankService

    service = RerankService()

    # Unsolved = high value for learning
    assert service.calculate_status_score("unsolved", "weak") > 0.5

    # Solved = low value
    score = service.calculate_status_score("solved", "good")
    assert score < 0.5


def test_rerank_service_rerank():
    """Test full reranking."""
    from app.services.rerank_service import RerankService

    service = RerankService()

    items = [
        {
            "memory_id": "1",
            "topic": "python",
            "agent_type": "qa",
            "error_type": None,
            "problem_status": "solved",
            "mastery_signal": "good",
            "created_at": datetime.now().isoformat(),
        },
        {
            "memory_id": "2",
            "topic": "python",
            "agent_type": "debug",
            "error_type": "SyntaxError",
            "problem_status": "unsolved",
            "mastery_signal": "weak",
            "created_at": datetime.now().isoformat(),
        },
    ]

    semantic_scores = [0.9, 0.8]

    reranked = service.rerank(
        retrieved_items=items,
        query_topic="python",
        query_subtopic=None,
        query_agent="debug",
        query_error="SyntaxError",
        semantic_scores=semantic_scores,
    )

    assert len(reranked) == 2
    assert "rerank_score" in reranked[0]
    assert "score_breakdown" in reranked[0]

    # The unsolved/weak one should score higher due to status weight
    unsolved_weak_score = next(
        r["rerank_score"] for r in reranked if r["memory_id"] == "2"
    )
    solved_good_score = next(
        r["rerank_score"] for r in reranked if r["memory_id"] == "1"
    )
    assert unsolved_weak_score > solved_good_score


def test_rerank_service_subtopic_priority():
    """Exact subtopic match should improve topic score."""
    from app.services.rerank_service import RerankService

    service = RerankService()

    exact_subtopic = service.calculate_topic_score(
        "data_structures",
        "data_structures",
        "list_tuple",
        "list_tuple",
    )
    same_topic_only = service.calculate_topic_score(
        "data_structures",
        "data_structures",
        "dictionary",
        "list_tuple",
    )

    assert exact_subtopic > same_topic_only
