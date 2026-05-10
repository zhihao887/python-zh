"""Local integration tests without mocked storage or retrieval layers."""
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest


def _patch_storage(monkeypatch, tmp_path: Path) -> None:
    db_path = tmp_path / "integration.db"
    vector_dir = tmp_path / "vector_index"
    vector_dir.mkdir(parents=True, exist_ok=True)
    db_url = f"sqlite+aiosqlite:///{db_path}"

    import app.repositories.raw_repository as raw_repository
    import app.repositories.memory_repository as memory_repository
    import app.repositories.session_repository as session_repository
    import app.repositories.vector_repository as vector_repository

    monkeypatch.setattr(raw_repository, "DATABASE_URL", db_url)
    monkeypatch.setattr(memory_repository, "DATABASE_URL", db_url)
    monkeypatch.setattr(session_repository, "DATABASE_URL", db_url)
    monkeypatch.setattr(vector_repository, "VECTOR_INDEX_PATH", vector_dir)


@pytest.mark.asyncio
async def test_embedding_service_local_backend():
    """Embedding service should provide deterministic local vectors when remote config is absent."""
    from app.services.embedding_service import EmbeddingService

    service = EmbeddingService()
    service.remote_enabled = False
    service.remote_embeddings = None

    vector = await service.aembed_query("Python for循环报错怎么修复")

    assert len(vector) == service.local_dimension
    assert service.backend == "local"
    assert any(value != 0 for value in vector)


@pytest.mark.asyncio
async def test_graph_persist_and_personalized_retrieval_local(monkeypatch, tmp_path):
    """The graph should persist a real record and retrieve it through the personalized path."""
    _patch_storage(monkeypatch, tmp_path)

    from app.graph.builder import create_graph_with_services
    from app.services.embedding_service import EmbeddingService
    from app.services.memory_store_service import MemoryStoreService
    from app.services.raw_store_service import RawStoreService
    from app.services.retrieval_service import RetrievalService
    from app.services.rerank_service import RerankService
    from app.services.session_service import SessionService
    from app.services.vector_store_service import VectorStoreService

    embedding_service = EmbeddingService()
    embedding_service.remote_enabled = False
    embedding_service.remote_embeddings = None

    session_service = SessionService()
    raw_store_service = RawStoreService()
    memory_store_service = MemoryStoreService()
    vector_store_service = VectorStoreService()
    rerank_service = RerankService()
    retrieval_service = RetrievalService(
        memory_store=memory_store_service,
        vector_store=vector_store_service,
    )

    await session_service.init_db()
    await raw_store_service.init_db()
    await memory_store_service.init_db()
    await vector_store_service.init_index()

    analyzer_agent = MagicMock()
    analyzer_agent.analyze = AsyncMock(
        side_effect=[
            {
                "intent": "learning_qa",
                "selected_agent": "qa",
                "topic": "python",
                "subtopic": "loop",
                "error_type": None,
            },
            {
                "intent": "personalized_summary",
                "selected_agent": "personalized",
                "topic": "python",
                "subtopic": "loop",
                "error_type": None,
            },
        ]
    )

    qa_agent = MagicMock()
    qa_agent.answer = AsyncMock(
        return_value={
            "answer": "for循环需要在末尾加冒号，然后缩进循环体。",
            "detail": {
                "explanation": "Python 的 for 语句必须以冒号结尾。",
                "example_code": "for i in range(5):\n    print(i)",
                "key_points": ["末尾需要冒号", "循环体需要缩进"],
            },
        }
    )

    personalized_agent = MagicMock()
    personalized_agent.summarize = AsyncMock(
        return_value={
            "answer": "你之前主要卡在 for 语句的语法细节，这次可以重点记住冒号和缩进。",
            "detail": {
                "summary": "历史上你对 for 循环语法有过一次典型错误。",
                "relevant_past": [],
                "weakness_areas": ["python"],
                "suggestions": ["多练习基础语法题"],
            },
        }
    )

    services = {
        "embedding_model": embedding_service,
        "session_service": session_service,
        "raw_store_service": raw_store_service,
        "memory_store_service": memory_store_service,
        "vector_store_service": vector_store_service,
        "rerank_service": rerank_service,
        "retrieval_service": retrieval_service,
        "analyzer_agent": analyzer_agent,
        "qa_agent": qa_agent,
        "debug_agent": MagicMock(debug=AsyncMock(return_value={"answer": "", "detail": {}})),
        "hint_agent": MagicMock(generate_hint=AsyncMock(return_value={"answer": "", "detail": {}})),
        "personalized_agent": personalized_agent,
    }

    runner = create_graph_with_services(services)

    qa_result = await runner.ainvoke(
        {
            "user_id": "integration_user",
            "message": "Python 的 for 循环为什么要加冒号？",
            "code": None,
            "error_message": None,
            "current_session_id": "",
            "current_session_history": [],
            "intent": "",
            "selected_agent": "",
            "raw_id": "",
            "memory_id": "",
            "structured_candidates": [],
            "retrieved_histories": [],
            "final_answer": "",
            "final_detail": {},
            "trace": {},
        }
    )

    memories = await memory_store_service.get_user_memories("integration_user")
    assert len(memories) == 1
    assert memories[0].question_summary
    assert memories[0].knowledge_tags

    personalized_result = await runner.ainvoke(
        {
            "user_id": "integration_user",
            "message": "结合我之前的学习记录，总结一下 for 循环这部分的薄弱点",
            "code": None,
            "error_message": None,
            "current_session_id": "",
            "current_session_history": [],
            "intent": "",
            "selected_agent": "",
            "raw_id": "",
            "memory_id": "",
            "structured_candidates": [],
            "retrieved_histories": [],
            "final_answer": "",
            "final_detail": {},
            "trace": {},
        }
    )

    memories_after = await memory_store_service.get_user_memories("integration_user")

    assert qa_result["final_answer"].startswith("for循环")
    assert personalized_result["final_answer"].startswith("你之前主要卡在")
    assert personalized_result["final_detail"]["weakness_areas"] == ["python"]
    assert len(memories_after) == 1
