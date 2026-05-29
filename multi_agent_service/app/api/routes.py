"""API 路由"""
from collections import Counter
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, LLM_MAX_TOKENS, LLM_TEMPERATURE
from app.schemas.request import ChatRequest, ExerciseGenerationRequest
from app.schemas.response import ChatResponse, ExerciseGenerationResponse, SessionHistoryResponse, SessionListResponse
from app.utils.response_formatter import normalize_chat_output

router = APIRouter()

TOPIC_LABELS = {
    "python_basics": "Python 基础",
    "data_structures": "数据结构",
    "control_flow": "流程控制",
    "functions": "函数",
    "oop": "面向对象",
    "modules": "模块与包",
    "file_io": "文件读写",
    "error_handling": "异常处理",
    "web_backend": "Web 后端",
    "general": "Python 入门",
}

SUBTOPIC_LABELS = {
    "dictionary": "字典",
    "list": "列表",
    "tuple": "元组",
    "set": "集合",
    "operators": "变量与运算符",
    "conditionals": "判断语句",
    "loops": "循环",
}

# Global graph runner (initialized in main)
_graph_runner = None
_services = {}


def set_graph_runner(runner):
    """设置图运行器（从 main.py 调用）"""
    global _graph_runner
    _graph_runner = runner


def set_services(services):
    """设置服务字典（从 main.py 调用）"""
    global _services
    _services = services


def _topic_label(topic: str | None, subtopic: str | None = None) -> str:
    if subtopic:
        return SUBTOPIC_LABELS.get(subtopic, subtopic.replace("_", " "))
    if topic:
        return TOPIC_LABELS.get(topic, topic.replace("_", " "))
    return "Python 学习"


def _unique_recent_labels(memories, limit: int = 5):
    labels = []
    for memory in memories:
        label = _topic_label(memory.topic, memory.subtopic)
        if label not in labels:
            labels.append(label)
        if len(labels) >= limit:
            break
    return labels


def _top_labels(counter: Counter, limit: int = 4):
    return [label for label, _ in counter.most_common(limit)]


def _build_profile(memories):
    if not memories:
        return {
            "levelSummary": "开始提问后，系统会逐步形成你的学习画像。",
            "strengths": [],
            "weaknesses": [],
            "recentTopics": [],
            "suggestedNextSteps": [],
            "updatedAt": None,
        }

    topic_counter = Counter()
    weak_counter = Counter()
    strength_counter = Counter()

    for memory in memories:
        label = _topic_label(memory.topic, memory.subtopic)
        topic_counter[label] += 1
        if memory.mastery_signal == "weak" or memory.problem_status in {"unsolved", "repeated"} or memory.agent_type == "debug":
            weak_counter[label] += 1
        if memory.problem_status == "solved" and memory.mastery_signal in {"normal", "good"}:
            strength_counter[label] += 1

    recent_topics = _unique_recent_labels(memories)
    strengths = _top_labels(strength_counter, 4)
    weaknesses = _top_labels(weak_counter, 4)
    if not weaknesses:
        weaknesses = recent_topics[:3]

    focus = "、".join(recent_topics[:3]) if recent_topics else "Python 基础"
    level_summary = f"已记录 {len(memories)} 次学习互动，最近主要关注 {focus}。"
    next_steps = [
        f"围绕「{topic}」再做 1-2 个小练习，并把卡住的地方继续发给助手。"
        for topic in weaknesses[:3]
    ]
    if not next_steps:
        next_steps = ["继续提出具体问题，系统会根据你的对话逐步更新学习建议。"]

    updated_at = max((memory.created_at for memory in memories if memory.created_at), default=None)
    return {
        "levelSummary": level_summary,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recentTopics": recent_topics,
        "suggestedNextSteps": next_steps,
        "updatedAt": updated_at,
    }


@router.post("/agent/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> Dict[str, Any]:
    """
    多智能体系统的主要聊天端点。

    接收用户请求，通过 LangGraph 状态机路由，
    并返回统一响应。
    """
    if _graph_runner is None:
        raise HTTPException(status_code=500, detail="Graph not initialized")

    try:
        if request.session_id:
            session_service = _services.get("session_service")
            if session_service is None:
                raise HTTPException(status_code=500, detail="Session service not initialized")

            existing_session = await session_service.get_session(
                request.session_id,
                user_id=request.user_id,
            )
            if existing_session is None:
                raise HTTPException(status_code=404, detail="Session not found")

        # Build initial state
        initial_state = {
            "user_id": request.user_id,
            "message": request.message,
            "code": request.code,
            "error_message": request.error_message,
            "current_session_id": request.session_id or "",
            "current_session_history": [],
            "intent": "",
            "selected_agent": "",
            "topic": None,
            "subtopic": None,
            "error_type": None,
            "knowledge_tags": [],
            "raw_id": "",
            "memory_id": "",
            "structured_candidates": [],
            "retrieved_histories": [],
            "final_answer": "",
            "final_detail": {},
            "trace": {},
        }

        # Run graph
        final_state = await _graph_runner.ainvoke(initial_state)

        # Handle both dict and Pydantic model responses
        if hasattr(final_state, 'model_dump'):
            # It's a Pydantic model
            final_state_dict = final_state.model_dump()
        elif isinstance(final_state, dict):
            # It's a dict or dict-like object
            final_state_dict = dict(final_state)
        else:
            final_state_dict = final_state

        agent_type = final_state_dict.get("selected_agent", "unknown")
        intent = final_state_dict.get("intent", "unknown")
        answer, detail = normalize_chat_output(
            agent_type=agent_type,
            intent=intent,
            final_answer=final_state_dict.get("final_answer", ""),
            raw_detail=final_state_dict.get("final_detail", {}),
        )

        # Build response
        response = ChatResponse(
            status="success",
            agent_type=agent_type,
            intent=intent,
            answer=answer,
            detail=detail,
            trace=final_state_dict.get("trace", {}),
            session_id=final_state_dict.get("current_session_id"),
            raw_id=final_state_dict.get("raw_id"),
            memory_id=final_state_dict.get("memory_id"),
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agent/exercise-generation", response_model=ExerciseGenerationResponse)
async def exercise_generation(request: ExerciseGenerationRequest) -> Dict[str, Any]:
    """Generate teacher exercises without creating a learning session or memory."""
    try:
        llm = ChatOpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            model=DEEPSEEK_MODEL,
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )
        messages = [
            SystemMessage(content="你是 Python 初学者课程的教师出题助手。只返回可解析 JSON。"),
            HumanMessage(content=request.prompt),
        ]
        try:
            response = await llm.bind(response_format={"type": "json_object"}).ainvoke(messages)
        except Exception:
            response = await llm.ainvoke(messages)
        answer = getattr(response, "content", response)
        if isinstance(answer, list):
            answer = "".join(
                item if isinstance(item, str) else str(item.get("text", ""))
                for item in answer
            )
        return {
            "status": "success",
            "answer": str(answer).strip(),
        }
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@router.get("/users/{user_id}/profile")
async def get_user_profile(user_id: str) -> Dict[str, Any]:
    memory_store_service = _services.get("memory_store_service")
    if memory_store_service is None:
        raise HTTPException(status_code=500, detail="Memory service not initialized")

    memories = await memory_store_service.get_user_memories(user_id)
    return _build_profile(memories)


@router.get("/users/{user_id}/sessions", response_model=SessionListResponse)
async def list_user_sessions(user_id: str) -> Dict[str, Any]:
    """获取用户的历史会话列表，供 Java 后端展示历史记录。"""
    session_service = _services.get("session_service")
    if session_service is None:
        raise HTTPException(status_code=500, detail="Session service not initialized")

    sessions = await session_service.list_user_sessions(user_id)
    return {
        "user_id": user_id,
        "sessions": sessions,
    }


@router.get("/users/{user_id}/sessions/{session_id}", response_model=SessionHistoryResponse)
async def get_session_history(user_id: str, session_id: str) -> Dict[str, Any]:
    """获取某个历史会话的完整对话轮次。"""
    session_service = _services.get("session_service")
    if session_service is None:
        raise HTTPException(status_code=500, detail="Session service not initialized")

    history = await session_service.get_session_history_detail(user_id, session_id)
    if history is None:
        raise HTTPException(status_code=404, detail="Session not found")

    return history


@router.get("/health")
async def health():
    """
    健康检查端点。

    验证以下关键依赖的就绪状态：
    1. Graph 已初始化（_graph_runner 非空）
    2. 数据库连接可用（session_service.health_check()）
    3. 向量索引可访问（vector_store_service.health_check()）
    """
    checks = {}

    # 1. Graph 初始化检查
    checks["graph"] = "ready" if _graph_runner is not None else "not_initialized"

    # 2. 数据库连接检查
    if _services:
        session_service = _services.get("session_service")
        vector_store_service = _services.get("vector_store_service")

        if session_service:
            try:
                db_ok = await session_service.health_check()
                checks["database"] = "ready" if db_ok else "unavailable"
            except Exception:
                checks["database"] = "unavailable"
        else:
            checks["database"] = "not_configured"

        # 3. 向量索引检查
        if vector_store_service:
            try:
                vector_info = vector_store_service.health_check()
                checks["vector_index"] = vector_info
            except Exception:
                checks["vector_index"] = "unavailable"
        else:
            checks["vector_index"] = "not_configured"
    else:
        checks["database"] = "not_configured"
        checks["vector_index"] = "not_configured"

    # 总体状态：所有关键依赖就绪才算 healthy
    is_healthy = (
        checks.get("graph") == "ready"
        and checks.get("database") == "ready"
    )

    return {
        "status": "healthy" if is_healthy else "unhealthy",
        "checks": checks,
    }
