"""LangGraph 分析器节点"""
from typing import Dict, Any, Union
from pydantic import BaseModel
from app.agents.analyzer_agent import AnalyzerAgent


def get_state_value(state: Union[Dict, BaseModel], key: str, default: Any = None) -> Any:
    """从状态中获取值，同时处理 dict 和 Pydantic 模型"""
    if isinstance(state, dict):
        return state.get(key, default)
    return getattr(state, key, default)


async def analyzer_node(state: Union[Dict[str, Any], BaseModel], services: Dict[str, Any]) -> Dict[str, Any]:
    """
    分析用户请求并确定意图和选定的智能体。
    更新字段：intent, selected_agent, topic, subtopic, error_type
    """
    analyzer_agent: AnalyzerAgent = services["analyzer_agent"]

    result = await analyzer_agent.analyze(
        user_id=get_state_value(state, "user_id", ""),
        message=get_state_value(state, "message", ""),
        code=get_state_value(state, "code"),
        error_message=get_state_value(state, "error_message"),
        history=get_state_value(state, "current_session_history", []),
    )

    # Update trace with analyzer output for observability
    trace = get_state_value(state, "trace", {})
    if isinstance(trace, dict):
        trace["used_agents"] = trace.get("used_agents", []) + ["analyzer"]
        trace["analyzer_output"] = {
            "intent": result.get("intent", "learning_qa"),
            "selected_agent": result.get("selected_agent", "qa"),
            "topic": result.get("topic"),
            "subtopic": result.get("subtopic"),
            "error_type": result.get("error_type"),
        }
    else:
        trace = {
            "used_agents": ["analyzer"],
            "analyzer_output": {
                "intent": result.get("intent", "learning_qa"),
                "selected_agent": result.get("selected_agent", "qa"),
                "topic": result.get("topic"),
                "subtopic": result.get("subtopic"),
                "error_type": result.get("error_type"),
            },
        }

    return {
        "intent": result.get("intent", "learning_qa"),
        "selected_agent": result.get("selected_agent", "qa"),
        "topic": result.get("topic"),
        "subtopic": result.get("subtopic"),
        "error_type": result.get("error_type"),
        "knowledge_tags": result.get("knowledge_tags", []),
        "trace": trace,
    }
