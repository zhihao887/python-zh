"""原始存储服务。"""
from datetime import datetime

from app.repositories.raw_repository import RawRepository
from app.schemas.storage import RawInteraction
from app.utils.ids import generate_raw_id


class RawStoreService:
    """原始交互存储服务。"""

    def __init__(self):
        self.repo = RawRepository()

    async def init_db(self):
        """初始化数据库。"""
        await self.repo.init_db()

    async def save_interaction(
        self,
        user_id: str,
        session_id: str,
        turn_id: int,
        user_query: str,
        agent_type: str,
        agent_answer: str,
        code_input: str | None = None,
        error_input: str | None = None,
        raw_id: str | None = None,
    ) -> RawInteraction:
        """
        保存原始交互单元。
        所有字段按设计文档 5.1 节要求分开存储。
        """
        raw_id = raw_id or generate_raw_id()
        interaction = RawInteraction(
            raw_id=raw_id,
            user_id=user_id,
            session_id=session_id,
            turn_id=turn_id,
            user_query=user_query,
            code_input=code_input,
            error_input=error_input,
            agent_type=agent_type,
            agent_answer=agent_answer,
            created_at=datetime.now(),
        )
        await self.repo.save(interaction)
        return interaction

    async def get_session_interactions(self, session_id: str):
        """获取会话的所有交互记录。"""
        return await self.repo.get_by_session_id(session_id)

    async def get_user_interactions(self, user_id: str):
        """获取用户的所有交互记录（跨会话）。"""
        return await self.repo.get_by_user_id(user_id)

    async def get_interaction_by_raw_id(self, raw_id: str):
        """根据 raw_id 获取单条交互记录。"""
        return await self.repo.get_by_raw_id(raw_id)
