"""
資料庫操作模組
處理所有資料庫相關的操作
"""

import sqlite3
from typing import Any, Optional, Tuple, List
from pathlib import Path


# 資料庫連線
DB_PATH = Path(__file__).parent / "user_data.db"
_connection = None


def get_connection():
    """取得資料庫連線"""
    global _connection
    if _connection is None:
        _connection = sqlite3.connect(str(DB_PATH))
    return _connection


def query_db(query: str, params: Tuple = ()) -> Optional[Tuple]:
    """
    執行查詢並返回單一結果
    
    Args:
        query: SQL 查詢語句
        params: 查詢參數
    
    Returns:
        查詢結果（單一行）
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(query, params)
        result = cursor.fetchone()
        return result
    except sqlite3.Error as e:
        print(f"資料庫查詢錯誤: {e}")
        return None


def query_db_all(query: str, params: Tuple = ()) -> List[Tuple]:
    """
    執行查詢並返回所有結果
    
    Args:
        query: SQL 查詢語句
        params: 查詢參數
    
    Returns:
        查詢結果（多行）
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(query, params)
        results = cursor.fetchall()
        return results
    except sqlite3.Error as e:
        print(f"資料庫查詢錯誤: {e}")
        return []


def execute_db(query: str, params: Tuple = ()) -> bool:
    """
    執行 INSERT, UPDATE, DELETE 等操作
    
    Args:
        query: SQL 語句
        params: 參數
    
    Returns:
        成功返回 True
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(query, params)
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"資料庫操作錯誤: {e}")
        conn.rollback()
        return False


def save_to_database(user_id: int, data: dict) -> bool:
    """
    儲存使用者資料到資料庫
    
    Args:
        user_id: 使用者 ID
        data: 要儲存的資料
    
    Returns:
        成功返回 True
    """
    # 建立 record
    record = create_record(user_id, data)
    
    # 插入資料庫
    success = insert_record(record)
    
    return success


def create_record(user_id: int, data: dict) -> dict:
    """
    建立資料庫記錄
    
    Args:
        user_id: 使用者 ID
        data: 資料內容
    
    Returns:
        格式化的記錄
    """
    record = {
        "id": user_id,
        "username": data.get("username", ""),
        "session_token": data.get("session_token", ""),
        "login_time": data.get("login_time", ""),
        "last_activity": data.get("last_activity", "")
    }
    return record


def insert_record(record: dict) -> bool:
    """
    插入記錄到資料庫
    
    Args:
        record: 資料記錄
    
    Returns:
        成功返回 True
    """
    query = """
        INSERT OR REPLACE INTO user_sessions 
        (user_id, username, session_token, login_time, last_activity)
        VALUES (?, ?, ?, ?, ?)
    """
    
    params = (
        record["id"],
        record["username"],
        record["session_token"],
        record["login_time"],
        record.get("last_activity", record["login_time"])
    )
    
    return execute_db(query, params)


def query_user(user_id: int) -> Optional[dict]:
    """
    查詢使用者資料
    
    Args:
        user_id: 使用者 ID
    
    Returns:
        使用者資料字典
    """
    query = """
        SELECT id, username, email, created_at, is_active 
        FROM users 
        WHERE id = ?
    """
    
    result = query_db(query, (user_id,))
    
    if result:
        return {
            "id": result[0],
            "username": result[1],
            "email": result[2],
            "created_at": result[3],
            "is_active": result[4]
        }
    
    return None


def create_user(username: str, email: str, password_hash: str) -> int:
    """
    建立新使用者
    
    Args:
        username: 使用者名稱
        email: 電子郵件
        password_hash: 密碼雜湊值
    
    Returns:
        新使用者的 ID
    """
    query = """
        INSERT INTO users (username, email, password_hash, is_active)
        VALUES (?, ?, ?, 1)
    """
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(query, (username, email, password_hash))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.Error as e:
        print(f"建立使用者失敗: {e}")
        conn.rollback()
        return 0


def update_user(user_id: int, data: dict) -> bool:
    """
    更新使用者資料
    
    Args:
        user_id: 使用者 ID
        data: 要更新的資料
    
    Returns:
        成功返回 True
    """
    # 動態建立 UPDATE 語句
    fields = []
    values = []
    
    for key, value in data.items():
        if key != "id":  # 不更新 ID
            fields.append(f"{key} = ?")
            values.append(value)
    
    if not fields:
        return False
    
    values.append(user_id)
    query = f"UPDATE users SET {', '.join(fields)} WHERE id = ?"
    
    return execute_db(query, tuple(values))


def delete_user(user_id: int) -> bool:
    """
    刪除使用者
    
    Args:
        user_id: 使用者 ID
    
    Returns:
        成功返回 True
    """
    # 先刪除相關的 sessions
    execute_db("DELETE FROM user_sessions WHERE user_id = ?", (user_id,))
    
    # 刪除使用者
    return execute_db("DELETE FROM users WHERE id = ?", (user_id,))


def init_database():
    """初始化資料庫結構"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # 建立 users 表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    """)
    
    # 建立 user_sessions 表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            session_token TEXT NOT NULL,
            login_time TEXT NOT NULL,
            last_activity TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    conn.commit()


# 初始化資料庫
init_database()
