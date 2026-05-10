"""会话存储库。"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, Integer, DateTime, select, and_
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.schemas.storage import SessionRecord
from app.config import DATABASE_URL, SESSION_TIMEOUT_SECONDS
from app.utils.time import is_session_expired

Base = declarative_base()


class SessionTable(Base):
    """会话表模型。"""
    __tablename__ = "sessions"

    session_id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    current_turn = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now) #当这条记录被更新时，自动把 updated_at 改成当前时间


class SessionRepository:
    """会话存储库。"""

    def __init__(self):
        self.engine = create_async_engine(DATABASE_URL, echo=False)
        self.async_session_maker = async_sessionmaker(self.engine, expire_on_commit=False)

    async def init_db(self):
        """初始化数据库表。"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def get_or_create_session(self, user_id: str) -> SessionRecord:
        """
        获取或创建用户的活跃会话。
        返回活跃会话。
        """
        async with self.async_session_maker() as session:
            # 尝试获取现有活跃会话
            stmt = select(SessionTable).where(
                and_(
                    SessionTable.user_id == user_id,
                    SessionTable.current_turn >= 0
                )
            ).order_by(SessionTable.updated_at.desc()).limit(1)

            result = await session.execute(stmt)
            existing = result.scalar_one_or_none()

            if existing and not is_session_expired(existing.updated_at, SESSION_TIMEOUT_SECONDS):
                # 更新时间戳
                existing.updated_at = datetime.now()
                await session.commit()

                return SessionRecord(
                    session_id=existing.session_id,
                    user_id=existing.user_id,
                    current_turn=existing.current_turn,
                    created_at=existing.created_at,
                    updated_at=existing.updated_at,
                )

            # 会话不存在或已过期时创建新会话
            from app.utils.ids import generate_session_id
            session_id = generate_session_id()

            new_session = SessionTable(
                session_id=session_id,
                user_id=user_id,
                current_turn=0,
            )
            session.add(new_session)
            await session.commit()

            return SessionRecord(
                session_id=session_id,
                user_id=user_id,
                current_turn=0,
                created_at=new_session.created_at,
                updated_at=new_session.updated_at,
            )

    async def get_by_session_id(self, session_id: str, user_id: str | None = None) -> Optional[SessionRecord]:
        """根据 session_id 获取会话，可选校验 user_id 归属。"""
        async with self.async_session_maker() as session:
            conditions = [SessionTable.session_id == session_id]
            if user_id is not None:
                conditions.append(SessionTable.user_id == user_id)

            stmt = select(SessionTable).where(and_(*conditions))
            result = await session.execute(stmt)
            record = result.scalar_one_or_none()

            if not record:
                return None

            return SessionRecord(
                session_id=record.session_id,
                user_id=record.user_id,
                current_turn=record.current_turn,
                created_at=record.created_at,
                updated_at=record.updated_at,
            )

    async def list_by_user_id(self, user_id: str) -> List[SessionRecord]:
        """获取用户的全部会话，按最近更新时间倒序排列。"""
        async with self.async_session_maker() as session:
            stmt = select(SessionTable).where(
                SessionTable.user_id == user_id
            ).order_by(SessionTable.updated_at.desc())

            result = await session.execute(stmt)
            records = result.scalars().all()

            return [
                SessionRecord(
                    session_id=r.session_id,
                    user_id=r.user_id,
                    current_turn=r.current_turn,
                    created_at=r.created_at,
                    updated_at=r.updated_at,
                )
                for r in records
            ]

    async def touch_session(self, session_id: str) -> bool:
        """刷新会话更新时间。"""
        async with self.async_session_maker() as session:
            stmt = select(SessionTable).where(SessionTable.session_id == session_id)
            result = await session.execute(stmt)
            session_record = result.scalar_one_or_none()

            if not session_record:
                return False

            session_record.updated_at = datetime.now()
            await session.commit()
            return True

    async def increment_turn(self, session_id: str) -> int:
        """递增轮次计数器并返回新轮次编号。"""
        async with self.async_session_maker() as session:
            stmt = select(SessionTable).where(SessionTable.session_id == session_id)
            result = await session.execute(stmt)
            session_record = result.scalar_one_or_none()

            if session_record:
                session_record.current_turn += 1
                session_record.updated_at = datetime.now()
                await session.commit()
                return session_record.current_turn

            return 0

    async def get_current_turn(self, session_id: str) -> int:
        """获取会话的当前轮次编号。"""
        async with self.async_session_maker() as session:
            stmt = select(SessionTable).where(SessionTable.session_id == session_id)
            result = await session.execute(stmt)
            session_record = result.scalar_one_or_none()
            return session_record.current_turn if session_record else 0

    async def health_check(self) -> bool:
        """健康检查：验证数据库连接可用。"""
        try:
            async with self.async_session_maker() as session:
                # 轻量查询验证连接可用
                await session.execute(select(SessionTable).limit(1))
            return True
        except Exception:
            return False
