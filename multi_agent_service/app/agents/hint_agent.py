"""基于 LangChain 的提示智能体。"""
from typing import Dict, Any, Optional
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, LLM_MAX_TOKENS, LLM_TEMPERATURE
from app.prompts.hint import HINT_SYSTEM_PROMPT, HINT_USER_PROMPT
from app.utils.structured_output import invoke_chat_text, invoke_structured_output


class HintOutput(BaseModel):
    """Structured output for the hint agent."""
    answer: str
    hint_level: int
    hint: str
    encouragement: str
    next_direction: str


class HintAgent:
    """用于提供渐进式练习提示的提示智能体。"""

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
        for turn in history[-3:]:  # 最近3轮
            context_parts.append(
                f"【用户】{turn.get('user_query', '')}"
            )
            if turn.get('code_input'):
                context_parts.append(f"【代码】{turn['code_input']}")
            context_parts.append(
                f"【{turn.get('agent_type', 'agent')}回答】{turn.get('agent_answer', '')}"
            )
            context_parts.append("---")

        return "\n".join(context_parts)

    async def generate_hint(
        self,
        message: str,
        code: Optional[str],
        history: list,
    ) -> Dict[str, Any]:
        """
        为用户练习生成渐进式提示。

        返回:
            包含提示层级、提示内容、鼓励话语、下一步方向的字典
        """
        history_context = self._build_history_context(history)

        user_prompt = HINT_USER_PROMPT.format(
            history=history_context,
            message=message,
            code=code or "（无代码）",
        )

        try:
            result = await invoke_structured_output(
                llm=self.llm,
                system_prompt=HINT_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                model_cls=HintOutput,
            )
        except Exception:
            try:
                answer_text = await invoke_chat_text(
                    llm=self.llm,
                    system_prompt=HINT_SYSTEM_PROMPT,
                    user_prompt=user_prompt,
                )
            except Exception:
                answer_text = "当前 AI 模型鉴权失败，我先给本地提示：先让程序跑出最小输出，再逐行对照题目要求。"
            result = HintOutput(
                answer=answer_text,
                hint_level=1,
                hint=answer_text,
                encouragement="先从最核心的思路出发，不要急着写完整答案。",
                next_direction="把问题拆成更小的一步，再尝试继续。",
            )

        return {
            "answer": result.answer,
            "detail": {
                "hint_level": result.hint_level,
                "hint": result.hint,
                "encouragement": result.encouragement,
                "next_direction": result.next_direction,
                "note": "提示应引导用户思考，而不是直接给出完整答案",
            }
        }
