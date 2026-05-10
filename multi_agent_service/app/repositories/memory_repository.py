"""结构化记忆存储库。"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, Text, Integer, DateTime, select, and_
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.schemas.storage import StructuredMemory
from app.config import DATABASE_URL

Base = declarative_base()


class StructuredMemoryTable(Base):
    """结构化记忆表模型。"""
    __tablename__ = "structured_memories"

    memory_id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    session_id = Column(String, nullable=False, index=True)
    raw_id = Column(String, nullable=False, index=True)
    topic = Column(String, nullable=False, index=True)
    subtopic = Column(String, nullable=True)
    agent_type = Column(String, nullable=False, index=True)
    intent = Column(String, nullable=False, index=True)
    error_type = Column(String, nullable=True)
    knowledge_tags = Column(Text, nullable=False)  # JSON string
    question_summary = Column(Text, nullable=False)
    answer_summary = Column(Text, nullable=False)
    problem_status = Column(String, default="unknown")
    mastery_signal = Column(String, default="unknown")
    created_at = Column(DateTime, default=datetime.now)


class MemoryRepository:
    """结构化记忆存储库。"""

    def __init__(self):
        self.engine = create_async_engine(DATABASE_URL, echo=False)
        self.async_session_maker = async_sessionmaker(self.engine, expire_on_commit=False)

    async def init_db(self):
        """初始化数据库表。"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def save(self, memory: StructuredMemory) -> None:
        """保存结构化记忆。"""
        import json
        async with self.async_session_maker() as session:
            record = StructuredMemoryTable(
                memory_id=memory.memory_id,
                user_id=memory.user_id,
                session_id=memory.session_id,
                raw_id=memory.raw_id,
                topic=memory.topic,
                subtopic=memory.subtopic,
                agent_type=memory.agent_type,
                intent=memory.intent,
                error_type=memory.error_type,
                knowledge_tags=json.dumps(memory.knowledge_tags),
                question_summary=memory.question_summary,
                answer_summary=memory.answer_summary,
                problem_status=memory.problem_status,
                mastery_signal=memory.mastery_signal,
                created_at=memory.created_at,
            )
            session.add(record)
            await session.commit()

    async def coarse_retrieve(
        self,
        user_id: str,
        topic: Optional[str] = None,
        agent_type: Optional[str] = None,
        error_type: Optional[str] = None,
        limit: int = 50
    ) -> List[StructuredMemory]:
        """
        阶段1：结构化粗检索。
        基于结构化过滤器检索候选记忆。
        """
        async with self.async_session_maker() as session:
            conditions = [StructuredMemoryTable.user_id == user_id]

            if topic:
                conditions.append(
                    (StructuredMemoryTable.topic == topic) |
                    (StructuredMemoryTable.subtopic == topic)
                )

            if agent_type:
                conditions.append(StructuredMemoryTable.agent_type == agent_type)

            if error_type:
                conditions.append(StructuredMemoryTable.error_type == error_type)

            stmt = select(StructuredMemoryTable).where(
                and_(*conditions)
            ).order_by(StructuredMemoryTable.created_at.desc()).limit(limit)

            result = await session.execute(stmt)
            records = result.scalars().all()

            import json
            return [
                StructuredMemory(
                    memory_id=r.memory_id,
                    user_id=r.user_id,
                    session_id=r.session_id,
                    raw_id=r.raw_id,
                    topic=r.topic,
                    subtopic=r.subtopic,
                    agent_type=r.agent_type,
                    intent=r.intent,
                    error_type=r.error_type,
                    knowledge_tags=json.loads(r.knowledge_tags) if r.knowledge_tags else [],
                    question_summary=r.question_summary,
                    answer_summary=r.answer_summary,
                    problem_status=r.problem_status,
                    mastery_signal=r.mastery_signal,
                    created_at=r.created_at,
                )
                for r in records
            ]

    async def get_by_user_id(self, user_id: str) -> List[StructuredMemory]:
        """获取用户的所有记忆（跨会话）。"""
        import json
        async with self.async_session_maker() as session:
            stmt = select(StructuredMemoryTable).where(
                StructuredMemoryTable.user_id == user_id
            ).order_by(StructuredMemoryTable.created_at.desc())

            result = await session.execute(stmt)
            records = result.scalars().all()

            return [
                StructuredMemory(
                    memory_id=r.memory_id,
                    user_id=r.user_id,
                    session_id=r.session_id,
                    raw_id=r.raw_id,
                    topic=r.topic,
                    subtopic=r.subtopic,
                    agent_type=r.agent_type,
                    intent=r.intent,
                    error_type=r.error_type,
                    knowledge_tags=json.loads(r.knowledge_tags) if r.knowledge_tags else [],
                    question_summary=r.question_summary,
                    answer_summary=r.answer_summary,
                    problem_status=r.problem_status,
                    mastery_signal=r.mastery_signal,
                    created_at=r.created_at,
                )
                for r in records
            ]
