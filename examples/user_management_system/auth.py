"""
身份驗證模組
處理使用者登入、登出、權限驗證等功能
"""

from typing import Optional
from utils import hash_password, check_password_strength
from database import query_db, execute_db


def authenticate(username: str, password: str) -> Optional[int]:
    """
    驗證使用者身份
    
    Args:
        username: 使用者名稱
        password: 密碼
    
    Returns:
        成功返回 user_id，失敗返回 None
    """
    # 驗證憑證
    user = validate_credentials(username, password)
    
    if user is None:
        return None
    
    # 取得使用者 ID
    user_id = get_user_id(user)
    
    # 檢查帳號狀態
    if not is_account_active(user_id):
        return None
    
    return user_id


def validate_credentials(username: str, password: str) -> Optional[dict]:
    """
    驗證使用者憑證
    
    Args:
        username: 使用者名稱
        password: 密碼
    
    Returns:
        使用者資料字典，失敗返回 None
    """
    # 從資料庫取得使用者
    user = get_user_by_name(username)
    
    if user is None:
        return None
    
    # 驗證密碼
    if check_password(user, password):
        return user
    
    return None


def get_user_by_name(username: str) -> Optional[dict]:
    """
    根據使用者名稱查詢使用者資料
    
    Args:
        username: 使用者名稱
    
    Returns:
        使用者資料字典
    """
    query = "SELECT id, username, password_hash, email, is_active FROM users WHERE username = ?"
    result = query_db(query, (username,))
    
    if result:
        return {
            "id": result[0],
            "username": result[1],
            "password_hash": result[2],
            "email": result[3],
            "is_active": result[4]
        }
    
    return None


def check_password(user: dict, password: str) -> bool:
    """
    檢查密碼是否正確
    
    Args:
        user: 使用者資料
        password: 待驗證的密碼
    
    Returns:
        密碼正確返回 True
    """
    hashed = hash_password(password)
    return hashed == user["password_hash"]


def get_user_id(user: dict) -> int:
    """
    從使用者資料中提取 ID
    
    Args:
        user: 使用者資料字典
    
    Returns:
        使用者 ID
    """
    return user["id"]


def is_account_active(user_id: int) -> bool:
    """
    檢查帳號是否啟用
    
    Args:
        user_id: 使用者 ID
    
    Returns:
        帳號啟用返回 True
    """
    query = "SELECT is_active FROM users WHERE id = ?"
    result = query_db(query, (user_id,))
    
    if result:
        return bool(result[0])
    
    return False


def logout(user_id: int) -> bool:
    """
    登出使用者
    
    Args:
        user_id: 使用者 ID
    
    Returns:
        成功返回 True
    """
    # 清除 session
    query = "DELETE FROM sessions WHERE user_id = ?"
    execute_db(query, (user_id,))
    
    return True


def change_password(user_id: int, old_password: str, new_password: str) -> bool:
    """
    修改密碼
    
    Args:
        user_id: 使用者 ID
        old_password: 舊密碼
        new_password: 新密碼
    
    Returns:
        成功返回 True
    """
    # 驗證舊密碼
    query = "SELECT password_hash FROM users WHERE id = ?"
    result = query_db(query, (user_id,))
    
    if not result:
        return False
    
    old_hash = hash_password(old_password)
    if old_hash != result[0]:
        return False
    
    # 檢查新密碼強度
    if not check_password_strength(new_password):
        raise ValueError("密碼強度不足")
    
    # 更新密碼
    new_hash = hash_password(new_password)
    update_query = "UPDATE users SET password_hash = ? WHERE id = ?"
    execute_db(update_query, (new_hash, user_id))
    
    return True
