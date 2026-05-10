"""多智能体服务配置."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# 基础目录
BASE_DIR = Path(__file__).resolve().parent.parent

# DeepSeek 配置
DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# LLM 配置
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "2048"))

# Embedding 配置
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
EMBEDDING_DIM: int = int(os.getenv("EMBEDDING_DIM", "1536"))
EMBEDDING_API_KEY: str = os.getenv("EMBEDDING_API_KEY", DEEPSEEK_API_KEY)
EMBEDDING_BASE_URL: str = os.getenv("EMBEDDING_BASE_URL", DEEPSEEK_BASE_URL)
EMBEDDING_LOCAL_FALLBACK: bool = os.getenv("EMBEDDING_LOCAL_FALLBACK", "true").lower() == "true"

# 向量存储配置
TOP_K: int = int(os.getenv("TOP_K", "3"))
VECTOR_INDEX_PATH: Path = BASE_DIR / "data" / "vector_index"

# 数据库配置
DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite+aiosqlite:///{BASE_DIR}/data/multi_agent.db")

# 会话配置
SESSION_TIMEOUT_SECONDS: int = int(os.getenv("SESSION_TIMEOUT_SECONDS", "3600"))

# 重排权重
RERANK_WEIGHTS = {
    "semantic": 0.50,  # 向量相似度
    "topic": 0.20,     # 主题匹配
    "error": 0.10,     # 错误类型匹配
    "agent": 0.05,     # 智能体类型匹配
    "time": 0.05,      # 时间衰减
    "status": 0.10,    # 问题状态
}

# 确保数据目录存在
VECTOR_INDEX_PATH.mkdir(parents=True, exist_ok=True)
