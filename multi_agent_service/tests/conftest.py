"""Pytest configuration and fixtures."""
from datetime import datetime
import pytest
from unittest.mock import MagicMock, AsyncMock


@pytest.fixture
def mock_services():
    """Create mock services for testing."""
    services = {}

    # Mock embedding model
    embedding_model = MagicMock()
    embedding_model.aembed_query = AsyncMock(return_value=[0.1] * 1536)
    services['embedding_model'] = embedding_model

    # Mock session service
    session_service = MagicMock()
    session_service.init_db = AsyncMock()

    # Create a proper mock session object
    mock_session = MagicMock()
    mock_session.session_id = 'test_session'
    mock_session.user_id = 'test_user'
    mock_session.current_turn = 0
    mock_session.created_at = datetime.now()
    mock_session.updated_at = datetime.now()

    session_service.get_or_create_session = AsyncMock(return_value=mock_session)
    session_service.get_session = AsyncMock(return_value=mock_session)
    session_service.list_user_sessions = AsyncMock(return_value=[
        {
            "session_id": "test_session",
            "user_id": "test_user",
            "current_turn": 1,
            "created_at": mock_session.created_at,
            "updated_at": mock_session.updated_at,
            "title": "什么是Python？",
            "last_message": "什么是Python？",
            "last_agent_type": "qa",
        }
    ])
    session_service.get_session_history_detail = AsyncMock(return_value={
        "user_id": "test_user",
        "session_id": "test_session",
        "current_turn": 1,
        "created_at": mock_session.created_at,
        "updated_at": mock_session.updated_at,
        "interactions": [
            {
                "raw_id": "raw_test",
                "turn_id": 1,
                "user_query": "什么是Python？",
                "code_input": None,
                "error_input": None,
                "agent_type": "qa",
                "agent_answer": "Test answer",
                "created_at": mock_session.updated_at,
            }
        ],
    })
    session_service.get_session_history = AsyncMock(return_value=[])
    session_service.increment_turn = AsyncMock(return_value=1)
    session_service.get_current_turn = AsyncMock(return_value=0)
    session_service.health_check = AsyncMock(return_value=True)
    services['session_service'] = session_service

    # Mock raw store service
    raw_store = MagicMock()
    raw_store.init_db = AsyncMock()
    raw_store.save_interaction = AsyncMock()
    services['raw_store_service'] = raw_store

    # Mock memory store service
    memory_store = MagicMock()
    memory_store.init_db = AsyncMock()
    memory_store.coarse_retrieve = AsyncMock(return_value=[])
    memory_store.get_user_memories = AsyncMock(return_value=[])
    memory_store.save_memory = AsyncMock()
    services['memory_store_service'] = memory_store

    # Mock vector store service
    vector_store = MagicMock()
    vector_store.init_index = AsyncMock()
    vector_store.search_in_candidates = AsyncMock(return_value=[])
    vector_store.index_memory = AsyncMock()
    vector_store.health_check = MagicMock(return_value={
        "vector_count": 0,
        "document_count": 0,
        "index_path": "/tmp/test_vector_index",
    })
    services['vector_store_service'] = vector_store

    # Mock rerank service
    rerank_service = MagicMock()
    rerank_service.rerank = MagicMock(return_value=[])
    services['rerank_service'] = rerank_service

    # Mock retrieval service
    retrieval_service = MagicMock()
    retrieval_service.coarse_retrieve_for_personalized = AsyncMock(return_value=[])
    services['retrieval_service'] = retrieval_service

    # Mock agents
    analyzer_agent = MagicMock()
    analyzer_agent.analyze = AsyncMock(return_value={
        'intent': 'learning_qa',
        'selected_agent': 'qa',
        'topic': 'python',
        'subtopic': None,
        'error_type': None,
    })
    services['analyzer_agent'] = analyzer_agent

    qa_agent = MagicMock()
    qa_agent.answer = AsyncMock(return_value={
        'answer': 'Test answer',
        'detail': {'context_used': 'current_session'},
    })
    services['qa_agent'] = qa_agent

    debug_agent = MagicMock()
    debug_agent.debug = AsyncMock(return_value={
        'answer': 'Debug answer',
        'detail': {},
    })
    services['debug_agent'] = debug_agent

    hint_agent = MagicMock()
    hint_agent.generate_hint = AsyncMock(return_value={
        'answer': 'Hint answer',
        'detail': {},
    })
    services['hint_agent'] = hint_agent

    personalized_agent = MagicMock()
    personalized_agent.summarize = AsyncMock(return_value={
        'answer': 'Personalized answer',
        'detail': {},
    })
    services['personalized_agent'] = personalized_agent

    return services
