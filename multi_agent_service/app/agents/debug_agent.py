"""基于 LangChain 的调试智能体。"""
from typing import Dict, Any, Optional
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, LLM_MAX_TOKENS, LLM_TEMPERATURE
from app.prompts.debug import DEBUG_SYSTEM_PROMPT, DEBUG_USER_PROMPT
from app.utils.structured_output import invoke_chat_text, invoke_structured_output


class DebugOutput(BaseModel):
    """Structured output for the debug agent."""
    answer: str
    error_type: str
    root_cause: str
    fix_suggestion: str
    fixed_code: str = ""
    prevention_tip: str


class DebugAgent:
    """用于代码错误分析和修复的调试智能体。"""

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

    async def debug(
        self,
        message: str,
        code: Optional[str],
        error_message: Optional[str],
        history: list,
    ) -> Dict[str, Any]:
        """
        分析代码错误并提供修复建议。

        返回:
            包含错误分析、根因、修复建议、修正代码、预防提示的字典
        """
        history_context = self._build_history_context(history)

        # 检测编程语言（默认为 python）
        language = "python"
        if code:
            if "def " in code or "class " in code or "import " in code:
                language = "python"

        user_prompt = DEBUG_USER_PROMPT.format(
            history=history_context,
            language=language,
            code=code or "（无代码）",
            error_message=error_message or "（无错误信息）",
        )

        try:
            result = await invoke_structured_output(
                llm=self.llm,
                system_prompt=DEBUG_SYSTEM_PROMPT,
                user_prompt=user_prompt,
                model_cls=DebugOutput,
            )
        except Exception:
            try:
                answer_text = await invoke_chat_text(
                    llm=self.llm,
                    system_prompt=DEBUG_SYSTEM_PROMPT,
                    user_prompt=user_prompt,
                )
            except Exception:
                answer_text = self._fallback_debug_answer(code, error_message)
            detected_error = self._extract_error_type(error_message or answer_text)
            result = DebugOutput(
                answer=answer_text,
                error_type=detected_error,
                root_cause=answer_text,
                fix_suggestion=answer_text,
                fixed_code=code or "",
                prevention_tip="建议结合报错信息和代码上下文继续验证修复结果。",
            )

        return {
            "answer": result.answer,
            "detail": {
                "error_type": result.error_type,
                "root_cause": result.root_cause,
                "fix_suggestion": result.fix_suggestion,
                "fixed_code": result.fixed_code,
                "prevention_tip": result.prevention_tip,
                "original_code": code,
            }
        }

    def _extract_error_type(self, text: str) -> str:
        """Extract common Python error types from free-form text."""
        error_types = [
            "SyntaxError", "IndentationError", "NameError", "TypeError",
            "IndexError", "KeyError", "ValueError", "AttributeError",
            "ImportError", "RuntimeError", "ZeroDivisionError",
        ]
        for err in error_types:
            if err in text:
                return err
        return "UnknownError"

    def _fallback_debug_answer(self, code: Optional[str], error_message: Optional[str]) -> str:
        """LLM 不可用时返回基础调试建议，避免接口 500。"""
        error_type = self._extract_error_type(error_message or "")
        if error_type == "SyntaxError":
            return "当前 AI 模型鉴权失败，我先给本地建议：优先检查冒号、括号、引号是否成对，以及每一行语法是否完整。"
        if error_type == "NameError":
            return "当前 AI 模型鉴权失败，我先给本地建议：检查变量是否先定义再使用，变量名大小写和拼写要完全一致。"
        if error_type == "IndentationError":
            return "当前 AI 模型鉴权失败，我先给本地建议：检查 if、for、def 后面的代码块缩进是否统一。"
        return "当前 AI 模型鉴权失败，我先给本地建议：先看第一条报错，定位行号，再从变量名、缩进、括号和输出目标逐项排查。"
