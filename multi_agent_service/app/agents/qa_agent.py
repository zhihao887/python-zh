"""基于 LangChain 的问答智能体。"""
from typing import Dict, Any, List, Optional
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, LLM_MAX_TOKENS, LLM_TEMPERATURE
from app.prompts.qa import QA_SYSTEM_PROMPT, QA_USER_PROMPT
from app.utils.structured_output import invoke_chat_text, invoke_structured_output


class QAOutput(BaseModel):
    """Structured output for the QA agent."""
    answer: str
    explanation: str
    example_code: str = ""
    key_points: List[str] = Field(default_factory=list)


class QAAgent:
    """用于解答学习问题和概念解释的问答智能体。"""

    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL,
            model=DEEPSEEK_MODEL,
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
        )

    def _build_history_context(self, history: list) -> str:
        """从历史记录中构建对话上下文。"""
        if not history:
            return "（无历史记录）"

        context_parts = []
        for turn in history:
            context_parts.append(
                f"【用户】{turn.get('user_query', '')}"
            )
            if turn.get('code_input'):
                context_parts.append(f"【代码】{turn['code_input']}")
            if turn.get('error_input'):
                context_parts.append(f"【错误】{turn['error_input']}")
            context_parts.append(
                f"【{turn.get('agent_type', 'agent')}回答】{turn.get('agent_answer', '')}"
            )
            context_parts.append("---")

        return "\n".join(context_parts)

    async def answer(
        self,
        message: str,
        history: list,
    ) -> Dict[str, Any]:
        """
        使用当前会话上下文回答学习问题。

        返回:
            包含回答和详情的字典
        """
        history_context = self._build_history_context(history)

        user_prompt = QA_USER_PROMPT.format(
            history=history_context,
            message=message,
        )

        try:
            result = await invoke_structured_output(
                llm=self.llm,
                system_prompt=QA_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                model_cls=QAOutput,
            )
        except Exception:
            try:
                answer_text = await invoke_chat_text(
                    llm=self.llm,
                    system_prompt=QA_SYSTEM_PROMPT,
                    user_prompt=user_prompt,
                )
            except Exception:
                answer_text = self._fallback_answer(message)
            result = QAOutput(
                answer=answer_text,
                explanation=answer_text,
                example_code="",
                key_points=[],
            )

        return {
            "answer": result.answer,
            "detail": {
                "context_used": "current_session",
                "history_turns": len(history),
                "explanation": result.explanation,
                "example_code": result.example_code,
                "key_points": result.key_points,
            }
        }

    def _fallback_answer(self, message: str) -> str:
        """LLM 不可用时给出不报错的基础回答。"""
        message_lower = message.lower()
        if "for" in message_lower or "循环" in message:
            return (
                "当前 AI 模型鉴权失败，我先用本地规则回答：Python 的 for 循环常用来遍历一组数据。"
                "例如：\n\n"
                "```python\n"
                "for i in range(3):\n"
                "    print(i)\n"
                "```\n\n"
                "这段代码会依次输出 0、1、2。等 API Key 修好后，我可以继续给你更完整的个性化解释。"
            )
        if "if" in message_lower or "判断" in message:
            return (
                "当前 AI 模型鉴权失败，我先用本地规则回答：Python 用 if/elif/else 做条件判断。"
                "先写条件，条件成立时执行缩进块里的代码。"
            )
        return (
            "当前 AI 模型鉴权失败，服务已切换到本地兜底回答。"
            "请检查 multi_agent_service 的 DEEPSEEK_API_KEY、DEEPSEEK_BASE_URL 和 DEEPSEEK_MODEL 配置。"
        )
