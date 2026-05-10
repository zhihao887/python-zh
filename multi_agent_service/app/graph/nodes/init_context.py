"""LangGraph 初始化上下文节点"""
from typing import Dict, Any, Union
from app.services.session_service import SessionService
from pydantic import BaseModel


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def init_context_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    初始化用户上下文。
    - 获取或创建当前 session_id
    - 读取当前会话历史
    - 初始化状态值

    注意：Turn 编号在 persist_node 中更新，以避免请求失败时仍消耗轮次。
    """
    session_service: SessionService = services["session_service"]

    user_id = get_state_value(state, "user_id", "")
    current_session_id = get_state_value(state, "current_session_id", "")

    # Get or create session. When a session ID is provided, continue that exact
    # historical session instead of falling back to the latest active session.
    if current_session_id:
        session = await session_service.get_session(current_session_id, user_id=user_id)
        if not session:
            raise ValueError("Session not found for user")
    else:
        session = await session_service.get_or_create_session(user_id)

    current_session_id = session.session_id

    # Get session history
    history = await session_service.get_session_history(current_session_id)

    return {
        "current_session_id": current_session_id,
        "current_session_history": history,
        "trace": {"used_agents": []},
    }
