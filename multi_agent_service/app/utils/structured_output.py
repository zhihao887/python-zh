"""Utilities for robust structured LLM outputs."""
import json
from typing import Type, TypeVar

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def _content_to_text(content: object) -> str:
    """Convert LangChain message content into plain text."""
    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                parts.append(str(item.get("text", "")))
            else:
                parts.append(str(item))
        return "".join(parts).strip()

    return str(content).strip()


def extract_first_json_object(text: str) -> str:
    """Extract the first JSON object from free-form text."""
    start = text.find("{")
    if start == -1:
        raise ValueError("No JSON object found in model output")

    depth = 0
    in_string = False
    escaped = False

    for index in range(start, len(text)):
        char = text[index]

        if escaped:
            escaped = False
            continue

        if char == "\\":
            escaped = True
            continue

        if char == '"':
            in_string = not in_string
            continue

        if in_string:
            continue

        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]

    raise ValueError("Incomplete JSON object in model output")


def parse_model_from_text(text: str, model_cls: Type[T]) -> T:
    """Parse a Pydantic model from raw LLM text output."""
    candidates = [text]

    try:
        candidates.append(extract_first_json_object(text))
    except ValueError:
        pass

    last_error: Exception | None = None
    for candidate in candidates:
        try:
            return model_cls.model_validate_json(candidate)
        except Exception as exc:
            last_error = exc
            try:
                return model_cls.model_validate(json.loads(candidate))
            except Exception as inner_exc:
                last_error = inner_exc

    raise ValueError(f"Failed to parse structured output: {text}") from last_error


async def invoke_chat_text(llm, system_prompt: str, user_prompt: str) -> str:
    """Call the model and return plain text."""
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ]
    response = await llm.ainvoke(messages)
    content = getattr(response, "content", response)
    return _content_to_text(content)


async def invoke_structured_output(llm, system_prompt: str, user_prompt: str, model_cls: Type[T]) -> T:
    """Call the model with JSON mode when possible, then parse into a Pydantic model."""
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ]

    try:
        response = await llm.bind(response_format={"type": "json_object"}).ainvoke(messages)
    except Exception:
        response = await llm.ainvoke(messages)

    content = getattr(response, "content", response)
    return parse_model_from_text(_content_to_text(content), model_cls)
