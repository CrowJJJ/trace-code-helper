"""
簡單的使用者管理系統 - Demo 範例

這個專案用於展示 Trace Code 輔助系統的功能
包含身份驗證、資料庫操作、快取等功能
"""

from auth import authenticate, logout
from database import save_to_database, query_user
from utils import log_action, generate_session_token


def main():
    """主程式進入點"""
    print("=== 使用者管理系統 ===")
    
    # 取得使用者輸入
    username = input("請輸入使用者名稱: ")
    password = input("請輸入密碼: ")
    
    # 身份驗證
    user_id = authenticate(username, password)
    
    if user_id:
        print(f"✓ 登入成功！使用者 ID: {user_id}")
        
        # 生成 session token
        session_token = generate_session_token(user_id)
        
        # 儲存使用者資料
        user_data = {
            "id": user_id,
            "username": username,
            "session_token": session_token,
            "login_time": "2026-01-10 10:00:00"
        }
        save_to_database(user_id, user_data)
        
        # 記錄操作
        log_action(user_id, "login", "success")
        
        print(f"Session Token: {session_token}")
    else:
        print("✗ 登入失敗！")
        log_action(None, "login", "failed")


def register_user(username: str, email: str, password: str) -> int:
    """註冊新使用者"""
    from database import create_user
    from utils import hash_password, validate_email
    
    # 驗證 email 格式
    if not validate_email(email):
        raise ValueError("無效的 email 格式")
    
    # 雜湊密碼
    hashed_password = hash_password(password)
    
    # 建立使用者
    user_id = create_user(username, email, hashed_password)
    
    # 記錄操作
    log_action(user_id, "register", "success")
    
    return user_id


def get_user_profile(user_id: int) -> dict:
    """取得使用者個人資料"""
    # 先嘗試從快取取得
    from cache import get_from_cache
    cached_profile = get_from_cache(f"user_profile_{user_id}")
    
    if cached_profile:
        return cached_profile
    
    # 從資料庫查詢
    profile = query_user(user_id)
    
    # 儲存到快取
    from cache import save_to_cache
    save_to_cache(f"user_profile_{user_id}", profile, ttl=300)
    
    return profile


def update_user_profile(user_id: int, new_data: dict) -> bool:
    """更新使用者資料"""
    from database import update_user
    from cache import invalidate_cache
    
    # 更新資料庫
    success = update_user(user_id, new_data)
    
    if success:
        # 清除快取
        invalidate_cache(f"user_profile_{user_id}")
        log_action(user_id, "update_profile", "success")
    
    return success


if __name__ == "__main__":
    main()
