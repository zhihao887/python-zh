"""重排序服务，使用加权评分。"""
from typing import List, Dict, Any
from datetime import datetime

from app.config import RERANK_WEIGHTS
from app.utils.time import time_decay_score


class RerankService:
    """
    实现加权评分公式的重排序服务。
    Score = 0.50 * S_sem + 0.20 * S_topic + 0.10 * S_error
          + 0.05 * S_agent + 0.05 * S_time + 0.10 * S_status
    """

    def __init__(self):
        self.weights = RERANK_WEIGHTS

    def calculate_topic_score(
        self,
        retrieved_topic: str,
        query_topic: str,
        retrieved_subtopic: str | None = None,
        query_subtopic: str | None = None,
    ) -> float:
        """
        S_topic：主题匹配分数。
        如果主题完全匹配返回 1.0，部分匹配返回 0.5，否则返回 0.0。
        """
        if query_subtopic and retrieved_subtopic:
            retrieved_subtopic_lower = retrieved_subtopic.lower()
            query_subtopic_lower = query_subtopic.lower()
            if retrieved_subtopic_lower == query_subtopic_lower:
                return 1.0
            if (
                retrieved_subtopic_lower in query_subtopic_lower
                or query_subtopic_lower in retrieved_subtopic_lower
            ):
                return 0.8

        if not retrieved_topic or not query_topic:
            return 0.0

        retrieved_topic_lower = retrieved_topic.lower()
        query_topic_lower = query_topic.lower()

        if retrieved_topic_lower == query_topic_lower:
            return 0.9 if query_subtopic else 1.0
        elif retrieved_topic_lower in query_topic_lower or query_topic_lower in retrieved_topic_lower:
            return 0.5
        return 0.0

    def calculate_error_score(self, retrieved_error: str | None, query_error: str | None) -> float:
        """
        S_error：错误类型匹配分数。
        如果错误类型完全相同返回 1.0，部分匹配返回 0.5，否则返回 0.0。
        """
        if not retrieved_error or not query_error:
            return 0.0

        retrieved_lower = retrieved_error.lower()
        query_lower = query_error.lower()

        if retrieved_lower == query_lower:
            return 1.0
        elif any(word in retrieved_lower for word in query_lower.split()):
            return 0.5
        return 0.0

    def calculate_agent_score(self, retrieved_agent: str, query_agent: str) -> float:
        """
        S_agent：智能体类型匹配分数。
        如果智能体类型相同返回 1.0。
        """
        if retrieved_agent.lower() == query_agent.lower():
            return 1.0
        return 0.0

    def calculate_time_score(self, created_at: datetime) -> float:
        """
        S_time：使用衰减函数计算的时间衰减分数。
        """
        return time_decay_score(created_at, half_life_days=30)

    def calculate_status_score(self, problem_status: str, mastery_signal: str) -> float:
        """
        S_status：问题状态/薄弱信号分数。
        未解决/薄弱领域给予更高分数（对学习更有价值）。
        """
        status_scores = {
            "unsolved": 1.0,
            "repeated": 0.8,
            "unknown": 0.5,
            "solved": 0.2,
        }

        mastery_scores = {
            "weak": 1.0,
            "unknown": 0.5,
            "normal": 0.3,
            "good": 0.1,
        }

        s_status = status_scores.get(problem_status, 0.5)
        s_mastery = mastery_scores.get(mastery_signal, 0.5)

        return 0.6 * s_status + 0.4 * s_mastery

    def rerank(
        self,
        retrieved_items: List[Dict[str, Any]],
        query_topic: str,
        query_subtopic: str | None,
        query_agent: str,
        query_error: str | None,
        semantic_scores: List[float],
    ) -> List[Dict[str, Any]]:
        """
        对检索结果应用加权重排序公式。

        参数:
            retrieved_items: 检索到的记忆项列表
            query_topic: 当前主题
            query_agent: 当前智能体类型
            query_error: 当前错误类型
            semantic_scores: 向量相似度分数 (S_sem)

        返回:
            带总分的重排序结果
        """
        if not retrieved_items:
            return []

        reranked = []
        for i, item in enumerate(retrieved_items):
            s_sem = semantic_scores[i] if i < len(semantic_scores) else 0.0
            s_topic = self.calculate_topic_score(
                item.get("topic", ""),
                query_topic,
                item.get("subtopic"),
                query_subtopic,
            )
            s_error = self.calculate_error_score(item.get("error_type"), query_error)
            s_agent = self.calculate_agent_score(item.get("agent_type", ""), query_agent)

            # 如果 created_at 是字符串则解析
            created_at = item.get("created_at", "")
            if isinstance(created_at, str):
                try:
                    created_at = datetime.fromisoformat(created_at)
                except ValueError:
                    created_at = datetime.now()

            s_time = self.calculate_time_score(created_at)
            s_status = self.calculate_status_score(
                item.get("problem_status", "unknown"),
                item.get("mastery_signal", "unknown"),
            )

            total_score = (
                self.weights["semantic"] * s_sem
                + self.weights["topic"] * s_topic
                + self.weights["error"] * s_error
                + self.weights["agent"] * s_agent
                + self.weights["time"] * s_time
                + self.weights["status"] * s_status
            )

            item["rerank_score"] = total_score
            item["score_breakdown"] = {
                "s_sem": s_sem,
                "s_topic": s_topic,
                "s_error": s_error,
                "s_agent": s_agent,
                "s_time": s_time,
                "s_status": s_status,
            }

            reranked.append(item)

        # 按总分降序排列
        reranked.sort(key=lambda x: x["rerank_score"], reverse=True)
        return reranked
