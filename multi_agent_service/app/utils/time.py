"""时间工具函数."""
from datetime import datetime, timedelta
from typing import Optional


def get_current_time() -> datetime:
    """获取当前日期时间."""
    return datetime.now()


def format_datetime(dt: datetime) -> str:
    """将日期时间格式化为 ISO 字符串."""
    return dt.isoformat()


def parse_datetime(dt_str: str) -> datetime:
    """解析 ISO 字符串为日期时间."""
    return datetime.fromisoformat(dt_str)


def time_decay_score(created_at: datetime, half_life_days: int = 30) -> float:
    """
    计算时间衰减分数 (0-1, 越高表示越近).
    默认半衰期为 30 天.
    """
    now = get_current_time()
    days_diff = (now - created_at).days

    if days_diff < 0:
        return 1.0

    decay = 0.5 ** (days_diff / half_life_days)
    return max(0.0, min(1.0, decay))


def is_session_expired(updated_at: datetime, timeout_seconds: int) -> bool:
    """检查会话是否已过期."""
    return (get_current_time() - updated_at).total_seconds() > timeout_seconds
