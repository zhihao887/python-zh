"""Request schemas for the API."""
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    """Request schema for /agent/chat endpoint."""
    user_id: str = Field(..., description="Current user unique identifier")
    session_id: Optional[str] = Field(None, description="Optional existing session ID to continue")
    message: str = Field(..., description="Current turn natural language input")
    code: Optional[str] = Field(None, description="Current turn code input")
    error_message: Optional[str] = Field(None, description="Current turn error message")

    @field_validator("message")
    @classmethod
    def message_must_not_be_empty(cls, v: str) -> str:
        """Message cannot be empty string per design doc."""
        if not v or not v.strip():
            raise ValueError("message cannot be empty")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id": "u001",
                "session_id": "sess_existing_optional",
                "message": "我这个for循环为什么报错？",
                "code": "for i in range(5)\nprint(i)",
                "error_message": "SyntaxError: expected ':'"
            }
        }
    }


class ExerciseGenerationRequest(BaseModel):
    """Request schema for non-persistent teacher exercise generation."""
    user_id: str = Field(..., description="Current teacher user identifier")
    prompt: str = Field(..., description="Strict JSON generation prompt")

    @field_validator("prompt")
    @classmethod
    def prompt_must_not_be_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("prompt cannot be empty")
        return v
