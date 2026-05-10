"""ID 生成工具函数."""
import uuid


def generate_raw_id() -> str:
    """生成唯一的原始交互 ID."""
    return f"raw_{uuid.uuid4().hex[:16]}"


def generate_memory_id() -> str:
    """生成唯一的结构化记忆 ID."""
    return f"mem_{uuid.uuid4().hex[:16]}"


def generate_session_id() -> str:
    """生成唯一的会话 ID."""
    return f"sess_{uuid.uuid4().hex[:16]}"


def generate_turn_id() -> int:
    """基于时间戳生成轮次 ID."""
    import time
    return int(time.time() * 1000)
