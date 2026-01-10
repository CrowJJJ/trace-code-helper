"""
工具函數模組
提供各種輔助功能
"""

import hashlib
import secrets
import re
from datetime import datetime
from typing import Optional


def hash_password(password: str) -> str:
    """
    對密碼進行雜湊
    
    Args:
        password: 明文密碼
    
    Returns:
        雜湊後的密碼
    """
    # 使用 SHA-256 雜湊（實際專案應使用 bcrypt 或 argon2）
    salt = "user_management_salt"  # 實際應該為每個使用者生成唯一 salt
    salted_password = password + salt
    hashed = hashlib.sha256(salted_password.encode()).hexdigest()
    return hashed


def check_password_strength(password: str) -> bool:
    """
    檢查密碼強度
    
    Args:
        password: 密碼
    
    Returns:
        強度足夠返回 True
    """
    # 密碼長度至少 8 位
    if len(password) < 8:
        return False
    
    # 必須包含大寫字母
    if not re.search(r'[A-Z]', password):
        return False
    
    # 必須包含小寫字母
    if not re.search(r'[a-z]', password):
        return False
    
    # 必須包含數字
    if not re.search(r'\d', password):
        return False
    
    return True


def validate_email(email: str) -> bool:
    """
    驗證 email 格式
    
    Args:
        email: 電子郵件地址
    
    Returns:
        格式正確返回 True
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def generate_session_token(user_id: int) -> str:
    """
    生成 session token
    
    Args:
        user_id: 使用者 ID
    
    Returns:
        Session token 字串
    """
    # 生成隨機 token
    random_part = secrets.token_hex(16)
    
    # 結合使用者 ID 和時間戳記
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    token_string = f"{user_id}_{timestamp}_{random_part}"
    
    # 雜湊 token
    hashed_token = hashlib.sha256(token_string.encode()).hexdigest()
    
    return hashed_token


def log_action(user_id: Optional[int], action: str, status: str):
    """
    記錄使用者操作
    
    Args:
        user_id: 使用者 ID（可為 None）
        action: 操作類型
        status: 操作狀態
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user_str = f"User {user_id}" if user_id else "Unknown"
    
    log_message = f"[{timestamp}] {user_str} - Action: {action} - Status: {status}"
    
    # 寫入日誌檔案
    write_to_log_file(log_message)
    
    # 同時印出到終端機
    print(log_message)


def write_to_log_file(message: str):
    """
    寫入日誌檔案
    
    Args:
        message: 日誌訊息
    """
    from pathlib import Path
    
    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / "application.log"
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(message + "\n")


def format_timestamp(timestamp: Optional[str] = None) -> str:
    """
    格式化時間戳記
    
    Args:
        timestamp: 時間戳記字串，None 則使用當前時間
    
    Returns:
        格式化的時間字串
    """
    if timestamp is None:
        dt = datetime.now()
    else:
        dt = datetime.fromisoformat(timestamp)
    
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def sanitize_input(input_string: str) -> str:
    """
    清理使用者輸入
    
    Args:
        input_string: 原始輸入
    
    Returns:
        清理後的字串
    """
    # 移除前後空白
    sanitized = input_string.strip()
    
    # 移除危險字元
    dangerous_chars = ["<", ">", "&", "\"", "'", ";", "--"]
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, "")
    
    return sanitized


def calculate_password_hash_with_salt(password: str, salt: str) -> str:
    """
    使用指定 salt 計算密碼雜湊
    
    Args:
        password: 密碼
        salt: 鹽值
    
    Returns:
        雜湊值
    """
    salted = password + salt
    return hashlib.sha256(salted.encode()).hexdigest()


def generate_random_salt() -> str:
    """
    生成隨機 salt
    
    Returns:
        隨機 salt 字串
    """
    return secrets.token_hex(16)


def is_valid_username(username: str) -> bool:
    """
    驗證使用者名稱格式
    
    Args:
        username: 使用者名稱
    
    Returns:
        格式正確返回 True
    """
    # 3-20 個字元，只能包含字母、數字、底線
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return bool(re.match(pattern, username))
