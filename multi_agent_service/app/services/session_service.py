"""会话服务。"""
from typing import List, Dict, Any

from app.repositories.session_repository import SessionRepository
from app.repositories.raw_repository import RawRepository
from app.schemas.storage import RawInteraction, SessionRecord


class SessionService:
    """会话管理服务。"""

    def __init__(self):
        self.session_repo = SessionRepository()
        self.raw_repo = RawRepository()

    async def init_db(self):
        """初始化数据库。"""
        await self.session_repo.init_db()
        await self.raw_repo.init_db()

    async def get_or_create_session(self, user_id: str) -> SessionRecord:
        """获取或创建用户的活跃会话。"""
        return await self.session_repo.get_or_create_session(user_id)

    async def get_session(self, session_id: str, user_id: str | None = None) -> SessionRecord | None:
        """获取指定会话，可选校验用户归属。"""
        return await self.session_repo.get_by_session_id(session_id, user_id=user_id)

    async def list_user_sessions(self, user_id: str) -> List[Dict[str, Any]]:
        """获取用户会话列表，并附带用于历史列表展示的标题和最后一条消息。"""
        sessions = await self.session_repo.list_by_user_id(user_id)
        summaries: List[Dict[str, Any]] = []

        for session in sessions:
            interactions = await self.raw_repo.get_by_session_id(session.session_id)
            first_turn = interactions[0] if interactions else None
            last_turn = interactions[-1] if interactions else None
            title = self._build_session_title(first_turn)
            summaries.append(
                {
                    "session_id": session.session_id,
                    "user_id": session.user_id,
                    "current_turn": session.current_turn,
                    "created_at": session.created_at,
                    "updated_at": session.updated_at,
                    "title": title,
                    "last_message": last_turn.user_query if last_turn else None,
                    "last_agent_type": last_turn.agent_type if last_turn else None,
                }
            )

        return summaries

    async def get_session_history_detail(self, user_id: str, session_id: str) -> Dict[str, Any] | None:
        """获取用户某个会话的完整历史详情。"""
        session = await self.get_session(session_id, user_id=user_id)
        if not session:
            return None

        interactions = await self.raw_repo.get_by_session_id(session_id)
        return {
            "user_id": session.user_id,
            "session_id": session.session_id,
            "current_turn": session.current_turn,
            "created_at": session.created_at,
            "updated_at": session.updated_at,
            "interactions": [
                {
                    "raw_id": i.raw_id,
                    "turn_id": i.turn_id,
                    "user_query": i.user_query,
                    "code_input": i.code_input,
                    "error_input": i.error_input,
                    "agent_type": i.agent_type,
                    "agent_answer": i.agent_answer,
                    "created_at": i.created_at,
                }
                for i in interactions
            ],
        }

    async def get_session_history(self, session_id: str) -> List[Dict[str, Any]]:
        """
        获取会话的完整对话历史。
        返回轮次字典列表。
        """
        interactions = await self.raw_repo.get_by_session_id(session_id)
        return [
            {
                "turn_id": i.turn_id,
                "user_query": i.user_query,
                "code_input": i.code_input,
                "error_input": i.error_input,
                "agent_type": i.agent_type,
                "agent_answer": i.agent_answer,
            }
            for i in interactions
        ]

    def _build_session_title(self, first_turn: RawInteraction | None) -> str:
        """从第一轮用户问题生成会话标题。"""
        if not first_turn:
            return "新对话"

        query = " ".join(first_turn.user_query.split())
        if len(query) <= 30:
            return query
        return f"{query[:30]}..."

    async def increment_turn(self, session_id: str) -> int:
        """递增轮次并返回新轮次编号。"""
        return await self.session_repo.increment_turn(session_id)

    async def get_current_turn(self, session_id: str) -> int:
        """获取会话的当前轮次编号。"""
        return await self.session_repo.get_current_turn(session_id)

    async def health_check(self) -> bool:
        """
        健康检查：验证数据库连接可用。
        通过尝试连接数据库并执行一次轻量查询来确认。
        """
        return await self.session_repo.health_check()
