# 系統流程圖與資料流設計

## 1. 整體系統流程圖

```
┌─────────────────────────────────────────────────────────────────┐
│                        使用者輸入層                               │
│                                                                   │
│  "追蹤 user_id 從 authenticate 函數到 save_to_database"          │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    查詢解析 (Query Parser)                        │
│                                                                   │
│  輸出: QueryIntent {                                              │
│    action: "trace_variable",                                     │
│    variable: "user_id",                                          │
│    source: "authenticate",                                       │
│    target: "save_to_database"                                    │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────┴─────────────────────┐
        │                                             │
        ↓                                             ↓
┌──────────────────┐                         ┌──────────────────┐
│  RAG 檢索引擎    │                         │ 程式碼庫索引     │
│                  │                         │                  │
│ 1. 查詢嵌入      │←───(向量資料庫)───────→│ 1. 程式碼嵌入   │
│ 2. 相似度計算    │                         │ 2. 符號表        │
│ 3. Top-K 檢索    │                         │ 3. Call Graph    │
└──────────────────┘                         └──────────────────┘
        ↓
┌─────────────────────────────────────────────────────────────────┐
│              Entry Point 定位 (Top-5 Candidates)                  │
│                                                                   │
│  1. authenticate() - Score: 0.92 ✓                               │
│  2. validate_user() - Score: 0.78                                │
│  3. main() - Score: 0.65                                         │
│  4. login_handler() - Score: 0.54                                │
│  5. check_credentials() - Score: 0.48                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    AST 解析 & 符號提取                            │
│                                                                   │
│  authenticate() {                                                │
│    ├─ Parameters: [username: str, password: str]                │
│    ├─ Local Variables: [user: dict, user_id: int]               │
│    ├─ Function Calls: [validate_credentials(), get_user_id()]   │
│    └─ Return: user_id                                           │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│            局部 Call Graph 生成 (Max Depth = 3)                   │
│                                                                   │
│         authenticate()                                           │
│            ├─→ validate_credentials()                            │
│            │     ├─→ hash_password()                             │
│            │     └─→ check_password_strength()                   │
│            ├─→ get_user_id()                                     │
│            │     └─→ query_db()                                  │
│            │           └─→ execute_query()                       │
│            └─→ save_to_database() ✓ (目標函數)                   │
│                  └─→ insert_record()                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                變數追蹤 (Variable Tracing)                        │
│                                                                   │
│  Trace: user_id                                                  │
│                                                                   │
│  Path 1 (Main Path):                                             │
│  authenticate() [line 45]                                        │
│    user_id = get_user_id(user)  ← DEF                           │
│    ↓                                                             │
│  save_to_database() [line 67]                                   │
│    def save_to_database(user_id, data):  ← USE (param)          │
│      record = {"id": user_id, ...}                              │
│      insert_record(record)  ← USE (in dict)                     │
│                                                                   │
│  Path 2 (Alternative):                                           │
│  authenticate() → cache_user_id() → save_to_database()           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  路徑排序 & 過濾                                  │
│                                                                   │
│  Ranked Paths:                                                   │
│  1. Path 1 - Score: 0.95 (direct, 2 hops)                       │
│  2. Path 2 - Score: 0.72 (indirect, 3 hops)                     │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    視覺化渲染                                     │
│                                                                   │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  Call Graph     │  │  Code Snippet   │  │  Path Details   │ │
│  │  (Interactive)  │  │  (Highlighted)  │  │  (List View)    │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                        使用者查看結果
```

---

## 2. RAG 檢索流程詳細圖

```
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 1: 查詢處理                               │
└──────────────────────────────────────────────────────────────────┘
                              ↓
            使用者查詢: "追蹤 user_id 從 A 到 B"
                              ↓
                    ┌─────────────────┐
                    │  Query Parser   │
                    └─────────────────┘
                              ↓
                    提取關鍵資訊:
                    - Action: trace_variable
                    - Variable: user_id
                    - Keywords: [A, B]
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 2: 查詢嵌入                               │
└──────────────────────────────────────────────────────────────────┘
                              ↓
                    ┌─────────────────┐
                    │  CodeBERT Model │
                    └─────────────────┘
                              ↓
                  Query Embedding (768-dim)
                  [0.12, -0.45, 0.78, ...]
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 3: 向量檢索                               │
└──────────────────────────────────────────────────────────────────┘
                              ↓
                    ┌─────────────────┐
                    │  Vector DB      │
                    │  (ChromaDB)     │
                    └─────────────────┘
                              ↓
                  Similarity Search (Cosine)
                              ↓
              ┌───────────────┼───────────────┐
              ↓               ↓               ↓
        Candidate 1     Candidate 2     Candidate 3
        Score: 0.92     Score: 0.78     Score: 0.65
              ↓               ↓               ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 4: 重新排序                               │
└──────────────────────────────────────────────────────────────────┘
                              ↓
                Hybrid Scoring:
                - Vector Similarity: 70%
                - Keyword Match: 20%
                - Structural Score: 10%
                  (是否為 public API, 呼叫頻率等)
                              ↓
                    Final Top-5 Candidates
```

---

## 3. AST 分析與 Call Graph 建構流程

```
┌──────────────────────────────────────────────────────────────────┐
│                    輸入: Python 原始碼                             │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 1: 詞法與語法分析                         │
│                                                                    │
│  Python Code                                                       │
│    │                                                               │
│    ↓                                                               │
│  ast.parse()                                                       │
│    │                                                               │
│    ↓                                                               │
│  Abstract Syntax Tree (AST)                                        │
│                                                                    │
│  Module                                                            │
│   ├─ FunctionDef: authenticate                                    │
│   │   ├─ arguments: [username, password]                          │
│   │   ├─ body:                                                    │
│   │   │   ├─ Assign: user = validate_credentials(...)            │
│   │   │   ├─ Assign: user_id = user['id']                        │
│   │   │   └─ Return: user_id                                     │
│   ├─ FunctionDef: validate_credentials                            │
│   └─ FunctionDef: save_to_database                                │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 2: 符號表建立                             │
│                                                                    │
│  Symbol Table:                                                     │
│  ┌────────────────────────────────────────────────────────┐      │
│  │ Name             │ Type     │ Scope    │ Location      │      │
│  ├────────────────────────────────────────────────────────┤      │
│  │ authenticate     │ function │ global   │ auth.py:10    │      │
│  │ validate_cred... │ function │ global   │ auth.py:25    │      │
│  │ user             │ variable │ local    │ auth.py:12    │      │
│  │ user_id          │ variable │ local    │ auth.py:13    │      │
│  │ username         │ parameter│ local    │ auth.py:10    │      │
│  └────────────────────────────────────────────────────────┘      │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 3: 依賴關係提取                           │
│                                                                    │
│  DependencyExtractor (AST Visitor):                                │
│                                                                    │
│  visit_FunctionDef():                                              │
│    current_function = "authenticate"                               │
│                                                                    │
│  visit_Call():                                                     │
│    if node.func.id == "validate_credentials":                     │
│      add_edge("authenticate", "validate_credentials")             │
│                                                                    │
│  Result:                                                           │
│  Dependency Graph:                                                 │
│    authenticate → validate_credentials                             │
│    authenticate → get_user_id                                     │
│    validate_credentials → hash_password                            │
│    get_user_id → query_db                                         │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 4: Call Graph 建構                        │
│                                                                    │
│  NetworkX DiGraph:                                                 │
│                                                                    │
│  Nodes: [                                                          │
│    {                                                              │
│      id: "authenticate",                                          │
│      type: "function",                                            │
│      file: "auth.py",                                             │
│      line: 10,                                                    │
│      metadata: {                                                  │
│        params: ["username", "password"],                          │
│        returns: "int",                                            │
│        complexity: 5                                              │
│      }                                                            │
│    },                                                             │
│    ...                                                            │
│  ]                                                                │
│                                                                    │
│  Edges: [                                                          │
│    ("authenticate", "validate_credentials", {line: 12}),          │
│    ("authenticate", "get_user_id", {line: 13}),                   │
│    ...                                                            │
│  ]                                                                │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 5: 局部圖生成                             │
│                                                                    │
│  Input:                                                            │
│    - Entry Point: "authenticate"                                  │
│    - Max Depth: 3                                                 │
│    - Filter: 與 user_id 相關的節點                                │
│                                                                    │
│  Algorithm: BFS with Filtering                                     │
│                                                                    │
│  Queue: [(authenticate, 0)]                                        │
│  Visited: {}                                                       │
│                                                                    │
│  Iteration 1:                                                      │
│    Node: authenticate, Depth: 0                                   │
│    Successors: [validate_credentials, get_user_id]                │
│    Filter: get_user_id 與 user_id 相關 ✓                          │
│    Queue: [(get_user_id, 1)]                                      │
│                                                                    │
│  Iteration 2:                                                      │
│    Node: get_user_id, Depth: 1                                    │
│    Successors: [query_db]                                          │
│    Queue: [(query_db, 2)]                                          │
│                                                                    │
│  ...                                                               │
│                                                                    │
│  Result: Local Call Graph (只包含相關節點)                         │
└──────────────────────────────────────────────────────────────────┘
```

---

## 4. 變數追蹤流程 (Def-Use Chain)

```
┌──────────────────────────────────────────────────────────────────┐
│              輸入: Variable Name + Entry Function                  │
│                   user_id, authenticate()                          │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 1: 定義點識別 (DEF)                       │
│                                                                    │
│  在 authenticate() 中搜尋 user_id 的定義:                          │
│                                                                    │
│  Line 13: user_id = get_user_id(user)  ← DEF                     │
│           ^^^^^^^^                                                │
│                                                                    │
│  AST Node: Assign(                                                 │
│    targets=[Name(id='user_id')],                                  │
│    value=Call(func=Name(id='get_user_id'), args=[Name(id='user')])│
│  )                                                                │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 2: 使用點識別 (USE)                       │
│                                                                    │
│  在 authenticate() 中搜尋 user_id 的使用:                          │
│                                                                    │
│  Line 15: save_to_database(user_id, data)  ← USE (argument)      │
│                            ^^^^^^^                                │
│                                                                    │
│  Line 17: return user_id  ← USE (return)                         │
│                  ^^^^^^^                                          │
│                                                                    │
│  AST Nodes:                                                        │
│  1. Call(args=[Name(id='user_id')])                               │
│  2. Return(value=Name(id='user_id'))                              │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 3: 跨函數追蹤                             │
│                                                                    │
│  Case 1: 作為參數傳遞                                              │
│  ─────────────────────────────────────────                        │
│  authenticate():                                                   │
│    save_to_database(user_id, data)                                │
│                     ^^^^^^^                                       │
│                        │                                          │
│                        ↓ (arg position 0)                         │
│  save_to_database(user_id, data):  ← 參數名稱相同                 │
│                    ^^^^^^^                                        │
│                                                                    │
│  建立連結: authenticate.user_id → save_to_database.user_id        │
│                                                                    │
│  Case 2: 作為返回值                                                │
│  ─────────────────────────────────────────                        │
│  get_user_id():                                                    │
│    return user['id']                                              │
│           ^^^^^^^^^^                                              │
│              │                                                    │
│              ↓ (返回值)                                           │
│  authenticate():                                                   │
│    user_id = get_user_id(user)                                    │
│    ^^^^^^^                                                        │
│                                                                    │
│  建立連結: get_user_id.return → authenticate.user_id              │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 4: 路徑組合                               │
│                                                                    │
│  Path Construction (DFS):                                          │
│                                                                    │
│  current_path = []                                                │
│                                                                    │
│  Step 1: authenticate.user_id (DEF)                               │
│    current_path = [(authenticate, user_id, 13, DEF)]             │
│                                                                    │
│  Step 2: 找到 USE in save_to_database()                           │
│    current_path = [                                               │
│      (authenticate, user_id, 13, DEF),                            │
│      (authenticate, user_id, 15, USE_ARG)                         │
│    ]                                                              │
│                                                                    │
│  Step 3: 進入 save_to_database()                                  │
│    current_path = [                                               │
│      (authenticate, user_id, 13, DEF),                            │
│      (authenticate, user_id, 15, USE_ARG),                        │
│      (save_to_database, user_id, 67, DEF_PARAM)                   │
│    ]                                                              │
│                                                                    │
│  Step 4: 繼續追蹤 save_to_database() 中的 USE                      │
│    ...                                                            │
│                                                                    │
│  最終路徑:                                                         │
│    authenticate → save_to_database → insert_record                │
│    (3 hops, 4 occurrences)                                        │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    Stage 5: 型別推斷 (Optional)                    │
│                                                                    │
│  authenticate():                                                   │
│    user_id = get_user_id(user)  # int ← from type hint           │
│                                                                    │
│  save_to_database(user_id: int, data: dict):                      │
│    record = {"id": user_id, ...}  # int → dict value             │
│                                                                    │
│  型別轉換鏈:                                                       │
│    int → int (no change) → dict value (embedded)                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 5. 路徑排序演算法

```
┌──────────────────────────────────────────────────────────────────┐
│                輸入: 多條變數傳遞路徑                               │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    評分維度                                        │
│                                                                    │
│  Dimension 1: 路徑長度 (Path Length)                              │
│    Score = 1 / (1 + path_length)                                  │
│    較短的路徑得分更高                                              │
│                                                                    │
│  Dimension 2: 語義相關性 (Semantic Relevance)                     │
│    Score = cosine_similarity(query_embedding, path_embedding)     │
│    與查詢更相關的路徑得分更高                                      │
│                                                                    │
│  Dimension 3: 結構重要性 (Structural Importance)                  │
│    Score = PageRank(node) 或 Betweenness Centrality               │
│    經過重要節點的路徑得分更高                                      │
│                                                                    │
│  Dimension 4: 複雜度 (Complexity)                                  │
│    Score = 1 / (1 + num_branches)                                 │
│    較少分支的路徑得分更高                                          │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    加權總分計算                                    │
│                                                                    │
│  Total Score = w1 * length_score                                  │
│              + w2 * semantic_score                                │
│              + w3 * structural_score                              │
│              + w4 * complexity_score                              │
│                                                                    │
│  預設權重:                                                         │
│    w1 = 0.3  (路徑長度)                                           │
│    w2 = 0.4  (語義相關性)                                         │
│    w3 = 0.2  (結構重要性)                                         │
│    w4 = 0.1  (複雜度)                                             │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│                    路徑排序結果                                    │
│                                                                    │
│  Ranked Paths:                                                     │
│  1. Path A - Score: 0.92                                          │
│     authenticate → save_to_database                                │
│     (2 hops, direct call, high relevance)                         │
│                                                                    │
│  2. Path B - Score: 0.75                                          │
│     authenticate → cache_user → save_to_database                   │
│     (3 hops, indirect, medium relevance)                          │
│                                                                    │
│  3. Path C - Score: 0.58                                          │
│     authenticate → log_user → async_save → save_to_database       │
│     (4 hops, complex, lower relevance)                            │
└──────────────────────────────────────────────────────────────────┘
```

---

## 6. 端到端資料流範例

### 輸入
```
Query: "追蹤 user_id 從 authenticate 到 save_to_database"
Project: examples/user_management_system/
```

### Step 1: 查詢解析
```json
{
  "action": "trace_variable",
  "variable": "user_id",
  "source": "authenticate",
  "target": "save_to_database",
  "constraints": {
    "max_depth": 3,
    "include_type_info": true
  }
}
```

### Step 2: RAG 檢索
```json
{
  "query_embedding": [0.12, -0.45, 0.78, ...],  // 768-dim
  "top_candidates": [
    {
      "function": "authenticate",
      "file": "auth.py",
      "line": 10,
      "score": 0.92,
      "snippet": "def authenticate(username, password):\n    ..."
    },
    {
      "function": "login_handler",
      "file": "handlers.py",
      "line": 25,
      "score": 0.78,
      "snippet": "def login_handler(request):\n    ..."
    }
  ]
}
```

### Step 3: Entry Point 確定
```json
{
  "entry_point": {
    "function": "authenticate",
    "file": "auth.py",
    "line": 10,
    "confidence": 0.92
  }
}
```

### Step 4: AST 解析
```json
{
  "functions": [
    {
      "name": "authenticate",
      "params": ["username: str", "password: str"],
      "returns": "int",
      "local_vars": ["user: dict", "user_id: int"],
      "calls": ["validate_credentials", "get_user_id", "save_to_database"]
    }
  ]
}
```

### Step 5: Call Graph 生成
```json
{
  "nodes": [
    {"id": "authenticate", "type": "function", "file": "auth.py"},
    {"id": "save_to_database", "type": "function", "file": "database.py"},
    {"id": "get_user_id", "type": "function", "file": "utils.py"}
  ],
  "edges": [
    {"source": "authenticate", "target": "get_user_id", "line": 13},
    {"source": "authenticate", "target": "save_to_database", "line": 15}
  ]
}
```

### Step 6: 變數追蹤
```json
{
  "variable": "user_id",
  "paths": [
    {
      "id": 1,
      "score": 0.95,
      "steps": [
        {
          "function": "authenticate",
          "line": 13,
          "type": "DEF",
          "code": "user_id = get_user_id(user)"
        },
        {
          "function": "authenticate",
          "line": 15,
          "type": "USE_ARG",
          "code": "save_to_database(user_id, data)"
        },
        {
          "function": "save_to_database",
          "line": 67,
          "type": "DEF_PARAM",
          "code": "def save_to_database(user_id, data):"
        },
        {
          "function": "save_to_database",
          "line": 70,
          "type": "USE",
          "code": "record = {\"id\": user_id, ...}"
        }
      ],
      "type_chain": ["int", "int", "int", "dict_value"]
    }
  ]
}
```

### Step 7: 視覺化輸出
```
HTML with:
- Interactive Call Graph (Pyvis)
- Highlighted Code Snippets
- Path Details Table
```

---

## 7. 錯誤處理流程

```
┌─────────────────────────────────────────────────────────────┐
│                  錯誤類型與處理策略                           │
└─────────────────────────────────────────────────────────────┘

Error 1: Entry Point 找不到
├─ Cause: RAG 檢索結果相似度過低 (< 0.5)
├─ Handling:
│  ├─ 顯示 Top-5 候選讓使用者選擇
│  ├─ 建議修改查詢
│  └─ 回退到關鍵字搜尋
└─ Example: "沒有找到與查詢高度相關的函數，以下是相似的候選..."

Error 2: 變數追蹤失敗
├─ Cause: 變數在 scope 中未定義
├─ Handling:
│  ├─ 顯示最接近的變數名稱（編輯距離）
│  ├─ 搜尋相似名稱的變數
│  └─ 提供 scope 資訊
└─ Example: "未找到變數 'userId'，你是指 'user_id' 嗎？"

Error 3: Call Graph 過大
├─ Cause: 專案規模超過預設限制
├─ Handling:
│  ├─ 建議減少深度
│  ├─ 增加過濾條件
│  └─ 分批處理
└─ Example: "Call Graph 超過 1000 個節點，建議將深度從 5 減少到 3"

Error 4: 語法錯誤
├─ Cause: 程式碼無法解析
├─ Handling:
│  ├─ 顯示語法錯誤位置
│  ├─ 跳過錯誤檔案
│  └─ 繼續處理其他檔案
└─ Example: "檔案 auth.py 第 42 行有語法錯誤，已跳過"
```

---

最後更新：2026/01/10
