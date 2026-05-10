"""基于 LangChain 的分析智能体。"""
from typing import Dict, Any, List, Optional
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, LLM_MAX_TOKENS, LLM_TEMPERATURE
from app.prompts.analyzer import ANALYZER_SYSTEM_PROMPT, ANALYZER_USER_PROMPT
from app.utils.text import truncate_text
from app.utils.structured_output import invoke_structured_output
from app.utils.topic_taxonomy import infer_learning_context


class AnalyzerOutput(BaseModel):
    """分析器的结构化输出。"""
    intent: str
    selected_agent: str
    topic: Optional[str] = None
    subtopic: Optional[str] = None
    error_type: Optional[str] = None
    knowledge_tags: List[str] = Field(default_factory=list)


class AnalyzerAgent:
    """用于意图识别和智能体路由的分析智能体。"""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            model=DEEPSEEK_MODEL,
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )

    def _build_history_summary(self, history: list) -> str:
        """构建对话历史摘要。"""
        if not history:
            return "（无历史记录）"

        summary_parts = []
        for turn in history[-5:]:  # 最近5轮
            summary_parts.append(
                f"轮次{turn.get('turn_id', '?')}: "
                f"用户: {truncate_text(turn.get('user_query', ''), 100)} "
                f"-> 智能体({turn.get('agent_type', '?')}): {truncate_text(turn.get('agent_answer', ''), 100)}"
            )
        return "\n".join(summary_parts)

    async def analyze(
        self,
        user_id: str,
        message: str,
        code: Optional[str],
        error_message: Optional[str],
        history: list,
    ) -> Dict[str, Any]:
        """
        分析用户请求并确定意图和选定的智能体。

        返回:
            包含意图、选定智能体、主题、子主题、错误类型的字典
        """
        history_summary = self._build_history_summary(history)

        user_prompt = ANALYZER_USER_PROMPT.format(
            user_id=user_id,
            message=message,
            code=code or "（无代码）",
            error_message=error_message or "（无错误信息）",
            history_summary=history_summary,
        )

        try:
            result = await invoke_structured_output(
                llm=self.llm,
                system_prompt=ANALYZER_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                model_cls=AnalyzerOutput,
            )
            normalized_context = infer_learning_context(
                message=message,
                code=code,
                error_message=error_message,
                llm_topic=result.topic,
                llm_subtopic=result.subtopic,
                error_type=result.error_type,
            )
            payload = result.model_dump()
            payload.update(normalized_context)
            if not payload.get("error_type") and normalized_context.get("normalized_error_type"):
                payload["error_type"] = normalized_context["normalized_error_type"]
            return payload
        except Exception:
            # 备用方案：简单的基于规则的分析
            return self._fallback_analysis(message, code, error_message)

    def _fallback_analysis(
        self,
        message: str,
        code: Optional[str],
        error_message: Optional[str],
    ) -> Dict[str, Any]:
        """当 LLM 失败时的备用基于规则的分析。"""
        message_lower = message.lower()
        normalized_context = infer_learning_context(
            message=message,
            code=code,
            error_message=error_message,
            error_type=self._extract_error_type(error_message or message) if (error_message or "错" in message or "报" in message or "error" in message_lower) else None,
        )

        # 检查错误相关的关键词
        if error_message or "错" in message or "报" in message or "error" in message_lower:
            return {
                "intent": "code_debug",
                "selected_agent": "debug",
                "topic": normalized_context["topic"],
                "subtopic": normalized_context["subtopic"],
                "knowledge_tags": normalized_context["knowledge_tags"],
                "error_type": normalized_context["normalized_error_type"] or self._extract_error_type(error_message or message),
            }

        # 检查提示相关的关键词
        if "提示" in message or "卡" in message or "不会" in message or "做不出来" in message:
            return {
                "intent": "exercise_hint",
                "selected_agent": "hint",
                "topic": normalized_context["topic"],
                "subtopic": normalized_context["subtopic"],
                "knowledge_tags": normalized_context["knowledge_tags"],
                "error_type": None,
            }

        # 检查个性化/历史相关的关键词
        if "历史" in message or "之前" in message or "总结" in message:
            return {
                "intent": "personalized_summary",
                "selected_agent": "personalized",
                "topic": normalized_context["topic"],
                "subtopic": normalized_context["subtopic"],
                "knowledge_tags": normalized_context["knowledge_tags"],
                "error_type": None,
            }

        # 默认使用问答智能体
        return {
            "intent": "learning_qa",
            "selected_agent": "qa",
            "topic": normalized_context["topic"],
            "subtopic": normalized_context["subtopic"],
            "knowledge_tags": normalized_context["knowledge_tags"],
            "error_type": None,
        }

    def _extract_error_type(self, text: str) -> str:
        """从文本中提取错误类型。"""
        error_types = [
            "SyntaxError", "IndentationError", "NameError", "TypeError",
            "IndexError", "KeyError", "ValueError", "AttributeError",
            "ImportError", "RuntimeError", "ZeroDivisionError",
        ]
        for err in error_types:
            if err in text:
                return err
        return "UnknownError"
