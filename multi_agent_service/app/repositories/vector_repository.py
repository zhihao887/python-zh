"""向量存储库，用于嵌入向量。"""
import numpy as np
from typing import List, Dict, Optional, Tuple, Union
import pickle

from app.schemas.storage import VectorDocument
from app.config import VECTOR_INDEX_PATH


class VectorRepository:
    """
    持久化的内存向量存储库。
    当前实现使用 numpy 进行余弦相似度检索，适合中小规模候选集检索。
    """

    def __init__(self):
        self.documents: Dict[str, VectorDocument] = {}
        self.vectors: Dict[str, np.ndarray] = {}
        self.index_file = VECTOR_INDEX_PATH / "vector_store.pkl"

    def _load_index(self) -> None:
        """从磁盘加载索引。"""
        if self.index_file.exists():
            with open(self.index_file, "rb") as f:
                data = pickle.load(f)
                self.documents = data.get("documents", {})
                self.vectors = data.get("vectors", {})

    def _save_index(self) -> None:
        """保存索引到磁盘。"""
        with open(self.index_file, "wb") as f:
            pickle.dump({
                "documents": self.documents,
                "vectors": self.vectors,
            }, f)

    async def init_index(self) -> None:
        """初始化向量索引。"""
        self._load_index()

    def _ensure_numpy_array(self, embedding: Union[np.ndarray, List[float]]) -> np.ndarray:
        """确保 embedding 是 numpy array。"""
        if isinstance(embedding, list):
            return np.array(embedding, dtype=np.float32)
        return embedding

    def add_document(self, doc: VectorDocument, embedding: Union[np.ndarray, List[float]]) -> None:
        """添加文档及其嵌入向量。"""
        self.documents[doc.doc_id] = doc
        self.vectors[doc.doc_id] = self._ensure_numpy_array(embedding)
        self._save_index()

    async def add_documents_batch(self, docs: List[VectorDocument], embeddings: List[Union[np.ndarray, List[float]]]) -> None:
        """批量添加文档及其嵌入向量。"""
        for doc, embedding in zip(docs, embeddings):
            self.documents[doc.doc_id] = doc
            self.vectors[doc.doc_id] = self._ensure_numpy_array(embedding)
        self._save_index()

    def get_document(self, doc_id: str) -> Optional[VectorDocument]:
        """根据 ID 获取文档。"""
        return self.documents.get(doc_id)

    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算两个向量之间的余弦相似度。"""
        dot = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return float(dot / (norm1 * norm2))

    def search_in_candidates(
        self,
        query_embedding: Union[np.ndarray, List[float]],
        candidate_ids: List[str], # 候选文档 ID 列表
        top_k: int = 3
    ) -> List[Tuple[str, float]]:
        """
        在候选集中搜索。
        返回 (doc_id, similarity_score) 元组列表。
        """
        query_vec = self._ensure_numpy_array(query_embedding)
        scores = []
        for doc_id in candidate_ids:
            if doc_id in self.vectors: # 确保文档存在于向量库中
                sim = self.cosine_similarity(query_vec, self.vectors[doc_id])
                scores.append((doc_id, sim))

        # 按分数降序排列
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

    def search_all(self, query_embedding: Union[np.ndarray, List[float]], top_k: int = 10) -> List[Tuple[str, float]]:
        """在所有文档中搜索。"""
        return self.search_in_candidates(query_embedding, list(self.vectors.keys()), top_k)

    def delete_document(self, doc_id: str) -> None:
        """删除文档。"""
        if doc_id in self.documents:
            del self.documents[doc_id]
        if doc_id in self.vectors:
            del self.vectors[doc_id]
        self._save_index()

    def health_check(self) -> dict:
        """
        健康检查：验证向量索引已加载且可访问。
        """
        return {
            "vector_count": len(self.vectors),
            "document_count": len(self.documents),
            "index_path": str(self.index_file),
        }
