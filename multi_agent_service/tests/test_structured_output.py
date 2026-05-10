"""Tests for structured output parsing."""
from pydantic import BaseModel


class _DummyOutput(BaseModel):
    answer: str


def test_parse_model_from_code_fenced_json():
    """Structured parsing should extract JSON from fenced model output."""
    from app.utils.structured_output import parse_model_from_text

    parsed = parse_model_from_text(
        "```json\n{\"answer\": \"ok\"}\n```",
        _DummyOutput,
    )

    assert parsed.answer == "ok"


def test_personalized_output_accepts_object_relevant_past():
    """Personalized output should accept provider responses with object arrays."""
    from app.agents.personalized_agent import PersonalizedOutput

    parsed = PersonalizedOutput.model_validate(
        {
            "answer": "总结",
            "summary": "摘要",
            "relevant_past": [
                {
                    "关联点": "核心区别",
                    "与当前问题的关联": "都在讨论可变性",
                }
            ],
            "weakness_areas": ["可变性"],
            "suggestions": ["多写代码"],
        }
    )

    assert isinstance(parsed.relevant_past[0], dict)
