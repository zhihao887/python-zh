"""文本处理工具"""
import re
from typing import List, Optional

import jieba

STOPWORDS = {
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个",
    "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好",
    "自己", "这", "那", "他", "她", "它", "们", "这个", "那个", "什么", "怎么",
    "为什么", "如何", "吗", "呢", "吧", "啊", "哦", "嗯", "呀", "啦", "哪", "谁",
    "可以", "能", "把", "被", "让", "给", "跟", "从", "向", "往", "经过", "通过",
}


def truncate_text(text: str, max_length: int = 500) -> str:
    """将文本截断到最大长度"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def build_vector_text(
    question_summary: str,
    code_input: Optional[str],
    error_input: Optional[str],
    answer_summary: str,
    topic: str,
    knowledge_tags: List[str]
) -> str:
    """
    从结构化字段构建向量文档文本。
    遵循 design.md 第 5.3.2 节。
    """
    parts = [
        f"用户问题摘要: {question_summary}",
    ]

    if code_input:
        parts.append(f"用户代码: {code_input}")

    if error_input:
        parts.append(f"报错信息: {error_input}")

    parts.append(f"智能体回答摘要: {answer_summary}")
    parts.append(f"主题: {topic}")

    if knowledge_tags:
        parts.append(f"标签: {', '.join(knowledge_tags)}")

    return "\n".join(parts)


def extract_keywords(text: str, top_n: int = 5) -> List[str]:
    """使用 jieba 中文分词从文本中提取关键词"""
    filtered = tokenize_text(text)
    seen = set()
    result = []
    for w in filtered:
        if w not in seen:
            seen.add(w)
            result.append(w)
    return result[:top_n]


def tokenize_text(text: str) -> List[str]:
    """Tokenize mixed Chinese/English text for retrieval."""
    if not text:
        return []

    raw_tokens = list(jieba.cut(text))
    ascii_tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+", text.lower())

    tokens: List[str] = []
    for token in raw_tokens + ascii_tokens:
        normalized = token.strip().lower()
        if len(normalized) <= 1 or normalized.isdigit() or normalized in STOPWORDS:
            continue
        tokens.append(normalized)

    return tokens


def summarize_for_storage(text: str, max_length: int = 200) -> str:
    """为存储创建文本摘要"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."
