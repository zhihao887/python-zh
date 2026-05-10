"""记忆存储服务。"""
from datetime import datetime
from typing import List, Optional

from app.repositories.memory_repository import MemoryRepository
from app.schemas.storage import StructuredMemory
from app.utils.ids import generate_memory_id


class MemoryStoreService:
    """结构化记忆存储服务。"""

    def __init__(self):
        self.repo = MemoryRepository()

    async def init_db(self):
        """初始化数据库。"""
        await self.repo.init_db()

    async def save_memory(
        self,
        user_id: str,
        session_id: str,
        raw_id: str,
        topic: str,
        agent_type: str,
        intent: str,
        question_summary: str,
        answer_summary: str,
        subtopic: Optional[str] = None,
        error_type: Optional[str] = None,
        knowledge_tags: Optional[List[str]] = None,
        problem_status: str = "unknown",
        mastery_signal: str = "unknown",
        memory_id: Optional[str] = None,
    ) -> StructuredMemory:
        """
        保存结构化记忆记录。
        按设计文档 5.2 节要求与 raw_id 关联。
        """
        memory_id = memory_id or generate_memory_id()
        memory = StructuredMemory(
            memory_id=memory_id,
            user_id=user_id,
            session_id=session_id,
            raw_id=raw_id,
            topic=topic,
            subtopic=subtopic,
            agent_type=agent_type,
            intent=intent,
            error_type=error_type,
            knowledge_tags=knowledge_tags or [],
            question_summary=question_summary,
            answer_summary=answer_summary,
            problem_status=problem_status,
            mastery_signal=mastery_signal,
            created_at=datetime.now(),
        )
        await self.repo.save(memory)
        return memory

    async def coarse_retrieve(
        self,
        user_id: str,
        topic: Optional[str] = None,
        agent_type: Optional[str] = None,
        error_type: Optional[str] = None,
        limit: int = 50,
    ) -> List[StructuredMemory]:
        """
        阶段1检索：结构化粗检索。
        返回用户的候选记忆。
        """
        return await self.repo.coarse_retrieve(
            user_id=user_id,
            topic=topic,
            agent_type=agent_type,
            error_type=error_type,
            limit=limit,
        )

    async def get_user_memories(self, user_id: str) -> List[StructuredMemory]:
        """获取用户的所有记忆（跨会话）。"""
        return await self.repo.get_by_user_id(user_id)
