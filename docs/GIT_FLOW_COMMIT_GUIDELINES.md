# 🚀 Git 分支與 Commit 命名規範（GitHub Flow + Angular Commit Message）

本專案遵循 Angular Commit Message 規範與 GitHub Flow 工作流，旨在維持開發進度的清晰度與學術研究的可追蹤性。

---

## 1. 分支命名規則 (Branch Naming)

格式：`<type>[/<scope>]/<short-description>[-ISSUE<id>]`

- 類型 (type)：feat | fix | chore | docs | test | refactor | perf | ci | hotfix | release
- scope（可選）：模組或子系（如 analyzer、run-script、tests）
- short-description：簡潔動詞式短語，使用連字號分隔（小寫），建議 <50 字元
- ISSUE 標記（可選）：例如 `-ISSUE123` 或 `-#123`

命名要點：
- 全小寫、以連字號分隔詞彙
- 每個分支聚焦單一職責（single responsibility）
- 若與 issue 相關，於尾端加入 ISSUE 標記以便追蹤

範例：
- `chore/init-project-structure`
- `feat/analyzer/functiondef-visitor`
- `docs/readme-project-overview`
- `test/variable-tracking-pytest`
- `fix/trace-helper-indexing-ISSUE42`
- `hotfix/run-demo-windows-encoding`

---

## 2. 提交訊息規範 (Commit Message)

格式：`<type>(<scope>): <subject>`

規範要點：
- 使用 Conventional Commit（Angular）格式
- 全小寫、主詞用動詞或短語開頭（add, fix, update, remove, improve）
- subject 最好控制在 50 字元以內
- body（必要時）簡短敘述變更內容、原因、以及如何測試

常用範例：
- `feat(analyzer): implement functiondef visitor logic`
- `docs(readme): add project overview and roadmap`
- `chore(env): update run-script encoding to utf-8`
- `fix(trace): resolve variable lookup issue -#42`

---

## 3. GitHub Flow 建議工作流程（簡潔版）

1. 從 `main` 拉最新：
   ```powershell
   git checkout main
   git pull origin main
   ```
2. 建立分支（依命名規則）：
   ```powershell
   git checkout -b test/variable-tracking-pytest
   ```
3. 開發、修改、並本地測試（例如 pytest）：
   ```powershell
   python -m pytest -q
   ```
4. stage 與 commit（遵循 Angular 格式）：
   ```powershell
   git add path/to/changed
   git commit -m "test(variable): refactor test_variable_tracking to pytest and fix example_dir path" -m "修正 example_dir 為 Path(__file__).parent.parent/...；建議新增 session-scoped fixture。"
   ```
5. 推到遠端並開 PR：
   ```powershell
   git push -u origin test/variable-tracking-pytest
   ```
   使用 GitHub 網頁或 `gh` CLI 開啟 PR，標題採 Conventional Commit 標準。

6. Code review / CI 通過後合併（使用 squash 或 rebase 視專案策略而定）。

7. 本地清理已合併分支：
   ```powershell
   git checkout main
   git pull
   git branch -d test/variable-tracking-pytest
   git push origin --delete test/variable-tracking-pytest
   ```

---
