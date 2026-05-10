"""Tests for unified chat response formatting."""


def test_normalized_detail_has_same_top_level_keys_for_all_agents():
    """Every agent output should normalize into the same detail shape."""
    from app.utils.response_formatter import normalize_chat_output

    cases = [
        (
            "qa",
            "learning_qa",
            "列表可以修改，元组不能修改。",
            {
                "explanation": "列表是可变序列，元组是不可变序列。",
                "example_code": "items = [1]\npoint = (1, 2)",
                "key_points": ["列表可变", "元组不可变"],
                "history_turns": 2,
                "context_used": "current_session",
            },
        ),
        (
            "debug",
            "code_debug",
            "for 循环末尾缺少冒号。",
            {
                "error_type": "SyntaxError",
                "root_cause": "for 语句末尾缺少冒号。",
                "fix_suggestion": "补上冒号并缩进循环体。",
                "fixed_code": "for i in range(5):\n    print(i)",
                "prevention_tip": "控制语句末尾通常需要冒号。",
            },
        ),
        (
            "hint",
            "exercise_hint",
            "先把普通 for 循环写出来。",
            {
                "hint_level": 1,
                "hint": "先确定遍历对象和每次要计算的表达式。",
                "next_direction": "写出平方表达式。",
                "encouragement": "目标已经明确。",
            },
        ),
        (
            "personalized",
            "personalized_summary",
            "你主要薄弱在控制流和数据结构。",
            {
                "summary": "历史记录显示控制流和下标访问问题较多。",
                "relevant_past": [{"question_summary": "for 循环报错", "relation": "冒号缺失"}],
                "weakness_areas": ["control_flow", "data_structures"],
                "suggestions": ["复习冒号和缩进", "练习列表下标"],
            },
        ),
    ]

    expected_keys = {"title", "summary", "sections", "key_points", "next_steps", "code", "metadata"}
    metadata_keys = {
        "agent_type",
        "intent",
        "error_type",
        "hint_level",
        "history_turns",
        "context_used",
        "retrieved_count",
    }

    for agent_type, intent, answer, raw_detail in cases:
        formatted_answer, detail = normalize_chat_output(agent_type, intent, answer, raw_detail)
        assert set(detail.keys()) == expected_keys
        assert set(detail["metadata"].keys()) == metadata_keys
        assert formatted_answer.startswith(f"【{detail['title']}】")
        assert detail["summary"] in formatted_answer
