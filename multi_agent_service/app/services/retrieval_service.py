"""检索服务，协调粗检索和细检索。"""
from typing import List, Dict, Any, Optional

from app.services.memory_store_service import MemoryStoreService
from app.services.vector_store_service import VectorStoreService
from app.utils.time import time_decay_score
from app.utils.topic_taxonomy import infer_learning_context, score_memory_topic_relevance


class RetrievalService:
    """
    两阶段检索服务。
    阶段1：结构化粗检索
    阶段2：在候选集中进行向量细粒度检索
    """

    def __init__(
        self,
        memory_store: MemoryStoreService,
        vector_store: VectorStoreService,
    ):
        self.memory_store = memory_store
        self.vector_store = vector_store

    async def coarse_retrieve_for_personalized(
        self,
        user_id: str,
        message: str,
        topic: Optional[str],
        subtopic: Optional[str] = None,
        agent_type: Optional[str] = None,
        error_type: Optional[str] = None,
        limit: int = 50,
    ):
        """
        阶段1检索：结构化粗检索。

        使用 SQL-based coarse retrieval 缩小候选范围，
        如果返回空则回退到获取全部记忆。
        在候选集上计算粗粒度相关性分数并返回排序后的候选。
        """
        query_context = infer_learning_context(
            message=message,
            llm_topic=topic,
            llm_subtopic=subtopic,
            error_type=error_type,
        )

        # Use SQL-based coarse retrieval from repository to narrow down candidates first
        # This avoids loading all user memories into Python memory
        memories = await self.memory_store.coarse_retrieve(
            user_id=user_id,
            topic=query_context["topic"] or topic,
            agent_type=agent_type,
            error_type=error_type,
            limit=100,  # Get more candidates for re-ranking
        )

        # If coarse retrieval returns empty, fall back to getting all memories
        if not memories:
            memories = await self.memory_store.get_user_memories(user_id)

        filtered = []
        for memory in memories:
            # Always filter out personalized summaries
            if memory.agent_type == "personalized" or memory.intent == "personalized_summary":
                continue

            memory_tags = list(memory.knowledge_tags or [])
            if memory.subtopic:
                memory_tags.append(memory.subtopic)
            if memory.topic:
                memory_tags.append(memory.topic)

            coarse_score = score_memory_topic_relevance(
                query_topic=query_context["topic"],
                query_subtopic=query_context["subtopic"],
                query_tags=query_context["knowledge_tags"],
                memory_topic=memory.topic,
                memory_subtopic=memory.subtopic,
                memory_tags=memory_tags,
                query_error=error_type,
                memory_error=memory.error_type,
            )

            # Recency is a weak tiebreaker here; semantic rerank still happens later.
            coarse_score += 0.2 * time_decay_score(memory.created_at, half_life_days=60)

            if coarse_score > 0:
                filtered.append((coarse_score, memory))

        if not filtered:
            return []

        filtered.sort(key=lambda item: (item[0], item[1].created_at), reverse=True)

        # Return dicts with coarse_score included instead of Pydantic objects
        # to avoid issues with extra fields on StructuredMemory
        deduped = []
        seen_questions = set()
        for coarse_score, memory in filtered:
            normalized_question = (memory.question_summary or "").strip()
            if normalized_question in seen_questions:
                continue
            seen_questions.add(normalized_question)
            deduped.append({
                "memory_id": memory.memory_id,
                "raw_id": memory.raw_id,
                "user_id": memory.user_id,
                "session_id": memory.session_id,
                "topic": memory.topic,
                "subtopic": memory.subtopic,
                "agent_type": memory.agent_type,
                "intent": memory.intent,
                "error_type": memory.error_type,
                "knowledge_tags": memory.knowledge_tags,
                "question_summary": memory.question_summary,
                "answer_summary": memory.answer_summary,
                "problem_status": memory.problem_status,
                "mastery_signal": memory.mastery_signal,
                "created_at": memory.created_at,
                "coarse_score": coarse_score,
            })
            if len(deduped) >= limit:
                break

        return deduped
