"""
簡易 RAG 檢索器 - 使用語義檢索定位程式碼 Entry Point

核心功能：
1. 將所有函數的資訊（名稱、註解、參數）向量化
2. 根據自然語言查詢，找出最相關的函數作為 Entry Point
3. 支援快速原型開發，使用輕量級的 TF-IDF 或嵌入模型

策略：
- 先用簡單的 TF-IDF + Cosine Similarity（不需外部依賴）
- 後續可升級為 Sentence Transformers 或 OpenAI Embeddings
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from collections import Counter
import math


@dataclass
class CodeChunk:
    """程式碼片段（用於檢索）"""
    func_name: str
    file: str
    line: int
    content: str  # 函數名稱 + 註解 + 參數名稱的組合
    params: List[str]
    
    def __repr__(self):
        return f"CodeChunk({self.func_name} @ {self.file}:{self.line})"


class SimpleRAG:
    """簡易 RAG 檢索器（基於 TF-IDF）"""
    
    def __init__(self):
        self.chunks: List[CodeChunk] = []
        self.idf: Dict[str, float] = {}
        self.doc_vectors: List[Dict[str, float]] = []
        
        # 中英文關鍵字映射（擴充檢索能力）
        self.keyword_mapping = {
            '登入': ['login', 'authenticate', 'signin', 'auth'],
            '登出': ['logout', 'signout'],
            '驗證': ['validate', 'verify', 'check', 'auth'],
            '密碼': ['password', 'pwd', 'credential'],
            '使用者': ['user', 'account'],
            '權限': ['permission', 'role', 'access', 'authorize'],
            '快取': ['cache', 'cached'],
            '資料庫': ['database', 'db', 'query', 'fetch'],
            '新增': ['add', 'create', 'insert'],
            '刪除': ['delete', 'remove'],
            '更新': ['update', 'modify', 'edit'],
            '查詢': ['query', 'search', 'find', 'get', 'fetch'],
            '取得': ['get', 'fetch', 'retrieve'],
            '檢查': ['check', 'validate', 'verify'],
        }
    
    def index_functions(self, parser) -> None:
        """
        建立索引（從 AST 解析器取得函數資訊）
        
        Args:
            parser: SimpleASTParser 實例
        """
        self.chunks = []
        
        for func_name, func_info in parser.functions.items():
            # 組合檢索內容：函數名 + 參數名
            content_parts = [func_name]
            content_parts.extend(func_info.params)
            
            # 嘗試讀取函數的 docstring（從檔案中）
            docstring = self._extract_docstring(func_info.file, func_info.line)
            if docstring:
                content_parts.append(docstring)
            
            content = " ".join(content_parts)
            
            chunk = CodeChunk(
                func_name=func_name,
                file=func_info.file,
                line=func_info.line,
                content=content,
                params=func_info.params
            )
            self.chunks.append(chunk)
        
        # 建立 TF-IDF 索引
        self._build_tfidf_index()
        
        print(f"✅ 已索引 {len(self.chunks)} 個函數")
    
    def _extract_docstring(self, filepath: str, lineno: int) -> Optional[str]:
        """嘗試提取函數的 docstring"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 簡單策略：找 def 之後的第一個三引號字串
            for i in range(lineno, min(lineno + 10, len(lines))):
                line = lines[i].strip()
                if '"""' in line or "'''" in line:
                    # 提取引號內的內容
                    match = re.search(r'["\']{{3}}(.+?)["\']{{3}}', line, re.DOTALL)
                    if match:
                        return match.group(1).strip()
            return None
        except:
            return None
    
    def _tokenize(self, text: str) -> List[str]:
        """分詞（簡單版：轉小寫、分離駝峰式命名）"""
        # 將駝峰式拆開：getUserData -> get user data
        text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
        # 將底線拆開：user_data -> user data
        text = text.replace('_', ' ')
        # 轉小寫並分詞
        tokens = re.findall(r'\w+', text.lower())
        return tokens
    
    def _expand_query(self, query: str) -> str:
        """擴充查詢（將中文關鍵字轉為英文）"""
        expanded = [query]
        
        # 對每個中文關鍵字,加入對應的英文詞彙
        for zh_word, en_words in self.keyword_mapping.items():
            if zh_word in query:
                expanded.extend(en_words)
        
        return " ".join(expanded)
    
    def _build_tfidf_index(self) -> None:
        """建立 TF-IDF 索引"""
        # 計算文件頻率（DF）
        doc_freq = Counter()
        all_docs_tokens = []
        
        for chunk in self.chunks:
            tokens = self._tokenize(chunk.content)
            all_docs_tokens.append(tokens)
            doc_freq.update(set(tokens))
        
        # 計算 IDF
        num_docs = len(self.chunks)
        self.idf = {
            term: math.log(num_docs / freq)
            for term, freq in doc_freq.items()
        }
        
        # 計算每個文件的 TF-IDF 向量
        self.doc_vectors = []
        for tokens in all_docs_tokens:
            tf = Counter(tokens)
            vector = {
                term: (count / len(tokens)) * self.idf.get(term, 0)
                for term, count in tf.items()
            }
            self.doc_vectors.append(vector)
    
    def _compute_query_vector(self, query: str) -> Dict[str, float]:
        """計算查詢的 TF-IDF 向量"""
        tokens = self._tokenize(query)
        tf = Counter(tokens)
        vector = {
            term: (count / len(tokens)) * self.idf.get(term, 0)
            for term, count in tf.items()
        }
        return vector
    
    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """計算餘弦相似度"""
        # 計算點積
        common_terms = set(vec1.keys()) & set(vec2.keys())
        dot_product = sum(vec1[term] * vec2[term] for term in common_terms)
        
        # 計算模長
        norm1 = math.sqrt(sum(v**2 for v in vec1.values()))
        norm2 = math.sqrt(sum(v**2 for v in vec2.values()))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[CodeChunk, float]]:
        """
        根據自然語言查詢，檢索最相關的函數
        
        Args:
            query: 自然語言查詢（例如："我想知道使用者登入的流程"）
            top_k: 回傳前 k 個結果
            
        Returns:
            [(CodeChunk, score), ...] 按相似度排序
        """
        if not self.chunks:
            print("⚠️  尚未建立索引，請先呼叫 index_functions()")
            return []
        
        # 擴充查詢（中文→英文）
        expanded_query = self._expand_query(query)
        query_vector = self._compute_query_vector(expanded_query)
        
        # 計算相似度
        results = []
        for i, (chunk, doc_vector) in enumerate(zip(self.chunks, self.doc_vectors)):
            score = self._cosine_similarity(query_vector, doc_vector)
            results.append((chunk, score))
        
        # 排序並回傳前 k 個
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]
    
    def find_entry_points(self, query: str, threshold: float = 0.1) -> List[str]:
        """
        根據查詢找出可能的 Entry Point（函數名稱列表）
        
        Args:
            query: 自然語言查詢
            threshold: 相似度門檻（低於此值的結果將被過濾）
            
        Returns:
            函數名稱列表
        """
        results = self.search(query, top_k=10)
        
        # 過濾低分結果
        entry_points = [
            chunk.func_name 
            for chunk, score in results 
            if score >= threshold
        ]
        
        return entry_points


# ============================================================
# 測試程式
# ============================================================

if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    # 加入上層路徑以便匯入
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    from ast_analyzer.simple_parser import SimpleASTParser
    
    # 解析範例專案
    parser = SimpleASTParser()
    example_dir = Path(__file__).parent.parent.parent / "examples" / "user_management_system"
    
    print("=" * 60)
    print("🔍 開始解析範例專案...")
    print("=" * 60)
    
    results = parser.parse_directory(str(example_dir))
    print(f"\n✅ 解析完成: {sum(results.values())}/{len(results)} 個檔案成功")
    
    # 建立 RAG 索引
    print("\n" + "=" * 60)
    print("🔧 建立 RAG 索引...")
    print("=" * 60)
    
    rag = SimpleRAG()
    rag.index_functions(parser)
    
    # 測試查詢
    print("\n" + "=" * 60)
    print("🔎 測試自然語言查詢")
    print("=" * 60)
    
    test_queries = [
        "使用者登入",
        "驗證密碼",
        "檢查權限",
        "快取資料",
        "資料庫查詢"
    ]
    
    for query in test_queries:
        print(f"\n查詢: '{query}'")
        print("-" * 40)
        
        results = rag.search(query, top_k=3)
        
        for i, (chunk, score) in enumerate(results, 1):
            print(f"  {i}. {chunk.func_name:25s} (相似度: {score:.3f})")
            print(f"     📁 {Path(chunk.file).name}:{chunk.line}")
            if score > 0:
                print(f"     📝 參數: {', '.join(chunk.params) if chunk.params else '無'}")
