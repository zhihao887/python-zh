"""Normalize agent outputs into a stable API response shape."""
from typing import Any, Dict, List, Tuple


AGENT_TITLES = {
    "qa": "学习问答",
    "debug": "代码调试",
    "hint": "练习提示",
    "personalized": "个人学习总结",
}


def _clean_items(items: Any) -> List[str]:
    """Return a compact list of non-empty strings."""
    if not isinstance(items, list):
        return []
    return [str(item).strip() for item in items if str(item).strip()]


def _section(heading: str, content: str = "", items: list[str] | None = None, code: str | None = None) -> Dict[str, Any]:
    """Build one normalized display section."""
    return {
        "heading": heading,
        "content": content or "",
        "items": items or [],
        "code": code or None,
    }


def _metadata(agent_type: str, intent: str, raw_detail: Dict[str, Any]) -> Dict[str, Any]:
    """Build a fixed metadata object for every agent type."""
    return {
        "agent_type": agent_type,
        "intent": intent,
        "error_type": raw_detail.get("error_type"),
        "hint_level": raw_detail.get("hint_level"),
        "history_turns": raw_detail.get("history_turns"),
        "context_used": raw_detail.get("context_used"),
        "retrieved_count": len(raw_detail.get("relevant_past", []) or []),
    }


def _format_answer(title: str, summary: str, sections: List[Dict[str, Any]], next_steps: List[str]) -> str:
    """Create the user-facing answer from normalized detail fields."""
    parts = [f"【{title}】", summary.strip()]

    for section in sections:
        heading = section.get("heading", "")
        content = section.get("content", "")
        items = section.get("items", [])
        code = section.get("code")

        if not content and not items and not code:
            continue

        parts.append(f"\n{heading}")
        if content:
            parts.append(content)
        if items:
            parts.extend([f"- {item}" for item in items])
        if code:
            parts.append(f"```python\n{code}\n```")

    if next_steps:
        parts.append("\n下一步")
        parts.extend([f"- {step}" for step in next_steps])

    return "\n".join(part for part in parts if part).strip()


def normalize_chat_output(
    agent_type: str,
    intent: str,
    final_answer: str,
    raw_detail: Dict[str, Any] | None,
) -> Tuple[str, Dict[str, Any]]:
    """
    Convert agent-specific output into one stable response detail structure.

    Returned detail always has:
    title, summary, sections, key_points, next_steps, code, metadata.
    """
    detail = raw_detail or {}
    title = AGENT_TITLES.get(agent_type, "智能体回复")
    summary = final_answer or detail.get("summary") or ""
    sections: List[Dict[str, Any]] = []
    key_points: List[str] = []
    next_steps: List[str] = []
    code: str | None = None

    if agent_type == "debug":
        code = detail.get("fixed_code") or None
        key_points = _clean_items([
            detail.get("error_type"),
            detail.get("root_cause"),
            detail.get("fix_suggestion"),
        ])
        sections = [
            _section("错误类型", detail.get("error_type", "")),
            _section("原因分析", detail.get("root_cause", "")),
            _section("修复建议", detail.get("fix_suggestion", "")),
            _section("修正代码", code=code),
        ]
        next_steps = _clean_items([detail.get("prevention_tip")])

    elif agent_type == "hint":
        key_points = _clean_items([detail.get("hint")])
        sections = [
            _section("当前提示", detail.get("hint", "")),
            _section("提示层级", f"第 {detail.get('hint_level')} 层提示" if detail.get("hint_level") else ""),
        ]
        next_steps = _clean_items([detail.get("next_direction"), detail.get("encouragement")])

    elif agent_type == "personalized":
        relevant_past = detail.get("relevant_past", []) or []
        relevant_items = []
        for item in relevant_past:
            if isinstance(item, dict):
                question = item.get("question_summary") or "历史记录"
                relation = item.get("relation") or item.get("answer_summary") or ""
                relevant_items.append(f"{question}: {relation}" if relation else question)
            else:
                relevant_items.append(str(item))

        key_points = _clean_items(detail.get("weakness_areas", []))
        sections = [
            _section("学习模式", detail.get("summary", "")),
            _section("相关历史", items=relevant_items),
            _section("薄弱点", items=key_points),
        ]
        next_steps = _clean_items(detail.get("suggestions", []))

    else:
        code = detail.get("example_code") or None
        key_points = _clean_items(detail.get("key_points", []))
        sections = [
            _section("解释", detail.get("explanation", "")),
            _section("示例代码", code=code),
            _section("关键要点", items=key_points),
        ]

    normalized_detail = {
        "title": title,
        "summary": summary,
        "sections": sections,
        "key_points": key_points,
        "next_steps": next_steps,
        "code": code,
        "metadata": _metadata(agent_type=agent_type, intent=intent, raw_detail=detail),
    }
    answer = _format_answer(title, summary, sections, next_steps)
    return answer, normalized_detail
