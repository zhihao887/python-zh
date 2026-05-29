"""API 响应模型."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatResponse(BaseModel):
    """/agent/chat 接口的响应模型."""
    status: str = Field(..., description="success 或 error")
    # agent_type 和 intent 这俩可能不一样，比如：
      # 场景2：用户问调试，但代码太简单 → 分析器识别后派给 qa 智能体
      # 用户问: "为什么我的代码报错？"
      # intent: "code_debug"        # 用户意图是调试相关
      # agent_type: "qa"             # 但分析器觉得用 QA 回答就行
    agent_type: str = Field(..., description="qa, debug, hint, 或 personalized")
    intent: str = Field(..., description="learning_qa, code_debug, exercise_hint, 或 personalized_summary")
    answer: str = Field(..., description="面向用户的统一格式最终回答")
    detail: Dict[str, Any] = Field(..., description="统一结构化结果：title, summary, sections, key_points, next_steps, code, metadata")
    trace: Dict[str, Any] = Field(..., description="智能体执行轨迹")
    session_id: Optional[str] = Field(None, description="当前对话所属会话 ID")
    raw_id: Optional[str] = Field(None, description="当前轮原始交互记录 ID")
    memory_id: Optional[str] = Field(None, description="当前轮结构化记忆 ID")

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "success",
                "agent_type": "debug",
                "intent": "code_debug",
                "answer": "【代码调试】\n你的for语句后面少了一个冒号。\n\n原因分析\nfor语句末尾缺少冒号",
                "detail": {
                    "title": "代码调试",
                    "summary": "你的for语句后面少了一个冒号。",
                    "sections": [
                        {
                            "heading": "错误类型",
                            "content": "SyntaxError",
                            "items": [],
                            "code": None
                        }
                    ],
                    "key_points": ["SyntaxError", "for语句末尾缺少冒号"],
                    "next_steps": ["for/if/while 等控制语句结尾通常需要冒号"],
                    "code": "for i in range(5):\n    print(i)",
                    "metadata": {
                        "agent_type": "debug",
                        "intent": "code_debug",
                        "error_type": "SyntaxError",
                        "hint_level": None,
                        "history_turns": None,
                        "context_used": None,
                        "retrieved_count": 0
                    }
                },
                "trace": {
                    "used_agents": ["analyzer", "debug"]
                },
                "session_id": "sess_123",
                "raw_id": "raw_123",
                "memory_id": "mem_123"
            }
        }
    }


class InteractionResponse(BaseModel):
    """单轮对话历史响应模型."""
    raw_id: str
    turn_id: int
    user_query: str
    code_input: Optional[str] = None
    error_input: Optional[str] = None
    agent_type: str
    agent_answer: str
    created_at: datetime


class SessionSummaryResponse(BaseModel):
    """会话列表项响应模型."""
    session_id: str
    user_id: str
    current_turn: int
    created_at: datetime
    updated_at: datetime
    title: str
    last_message: Optional[str] = None
    last_agent_type: Optional[str] = None


class SessionListResponse(BaseModel):
    """用户会话列表响应模型."""
    user_id: str
    sessions: List[SessionSummaryResponse]


class SessionHistoryResponse(BaseModel):
    """单个会话完整历史响应模型."""
    user_id: str
    session_id: str
    current_turn: int
    created_at: datetime
    updated_at: datetime
    interactions: List[InteractionResponse]


class ErrorResponse(BaseModel):
    """错误响应模型."""
    status: str = Field(default="error")
    error: str = Field(..., description="错误信息")
    detail: Optional[Dict[str, Any]] = Field(None, description="错误详情")


class ExerciseGenerationResponse(BaseModel):
    """Non-persistent teacher exercise generation response."""
    status: str = Field(default="success")
    answer: str = Field(..., description="Raw JSON text returned by the model")
