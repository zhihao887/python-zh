"""存储模型 - 原始层和结构化层."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RawInteraction(BaseModel):
    """原始交互记录模型."""
    raw_id: str = Field(..., description="主键")
    user_id: str = Field(..., description="用户 ID")
    session_id: str = Field(..., description="会话 ID")
    turn_id: int = Field(..., description="当前会话轮次")
    user_query: str = Field(..., description="用户自然语言输入")
    code_input: Optional[str] = Field(None, description="用户代码输入")
    error_input: Optional[str] = Field(None, description="用户报错输入")
    agent_type: str = Field(..., description="执行的智能体类型")
    agent_answer: str = Field(..., description="智能体最终回答")
    created_at: datetime = Field(default_factory=datetime.now)


class StructuredMemory(BaseModel):
    """结构化记忆记录模型."""
    memory_id: str = Field(..., description="主键")
    user_id: str = Field(..., description="用户 ID")
    session_id: str = Field(..., description="会话 ID")
    raw_id: str = Field(..., description="关联的原始交互 ID")
    topic: str = Field(..., description="主主题")
    subtopic: Optional[str] = Field(None, description="子主题")
    agent_type: str = Field(..., description="智能体类型")
    intent: str = Field(..., description="意图类型")
    error_type: Optional[str] = Field(None, description="错误类型")
    knowledge_tags: List[str] = Field(default_factory=list)
    question_summary: str = Field(..., description="用户问题摘要")
    answer_summary: str = Field(..., description="智能体回答摘要")
    problem_status: str = Field(default="unknown", description="solved, unsolved, repeated")
    mastery_signal: str = Field(default="unknown", description="weak, normal, good, unknown")
    created_at: datetime = Field(default_factory=datetime.now)


class SessionRecord(BaseModel):
    """会话记录模型."""
    session_id: str = Field(..., description="会话 ID")
    user_id: str = Field(..., description="用户 ID")
    current_turn: int = Field(default=0, description="当前轮次")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class VectorDocument(BaseModel):
    """向量文档模型."""
    doc_id: str = Field(..., description="文档 ID (raw_id 或 memory_id)")
    text: str = Field(..., description="用于向量化的组合文本")
    metadata: Dict[str, Any] = Field(default_factory=dict) # 用于过滤和检索的元数据字段