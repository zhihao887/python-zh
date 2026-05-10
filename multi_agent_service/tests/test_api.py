"""API tests."""
import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock


@pytest.mark.asyncio
async def test_health_endpoint(mock_services):
    """Test health endpoint with mock services injected."""
    from app.api.routes import set_graph_runner, set_services

    # Inject mock services (matching how other tests set up)
    set_graph_runner(None)  # graph not ready yet
    set_services(mock_services)  # services are configured

    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        # With graph=None and mock services, status should be unhealthy
        # (graph is required for healthy status)
        assert data["status"] == "unhealthy"
        assert "checks" in data


@pytest.mark.asyncio
async def test_health_endpoint_all_ready(mock_services):
    """Test health endpoint when all components are ready."""
    from app.api.routes import set_graph_runner, set_services
    from app.graph.builder import create_graph_with_services

    # Set up graph with mock services (simulating fully initialized state)
    runner = create_graph_with_services(mock_services)
    set_graph_runner(runner)
    set_services(mock_services)

    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        # Graph is ready, DB health check returns True from mock
        assert data["status"] == "healthy"
        assert data["checks"]["graph"] == "ready"
        assert data["checks"]["database"] == "ready"


@pytest.mark.asyncio
async def test_chat_endpoint_qa(mock_services):
    """Test chat endpoint with QA agent."""
    from app.api.routes import set_graph_runner
    from app.graph.builder import create_graph_with_services

    # Set up graph with mock services
    runner = create_graph_with_services(mock_services)
    set_graph_runner(runner)

    # We need to create a minimal app for testing without lifespan
    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.post("/agent/chat", json={
            "user_id": "test_user",
            "message": "什么是Python？",
            "code": None,
            "error_message": None,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["agent_type"] == "qa"
        assert data["intent"] == "learning_qa"
        assert data["answer"].startswith("【学习问答】")
        assert set(data["detail"].keys()) == {
            "title",
            "summary",
            "sections",
            "key_points",
            "next_steps",
            "code",
            "metadata",
        }


@pytest.mark.asyncio
async def test_chat_endpoint_debug(mock_services):
    """Test chat endpoint with debug agent."""
    from app.api.routes import set_graph_runner
    from app.graph.builder import create_graph_with_services

    # Configure mock for debug
    mock_services["analyzer_agent"].analyze = AsyncMock(return_value={
        "intent": "code_debug",
        "selected_agent": "debug",
        "topic": "python",
        "subtopic": None,
        "error_type": "SyntaxError",
    })

    runner = create_graph_with_services(mock_services)
    set_graph_runner(runner)

    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.post("/agent/chat", json={
            "user_id": "test_user",
            "message": "我的代码报错了",
            "code": "for i in range(5)\nprint(i)",
            "error_message": "SyntaxError: expected ':'",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["agent_type"] == "debug"
        assert data["answer"].startswith("【代码调试】")
        assert set(data["detail"].keys()) == {
            "title",
            "summary",
            "sections",
            "key_points",
            "next_steps",
            "code",
            "metadata",
        }


@pytest.mark.asyncio
async def test_chat_endpoint_continues_existing_session(mock_services):
    """Chat endpoint should accept a session_id to continue a selected history."""
    from app.api.routes import set_graph_runner, set_services
    from app.graph.builder import create_graph_with_services

    runner = create_graph_with_services(mock_services)
    set_graph_runner(runner)
    set_services(mock_services)

    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.post("/agent/chat", json={
            "user_id": "test_user",
            "session_id": "test_session",
            "message": "继续刚才的话题",
            "code": None,
            "error_message": None,
        })

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["session_id"] == "test_session"
    mock_services["session_service"].get_session.assert_awaited_with(
        "test_session",
        user_id="test_user",
    )


@pytest.mark.asyncio
async def test_chat_endpoint_rejects_unknown_session(mock_services):
    """Chat endpoint should reject a session_id that does not belong to the user."""
    from app.api.routes import set_graph_runner, set_services
    from app.graph.builder import create_graph_with_services

    mock_services["session_service"].get_session = AsyncMock(return_value=None)
    runner = create_graph_with_services(mock_services)
    set_graph_runner(runner)
    set_services(mock_services)

    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.post("/agent/chat", json={
            "user_id": "test_user",
            "session_id": "missing_session",
            "message": "继续刚才的话题",
        })

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_user_sessions_endpoint(mock_services):
    """Java backend can fetch a user's historical session list."""
    from app.api.routes import set_services

    set_services(mock_services)

    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.get("/users/test_user/sessions")

    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == "test_user"
    assert data["sessions"][0]["session_id"] == "test_session"
    assert data["sessions"][0]["title"] == "什么是Python？"


@pytest.mark.asyncio
async def test_get_session_history_endpoint(mock_services):
    """Java backend can fetch the full turn history of one selected session."""
    from app.api.routes import set_services

    set_services(mock_services)

    from fastapi import FastAPI
    from app.api.routes import router

    test_app = FastAPI()
    test_app.include_router(router)

    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as client:
        response = await client.get("/users/test_user/sessions/test_session")

    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == "test_session"
    assert data["interactions"][0]["raw_id"] == "raw_test"
    assert data["interactions"][0]["agent_answer"] == "Test answer"
