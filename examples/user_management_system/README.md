# 使用者管理系統 - Demo 範例專案

這是一個用於展示「意圖導向 Trace Code 輔助系統」的範例專案。

## 專案結構

```
user_management_system/
├── main.py              # 主程式進入點
├── auth.py              # 身份驗證模組
├── database.py          # 資料庫操作
├── utils.py             # 工具函數
├── cache.py             # 快取功能
├── user_data.db         # SQLite 資料庫（自動生成）
└── logs/                # 日誌目錄（自動生成）
    └── application.log
```

## 模組說明

### main.py
主要功能:
- `main()`: 程式進入點，處理使用者登入
- `register_user()`: 使用者註冊
- `get_user_profile()`: 取得使用者資料（含快取）
- `update_user_profile()`: 更新使用者資料

### auth.py
身份驗證相關功能:
- `authenticate()`: 驗證使用者身份，返回 user_id
- `validate_credentials()`: 驗證使用者名稱和密碼
- `get_user_by_name()`: 根據名稱查詢使用者
- `check_password()`: 檢查密碼是否正確
- `get_user_id()`: 從使用者資料提取 ID
- `is_account_active()`: 檢查帳號狀態
- `logout()`: 登出功能
- `change_password()`: 修改密碼

### database.py
資料庫操作:
- `query_db()`: 執行查詢（單一結果）
- `query_db_all()`: 執行查詢（多筆結果）
- `execute_db()`: 執行 INSERT/UPDATE/DELETE
- `save_to_database()`: 儲存使用者資料
- `create_record()`: 建立資料庫記錄
- `insert_record()`: 插入記錄
- `query_user()`: 查詢使用者
- `create_user()`: 建立新使用者
- `update_user()`: 更新使用者資料
- `delete_user()`: 刪除使用者

### utils.py
工具函數:
- `hash_password()`: 密碼雜湊
- `check_password_strength()`: 檢查密碼強度
- `validate_email()`: 驗證 email 格式
- `generate_session_token()`: 生成 session token
- `log_action()`: 記錄操作日誌
- `format_timestamp()`: 格式化時間戳記
- `sanitize_input()`: 清理使用者輸入
- `is_valid_username()`: 驗證使用者名稱格式

### cache.py
快取功能:
- `get_from_cache()`: 從快取取得資料
- `save_to_cache()`: 儲存到快取
- `invalidate_cache()`: 清除快取
- `cache_user_data()`: 快取使用者資料
- `get_cached_user_data()`: 取得快取的使用者資料

## 典型的呼叫鏈範例

### 範例 1: user_id 的追蹤路徑
```
main()
  └─ authenticate(username, password)
       ├─ validate_credentials(username, password)
       │    ├─ get_user_by_name(username)
       │    │    └─ query_db(query, params)
       │    └─ check_password(user, password)
       │         └─ hash_password(password)
       └─ get_user_id(user)
            → 返回 user_id

main() [繼續]
  └─ save_to_database(user_id, user_data)
       ├─ create_record(user_id, data)
       └─ insert_record(record)
            └─ execute_db(query, params)
```

**變數 `user_id` 的傳遞路徑**:
1. `authenticate()` line 27: `user_id = get_user_id(user)` (DEF)
2. `main()` line 21: `user_id = authenticate(username, password)` (接收返回值)
3. `main()` line 36: `save_to_database(user_id, user_data)` (作為參數傳遞)
4. `save_to_database()` line 92: `def save_to_database(user_id, data)` (參數定義)
5. `save_to_database()` line 104: `record = create_record(user_id, data)` (作為參數)

### 範例 2: session_token 的追蹤路徑
```
main()
  └─ generate_session_token(user_id)
       → 返回 session_token

main() [繼續]
  └─ save_to_database(user_id, user_data)
       (user_data 中包含 session_token)
```

### 範例 3: 快取流程
```
get_user_profile(user_id)
  ├─ get_from_cache(f"user_profile_{user_id}")
  │    → 如果有快取，直接返回
  │
  └─ (如果沒快取)
       ├─ query_user(user_id)
       │    └─ query_db(query, params)
       └─ save_to_cache(f"user_profile_{user_id}", profile)
```

## Demo 查詢範例

以下是可以用來測試 Trace Code 系統的查詢:

1. **追蹤 user_id**:
   - "追蹤 user_id 從 main 到 database"
   - "user_id 如何從 authenticate 傳到 save_to_database"
   - "找出 user_id 的完整傳遞路徑"

2. **追蹤 password**:
   - "password 如何被驗證"
   - "追蹤 password 從輸入到 hash_password"

3. **追蹤 session_token**:
   - "session_token 如何生成並儲存"
   - "找出 session_token 的創建流程"

4. **追蹤快取流程**:
   - "使用者資料的快取流程"
   - "cache 如何影響 get_user_profile"

## 執行方式

```bash
# 執行主程式
python main.py

# 範例輸入
# Username: john_doe
# Password: SecurePass123
```

## 資料庫結構

### users 表
- id: 使用者 ID (主鍵)
- username: 使用者名稱 (唯一)
- email: 電子郵件 (唯一)
- password_hash: 密碼雜湊值
- created_at: 建立時間
- is_active: 帳號狀態

### user_sessions 表
- id: Session ID (主鍵)
- user_id: 使用者 ID (外鍵)
- username: 使用者名稱
- session_token: Session Token
- login_time: 登入時間
- last_activity: 最後活動時間

## 測試資料

系統會在首次執行時自動初始化資料庫。
你可以使用 `test_data.py` 腳本來插入測試資料。

## 注意事項

1. 這是一個 **Demo 專案**，不適合用於生產環境
2. 密碼雜湊使用簡單的 SHA-256，實際應使用 bcrypt 或 argon2
3. Session 管理非常基礎，實際應使用 JWT 或類似機制
4. 沒有實作完整的錯誤處理和輸入驗證
5. 快取實作在記憶體中，重啟程式會遺失

## 擴展想法

1. 加入更複雜的控制流（迴圈、異常處理）
2. 實作非同步操作（async/await）
3. 加入更多的資料轉換和型別變化
4. 實作多層的函數呼叫鏈
5. 加入第三方套件的依賴

---

最後更新：2026/01/10
