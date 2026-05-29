"""基于 LangChain 的个性化智能体。"""
from typing import Dict, Any, List, Optional
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, LLM_MAX_TOKENS, LLM_TEMPERATURE
from app.prompts.personalized import PERSONALIZED_SYSTEM_PROMPT, PERSONALIZED_USER_PROMPT
from app.utils.structured_output import invoke_chat_text, invoke_structured_output


class PersonalizedOutput(BaseModel):
    """Structured output for the personalized agent."""
    answer: str
    summary: str
    relevant_past: List[Any] = Field(default_factory=list)
    weakness_areas: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)


class PersonalizedAgent:
    """用于跨会话检索增强总结的个性化智能体。"""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            model=DEEPSEEK_MODEL,
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )

    async def summarize(
        self,
        message: str,
        topic: Optional[str],
        retrieved_histories: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        基于检索到的历史记录生成个性化总结。

        参数:
            message: 当前用户问题
            topic: 当前主题
            retrieved_histories: 两阶段检索得到的 Top-K 历史单元

        返回:
            包含总结、相关过去记录、薄弱领域、建议的字典
        """
        if not retrieved_histories:
            return {
                "answer": "暂无相关历史记录。",
                "detail": {
                    "relevant_past": [],
                    "weakness_areas": [],
                    "suggestions": [],
                }
            }

        # 格式化检索到的历史记录以供提示使用
        history_text = self._format_retrieved_histories(retrieved_histories)

        user_prompt = PERSONALIZED_USER_PROMPT.format(
            message=message,
            topic=topic or "通用",
            retrieved_histories=history_text,
        )

        try:
            result = await invoke_structured_output(
                llm=self.llm,
                system_prompt=PERSONALIZED_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                model_cls=PersonalizedOutput,
            )
        except Exception:
            try:
                answer_text = await invoke_chat_text(
                    llm=self.llm,
                    system_prompt=PERSONALIZED_SYSTEM_PROMPT,
                    user_prompt=user_prompt,
                )
            except Exception:
                answer_text = "当前 AI 模型鉴权失败，我先根据本地历史记录生成简要建议。"
            result = PersonalizedOutput(
                answer=answer_text,
                summary=answer_text,
                relevant_past=[],
                weakness_areas=self._extract_weakness_areas(retrieved_histories),
                suggestions=self._generate_suggestions(retrieved_histories),
            )

        relevant_past = []
        for index, history in enumerate(retrieved_histories[:3]):
            relation = result.relevant_past[index] if index < len(result.relevant_past) else ""
            if isinstance(relation, dict):
                relation = relation.get("与当前问题的关联") or relation.get("relation") or str(relation)
            relevant_past.append(
                {
                    "topic": history.get("topic"),
                    "question_summary": history.get("question_summary"),
                    "answer_summary": history.get("answer_summary"),
                    "score": history.get("rerank_score", history.get("score", 0)),
                    "relation": relation,
                }
            )

        return {
            "answer": result.answer,
            "detail": {
                "summary": result.summary,
                "relevant_past": relevant_past,
                "weakness_areas": result.weakness_areas or self._extract_weakness_areas(retrieved_histories),
                "suggestions": result.suggestions or self._generate_suggestions(retrieved_histories),
            }
        }

    def _format_retrieved_histories(self, histories: List[Dict[str, Any]]) -> str:
        """格式化检索到的历史记录以供提示使用。"""
        parts = []
        for i, h in enumerate(histories, 1):
            parts.append(
                f"=== 历史记录 {i} (相关性: {h.get('score', 0):.3f}) ===\n"
                f"主题: {h.get('topic', 'N/A')}\n"
                f"智能体类型: {h.get('agent_type', 'N/A')}\n"
                f"问题摘要: {h.get('question_summary', 'N/A')}\n"
                f"回答摘要: {h.get('answer_summary', 'N/A')}\n"
                f"问题状态: {h.get('problem_status', 'N/A')}\n"
                f"掌握信号: {h.get('mastery_signal', 'N/A')}"
            )
        return "\n\n".join(parts)

    def _extract_weakness_areas(self, histories: List[Dict[str, Any]]) -> List[str]:
        """从检索到的历史记录中提取薄弱领域。"""
        weaknesses = []
        for h in histories:
            if h.get("mastery_signal") == "weak" or h.get("problem_status") in ["unsolved", "repeated"]:
                topic = h.get("topic", "未知主题")
                if topic not in weaknesses:
                    weaknesses.append(topic)
        return weaknesses

    def _generate_suggestions(self, histories: List[Dict[str, Any]]) -> List[str]:
        """基于历史模式生成学习建议。"""
        suggestions = []

        # 分析模式
        unsolved_count = sum(1 for h in histories if h.get("problem_status") == "unsolved")
        weak_count = sum(1 for h in histories if h.get("mastery_signal") == "weak")

        if unsolved_count > 0:
            suggestions.append("建议加强基础概念的理解")
        if weak_count > 0:
            suggestions.append("建议多做练习来巩固知识")

        # 检查是否重复犯错
        topics = [h.get("topic") for h in histories]
        if len(topics) != len(set(topics)):
            suggestions.append("注意避免重复犯同样的错误")

        if not suggestions:
            suggestions.append("继续保持当前的学习状态")

        return suggestions
