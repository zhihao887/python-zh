"""Topic and subtopic normalization for Python learning queries."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List

from app.utils.text import extract_keywords, tokenize_text

ERROR_TYPE_ALIASES = {
    "syntaxerror": "syntax_error",
    "indentationerror": "indentation_error",
    "nameerror": "name_error",
    "typeerror": "type_error",
    "indexerror": "index_error",
    "keyerror": "key_error",
    "valueerror": "value_error",
    "attributeerror": "attribute_error",
    "importerror": "import_error",
    "runtimeerror": "runtime_error",
    "zerodivisionerror": "zero_division_error",
}

TOPIC_RULES: dict[str, dict[str, Any]] = {
    "control_flow": {
        "keywords": ["for", "while", "range", "loop", "循环", "条件", "分支", "if", "elif", "else", "continue", "break"],
        "subtopics": {
            "for_loop": ["for", "range", "for loop", "for循环", "循环"],
            "while_loop": ["while", "while loop", "while循环"],
            "if_else": ["if", "elif", "else", "条件", "分支", "判断"],
            "loop_control": ["break", "continue", "pass"],
        },
    },
    "data_structures": {
        "keywords": ["list", "tuple", "dict", "dictionary", "set", "string", "列表", "元组", "字典", "集合", "字符串", "切片"],
        "subtopics": {
            "list_tuple": ["list", "tuple", "列表", "元组"],
            "dictionary": ["dict", "dictionary", "字典", "映射", "键值"],
            "set": ["set", "集合"],
            "string": ["string", "字符串", "split", "join", "format", "f-string"],
            "slicing": ["slice", "slicing", "切片", "索引"],
        },
    },
    "functions": {
        "keywords": ["def", "function", "return", "parameter", "argument", "lambda", "递归", "函数", "参数", "返回"],
        "subtopics": {
            "function_definition": ["def", "function", "函数定义", "定义函数"],
            "parameters": ["parameter", "argument", "参数", "实参", "形参", "*args", "**kwargs"],
            "return_value": ["return", "返回值"],
            "lambda": ["lambda", "匿名函数"],
            "recursion": ["recursion", "recursive", "递归"],
        },
    },
    "oop": {
        "keywords": ["class", "object", "inheritance", "method", "self", "类", "对象", "继承", "封装", "多态"],
        "subtopics": {
            "class_object": ["class", "object", "类", "对象", "self", "__init__"],
            "inheritance": ["inheritance", "super", "继承", "父类", "子类"],
            "methods": ["method", "classmethod", "staticmethod", "实例方法", "类方法", "静态方法"],
        },
    },
    "exceptions": {
        "keywords": ["error", "exception", "traceback", "报错", "异常", "错误", "try", "except", "raise"],
        "subtopics": {
            "syntax_error": ["syntaxerror", "syntax error", "语法错误"],
            "indentation_error": ["indentationerror", "indentation error", "缩进错误"],
            "name_error": ["nameerror", "name error", "变量未定义"],
            "type_error": ["typeerror", "type error", "类型错误"],
            "index_error": ["indexerror", "index error", "索引错误"],
            "key_error": ["keyerror", "key error", "键错误"],
            "value_error": ["valueerror", "value error", "值错误"],
            "attribute_error": ["attributeerror", "attribute error", "属性错误"],
            "import_error": ["importerror", "import error", "导入错误"],
            "zero_division_error": ["zerodivisionerror", "zero division", "除零错误"],
            "try_except": ["try", "except", "finally", "raise", "异常处理"],
        },
    },
    "modules_io": {
        "keywords": ["import", "module", "package", "file", "open", "read", "write", "json", "csv", "模块", "文件", "读取", "写入"],
        "subtopics": {
            "import_module": ["import", "module", "package", "导入", "模块", "包"],
            "file_io": ["file", "open", "read", "write", "文件", "读取", "写入"],
            "json_csv": ["json", "csv"],
        },
    },
    "algorithms": {
        "keywords": ["sort", "search", "complexity", "algorithm", "递归", "排序", "查找", "算法", "复杂度", "动态规划", "贪心"],
        "subtopics": {
            "sorting": ["sort", "sorted", "排序"],
            "searching": ["search", "find", "查找", "搜索", "二分"],
            "complexity": ["complexity", "big-o", "复杂度"],
            "dynamic_programming": ["dynamic programming", "dp", "动态规划"],
        },
    },
    "web_backend": {
        "keywords": ["api", "http", "sql", "database", "fastapi", "flask", "sqlite", "web", "接口", "数据库"],
        "subtopics": {
            "api_http": ["api", "http", "接口", "请求", "响应"],
            "sql_database": ["sql", "database", "sqlite", "mysql", "postgres", "数据库"],
            "fastapi_flask": ["fastapi", "flask", "web", "路由"],
        },
    },
    "python_basics": {
        "keywords": ["python", "变量", "类型", "print", "input", "布尔", "运算符", "基础", "语法"],
        "subtopics": {
            "variables_types": ["变量", "类型", "type", "int", "float", "str", "bool"],
            "input_output": ["print", "input", "输出", "输入"],
            "operators": ["operator", "运算符", "+", "-", "*", "/", "%", "比较"],
        },
    },
}

TOPIC_ALIASES = {
    "python": "python_basics",
    "python basics": "python_basics",
    "basics": "python_basics",
    "syntax": "python_basics",
    "grammar": "python_basics",
    "loop": "control_flow",
    "loops": "control_flow",
    "conditional": "control_flow",
    "condition": "control_flow",
    "data structures": "data_structures",
    "list": "data_structures",
    "tuple": "data_structures",
    "dict": "data_structures",
    "dictionary": "data_structures",
    "set": "data_structures",
    "string": "data_structures",
    "function": "functions",
    "functions": "functions",
    "oop": "oop",
    "class": "oop",
    "object": "oop",
    "exception": "exceptions",
    "exceptions": "exceptions",
    "debug": "exceptions",
    "module": "modules_io",
    "file": "modules_io",
    "algorithm": "algorithms",
    "algorithms": "algorithms",
    "web": "web_backend",
    "database": "web_backend",
    "sql": "web_backend",
}

SUBTOPIC_ALIASES = {
    "for": "for_loop",
    "for loop": "for_loop",
    "for循环": "for_loop",
    "while": "while_loop",
    "if": "if_else",
    "if else": "if_else",
    "list": "list_tuple",
    "tuple": "list_tuple",
    "list tuple": "list_tuple",
    "列表": "list_tuple",
    "元组": "list_tuple",
    "dict": "dictionary",
    "dictionary": "dictionary",
    "字典": "dictionary",
    "set": "set",
    "string": "string",
    "slice": "slicing",
    "slicing": "slicing",
    "function": "function_definition",
    "def": "function_definition",
    "parameter": "parameters",
    "return": "return_value",
    "lambda": "lambda",
    "recursion": "recursion",
    "class": "class_object",
    "object": "class_object",
    "inheritance": "inheritance",
    "method": "methods",
    "import": "import_module",
    "file": "file_io",
    "json": "json_csv",
    "csv": "json_csv",
    "sort": "sorting",
    "search": "searching",
    "complexity": "complexity",
    "dynamic programming": "dynamic_programming",
    "api": "api_http",
    "http": "api_http",
    "sql": "sql_database",
    "database": "sql_database",
    "fastapi": "fastapi_flask",
    "flask": "fastapi_flask",
}


def _normalize_key(value: str | None) -> str:
    return (value or "").strip().lower().replace("-", "_").replace("/", " ")


def normalize_error_type(error_type: str | None) -> str | None:
    """Normalize Python error names to stable retrieval labels."""
    if not error_type:
        return None
    normalized = _normalize_key(error_type).replace(" ", "")
    return ERROR_TYPE_ALIASES.get(normalized)


def normalize_topic(topic: str | None) -> str | None:
    """Normalize topic aliases to canonical labels."""
    if not topic:
        return None
    normalized = _normalize_key(topic)
    if normalized in TOPIC_RULES:
        return normalized
    normalized = normalized.replace("_", " ")
    return TOPIC_ALIASES.get(normalized)


def normalize_subtopic(subtopic: str | None) -> str | None:
    """Normalize subtopic aliases to canonical labels."""
    if not subtopic:
        return None
    normalized = _normalize_key(subtopic)
    for topic_config in TOPIC_RULES.values():
        if normalized in topic_config["subtopics"]:
            return normalized
    normalized = normalized.replace("_", " ")
    return SUBTOPIC_ALIASES.get(normalized)


def _keyword_score(text: str, tokens: Iterable[str], keywords: Iterable[str]) -> float:
    token_set = set(tokens)
    score = 0.0
    for keyword in keywords:
        normalized = _normalize_key(keyword)
        if not normalized:
            continue
        if " " in normalized:
            if normalized in text:
                score += 1.2
        else:
            if normalized in token_set or normalized in text:
                score += 1.0
    return score


def infer_learning_context(
    message: str,
    code: str | None = None,
    error_message: str | None = None,
    llm_topic: str | None = None,
    llm_subtopic: str | None = None,
    error_type: str | None = None,
) -> Dict[str, Any]:
    """Infer normalized topic metadata from the current request."""
    combined_text = " ".join(part for part in [message, code or "", error_message or "", error_type or ""] if part)
    normalized_text = _normalize_key(combined_text)
    tokens = tokenize_text(combined_text)

    topic_scores: dict[str, float] = {}
    normalized_llm_topic = normalize_topic(llm_topic)
    normalized_error = normalize_error_type(error_type or error_message)

    for topic, config in TOPIC_RULES.items():
        score = _keyword_score(normalized_text, tokens, config["keywords"])
        if normalized_llm_topic == topic:
            score += 2.0
        topic_scores[topic] = score

    if normalized_error:
        topic_scores["exceptions"] = topic_scores.get("exceptions", 0.0) + 1.0

    best_topic, best_topic_score = max(topic_scores.items(), key=lambda item: item[1], default=("general", 0.0))
    topic = best_topic if best_topic_score > 0 else normalized_llm_topic or "general"

    config = TOPIC_RULES.get(topic, {"subtopics": {}})
    normalized_llm_subtopic = normalize_subtopic(llm_subtopic)
    subtopic_scores: dict[str, float] = {}
    for subtopic, keywords in config["subtopics"].items():
        score = _keyword_score(normalized_text, tokens, keywords)
        if normalized_llm_subtopic == subtopic:
            score += 2.0
        subtopic_scores[subtopic] = score

    best_subtopic, best_subtopic_score = max(subtopic_scores.items(), key=lambda item: item[1], default=(None, 0.0))
    subtopic = best_subtopic if best_subtopic and best_subtopic_score > 0 else normalized_llm_subtopic

    if normalized_error and not subtopic and topic == "exceptions":
        subtopic = normalized_error

    knowledge_tags = extract_keywords(combined_text, top_n=8)
    if topic and topic != "general":
        knowledge_tags.insert(0, topic)
    if subtopic:
        knowledge_tags.insert(1 if knowledge_tags else 0, subtopic)
    if normalized_error and normalized_error not in knowledge_tags:
        knowledge_tags.append(normalized_error)

    deduped_tags: list[str] = []
    seen = set()
    for tag in knowledge_tags:
        normalized_tag = _normalize_key(tag).replace(" ", "_")
        if normalized_tag and normalized_tag not in seen:
            seen.add(normalized_tag)
            deduped_tags.append(normalized_tag)

    return {
        "topic": topic,
        "subtopic": subtopic,
        "knowledge_tags": deduped_tags,
        "normalized_error_type": normalized_error,
    }


def score_memory_topic_relevance(
    *,
    query_topic: str | None,
    query_subtopic: str | None,
    query_tags: List[str],
    memory_topic: str | None,
    memory_subtopic: str | None,
    memory_tags: List[str],
    query_error: str | None = None,
    memory_error: str | None = None,
) -> float:
    """Score coarse relevance for candidate filtering before vector reranking."""
    score = 0.0
    normalized_query_topic = normalize_topic(query_topic) or query_topic
    normalized_memory_topic = normalize_topic(memory_topic) or memory_topic
    normalized_query_subtopic = normalize_subtopic(query_subtopic) or query_subtopic
    normalized_memory_subtopic = normalize_subtopic(memory_subtopic) or memory_subtopic

    if normalized_query_subtopic and normalized_memory_subtopic == normalized_query_subtopic:
        score += 4.0
    if normalized_query_topic and normalized_memory_topic == normalized_query_topic:
        score += 2.5
    elif normalized_query_topic and normalized_memory_topic and (
        normalized_query_topic in normalized_memory_topic or normalized_memory_topic in normalized_query_topic
    ):
        score += 1.0

    query_tag_set = {_normalize_key(tag).replace(" ", "_") for tag in query_tags if tag}
    memory_tag_set = {_normalize_key(tag).replace(" ", "_") for tag in memory_tags if tag}
    overlap = query_tag_set & memory_tag_set
    if overlap:
        score += min(2.0, 0.75 * len(overlap))

    normalized_query_error = normalize_error_type(query_error) or _normalize_key(query_error).replace(" ", "_")
    normalized_memory_error = normalize_error_type(memory_error) or _normalize_key(memory_error).replace(" ", "_")
    if normalized_query_error and normalized_memory_error and normalized_query_error == normalized_memory_error:
        score += 1.0

    return score
