"""
快取模組
提供記憶體快取功能
"""

from typing import Any, Optional
from datetime import datetime, timedelta
import json


# 簡單的記憶體快取
_cache_store = {}
_cache_expiry = {}


def get_from_cache(key: str) -> Optional[Any]:
    """
    從快取取得資料
    
    Args:
        key: 快取鍵值
    
    Returns:
        快取資料，不存在或過期返回 None
    """
    # 檢查是否存在
    if key not in _cache_store:
        return None
    
    # 檢查是否過期
    if key in _cache_expiry:
        if datetime.now() > _cache_expiry[key]:
            # 已過期，刪除
            del _cache_store[key]
            del _cache_expiry[key]
            return None
    
    return _cache_store[key]


def save_to_cache(key: str, value: Any, ttl: int = 300):
    """
    儲存資料到快取
    
    Args:
        key: 快取鍵值
        value: 要快取的資料
        ttl: 存活時間（秒），預設 5 分鐘
    """
    _cache_store[key] = value
    
    # 設定過期時間
    expiry_time = datetime.now() + timedelta(seconds=ttl)
    _cache_expiry[key] = expiry_time


def invalidate_cache(key: str):
    """
    清除指定的快取
    
    Args:
        key: 快取鍵值
    """
    if key in _cache_store:
        del _cache_store[key]
    
    if key in _cache_expiry:
        del _cache_expiry[key]


def clear_all_cache():
    """清除所有快取"""
    _cache_store.clear()
    _cache_expiry.clear()


def get_cache_stats() -> dict:
    """
    取得快取統計資訊
    
    Returns:
        統計資訊字典
    """
    total_items = len(_cache_store)
    expired_items = 0
    
    now = datetime.now()
    for key, expiry_time in _cache_expiry.items():
        if now > expiry_time:
            expired_items += 1
    
    return {
        "total_items": total_items,
        "active_items": total_items - expired_items,
        "expired_items": expired_items
    }


def cache_user_data(user_id: int, data: dict, ttl: int = 600):
    """
    快取使用者資料
    
    Args:
        user_id: 使用者 ID
        data: 使用者資料
        ttl: 存活時間（秒）
    """
    key = f"user_data_{user_id}"
    save_to_cache(key, data, ttl)


def get_cached_user_data(user_id: int) -> Optional[dict]:
    """
    取得快取的使用者資料
    
    Args:
        user_id: 使用者 ID
    
    Returns:
        使用者資料，不存在返回 None
    """
    key = f"user_data_{user_id}"
    return get_from_cache(key)


def invalidate_user_cache(user_id: int):
    """
    清除使用者相關的所有快取
    
    Args:
        user_id: 使用者 ID
    """
    # 清除使用者資料快取
    invalidate_cache(f"user_data_{user_id}")
    invalidate_cache(f"user_profile_{user_id}")
    invalidate_cache(f"user_sessions_{user_id}")
