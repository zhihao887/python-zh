"""原始交互存储库。"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, Text, Integer, DateTime, select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.schemas.storage import RawInteraction
from app.config import DATABASE_URL

Base = declarative_base()


class RawInteractionTable(Base):
    """原始交互表模型。"""
    __tablename__ = "raw_interactions" #这个 ORM 类映射到数据库里名为 raw_interactions 的表

    raw_id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    session_id = Column(String, nullable=False, index=True)
    turn_id = Column(Integer, nullable=False)
    user_query = Column(Text, nullable=False)
    code_input = Column(Text, nullable=True)
    error_input = Column(Text, nullable=True)
    agent_type = Column(String, nullable=False)
    agent_answer = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now)


class RawRepository:
    """原始交互存储库。"""

    def __init__(self):
        self.engine = create_async_engine(DATABASE_URL, echo=False) #创建一个异步数据库引擎，连接到配置中的 DATABASE_URL，并且设置 echo=False 来禁用 SQLAlchemy 的日志输出
        self.async_session_maker = async_sessionmaker(self.engine, expire_on_commit=False) #创建一个异步会话工厂，使用上面创建的引擎，并且设置 expire_on_commit=False 来防止提交后对象过期

    async def init_db(self):
        """初始化数据库表。"""
        async with self.engine.begin() as conn: #打开一个数据库连接事务
            await conn.run_sync(Base.metadata.create_all) #让异步连接代为执行同步函数 Base.metadata.create_all 来创建所有定义的表结构

    async def save(self, interaction: RawInteraction) -> None:
        """保存原始交互。"""
        async with self.async_session_maker() as session:
            record = RawInteractionTable(
                raw_id=interaction.raw_id,
                user_id=interaction.user_id,
                session_id=interaction.session_id,
                turn_id=interaction.turn_id,
                user_query=interaction.user_query,
                code_input=interaction.code_input,
                error_input=interaction.error_input,
                agent_type=interaction.agent_type,
                agent_answer=interaction.agent_answer,
                created_at=interaction.created_at,
            )
            session.add(record) #只是把对象放进会话，通常不需要 await
            await session.commit() #需要真正和数据库通信，所以它是异步的，需要 await

    async def get_by_session_id(self, session_id: str) -> List[RawInteraction]:
        """获取会话的所有交互记录。按照 turn_id 升序排列，确保按照会话轮次顺序返回交互记录。"""
        async with self.async_session_maker() as session:
            stmt = select(RawInteractionTable).where(
                RawInteractionTable.session_id == session_id
            ).order_by(RawInteractionTable.turn_id) #按照 turn_id 升序排列，确保按照会话轮次顺序返回交互记录
            result = await session.execute(stmt)
            records = result.scalars().all() #把查询结果中真正的 ORM 对象全部取出来，并组成一个列表赋值给 records

            return [
                RawInteraction(
                    raw_id=r.raw_id,
                    user_id=r.user_id,
                    session_id=r.session_id,
                    turn_id=r.turn_id,
                    user_query=r.user_query,
                    code_input=r.code_input,
                    error_input=r.error_input,
                    agent_type=r.agent_type,
                    agent_answer=r.agent_answer,
                    created_at=r.created_at,
                )
                for r in records
            ]

    async def get_by_user_id(self, user_id: str) -> List[RawInteraction]:
        """获取用户的所有交互记录（跨会话）。"""
        async with self.async_session_maker() as session:
            stmt = select(RawInteractionTable).where(
                RawInteractionTable.user_id == user_id
            ).order_by(RawInteractionTable.created_at) #升序排列，确保按照时间顺序返回用户的交互记录
            result = await session.execute(stmt)
            records = result.scalars().all() #把查询结果中真正的 ORM 对象全部取出来，并组成一个列表赋值给 records

            return [
                RawInteraction(
                    raw_id=r.raw_id,
                    user_id=r.user_id,
                    session_id=r.session_id,
                    turn_id=r.turn_id,
                    user_query=r.user_query,
                    code_input=r.code_input,
                    error_input=r.error_input,
                    agent_type=r.agent_type,
                    agent_answer=r.agent_answer,
                    created_at=r.created_at,
                )
                for r in records
            ]

    async def get_by_raw_id(self, raw_id: str) -> Optional[RawInteraction]:
        """根据 raw_id 获取单条交互记录。"""
        async with self.async_session_maker() as session:
            stmt = select(RawInteractionTable).where(RawInteractionTable.raw_id == raw_id)
            result = await session.execute(stmt)
            r = result.scalar_one_or_none() #从查询结果中取出“单个对象”；如果没有结果，就返回 None

            if not r:
                return None

            return RawInteraction(
                raw_id=r.raw_id,
                user_id=r.user_id,
                session_id=r.session_id,
                turn_id=r.turn_id,
                user_query=r.user_query,
                code_input=r.code_input,
                error_input=r.error_input,
                agent_type=r.agent_type,
                agent_answer=r.agent_answer,
                created_at=r.created_at,
            )
