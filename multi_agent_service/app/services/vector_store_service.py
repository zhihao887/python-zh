"""向量存储服务。"""
from typing import List, Tuple
import numpy as np

from app.repositories.vector_repository import VectorRepository
from app.schemas.storage import VectorDocument
from app.utils.text import build_vector_text


class VectorStoreService:
    """向量存储和检索服务。"""

    def __init__(self):
        self.repo = VectorRepository()

    async def init_index(self):
        """初始化向量索引。"""
        await self.repo.init_index()

    async def index_memory(
        self,
        memory_id: str,
        raw_id: str | None,
        question_summary: str,
        code_input: str | None,
        error_input: str | None,
        answer_summary: str,
        topic: str,
        knowledge_tags: List[str],
        embedding: np.ndarray,
    ) -> None:
        """
        将记忆记录索引为向量文档。
        遵循设计文档 5.3.2 节的向量文本构建方式。
        """
        text = build_vector_text(
            question_summary=question_summary,
            code_input=code_input,
            error_input=error_input,
            answer_summary=answer_summary,
            topic=topic,
            knowledge_tags=knowledge_tags,
        )

        doc = VectorDocument(
            doc_id=memory_id,
            text=text,
            metadata={
                "memory_id": memory_id,
                "raw_id": raw_id,
                "topic": topic,
                "knowledge_tags": knowledge_tags,
            },
        )

        self.repo.add_document(doc, embedding)

    async def index_raw(
        self,
        raw_id: str,
        text: str,
        embedding: np.ndarray,
        metadata: dict = None,
    ) -> None:
        """索引原始交互。"""
        doc = VectorDocument(
            doc_id=raw_id,
            text=text,
            metadata=metadata or {},
        )
        self.repo.add_document(doc, embedding)

    def search_in_candidates(
        self,
        query_embedding: np.ndarray,
        candidate_ids: List[str],
        top_k: int = 3,
    ) -> List[Tuple[str, float]]:
        """
        阶段2检索：在候选集中搜索。
        返回 (doc_id, similarity_score) 元组。
        """
        return self.repo.search_in_candidates(
            query_embedding=query_embedding,
            candidate_ids=candidate_ids,
            top_k=top_k,
        )

    def get_document(self, doc_id: str) -> VectorDocument | None:
        """根据 ID 获取向量文档。"""
        return self.repo.get_document(doc_id)

    def health_check(self) -> dict:
        """
        健康检查：验证向量索引已加载且可访问。
        返回包含向量文档数量和索引文件路径的字典。
        """
        return self.repo.health_check()
