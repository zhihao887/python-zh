"""LangGraph 状态模式"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AgentState(BaseModel):
    """通过 LangGraph 传递的统一状态对象"""
    # 用户输入
    user_id: str = Field(default="")
    message: str = Field(default="")
    code: Optional[str] = Field(default=None)
    error_message: Optional[str] = Field(default=None)

    # 会话上下文
    current_session_id: str = Field(default="")
    current_session_history: List[Dict[str, Any]] = Field(default_factory=list)

    # 分析器输出
    intent: str = Field(default="")
    selected_agent: str = Field(default="")
    topic: Optional[str] = Field(default=None)
    subtopic: Optional[str] = Field(default=None)
    error_type: Optional[str] = Field(default=None)
    knowledge_tags: List[str] = Field(default_factory=list)

    # 存储 IDs
    raw_id: str = Field(default="")
    memory_id: str = Field(default="")

    # 个性化智能体上下文
    structured_candidates: List[Dict[str, Any]] = Field(default_factory=list) #粗检索候选集
    retrieved_histories: List[Dict[str, Any]] = Field(default_factory=list) #细检索后的 Top-K 结果

    # 最终答案
    final_answer: str = Field(default="") #最终回答
    final_detail: Dict[str, Any] = Field(default_factory=dict) #包含 agent_type, tool_calls, reasoning_trace 等详细信息
    trace: Dict[str, Any] = Field(default_factory=dict) #包含每轮的分析器输出、智能体决策、工具调用等详细信息（执行轨迹）

    model_config = {
        "extra": "allow"
    }
