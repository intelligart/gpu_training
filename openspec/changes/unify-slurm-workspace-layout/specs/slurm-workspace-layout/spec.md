## Purpose

讓四台 Slurm 節點與 MCP、HTTP 使用者遵循相同的 NAS 目錄配置，明確區分新提交與歷史讀取，保護既有環境、實驗成果與未確認歸屬的資料。

## ADDED Requirements

### Requirement: 新工作區

平台 SHALL 在 `/storage/Internal_NAS/slurm_workspace` 下分隔 `users/<username>/{runs,logs,experiments,datasets}`、`shared/{datasets,models,venvs}` 及 `_system/{source-cache,recovery,interpreters,venv-builds}`，不得將共享讀取權擴及工作副本或內部資料。

#### Scenario: 同名工作
- **WHEN** 同一使用者從 MCP 與 HTTP 提交同名命令
- **THEN** 每次從各自 `runs/<submission_id>` 啟動，日誌位於相應 `logs/<submission_id>`，不依賴 API 本機目錄

### Requirement: 新輸出註冊

新提交 MUST 只接受當前使用者新工作區 `experiments/<project>/<run-id>` 的全新專用輸出目錄。指南與錯誤訊息 SHALL 告知同步更新命令或設定。

#### Scenario: 過時或不安全的目錄
- **WHEN** 提供舊 `output_dir`、其他使用者路徑、越界、符號連結或已存在的目錄
- **THEN** 在排程前明確拒絕，不改寫命令、不覆寫資料、不留下成功註冊

#### Scenario: 未指定輸出
- **WHEN** 新提交省略可選的 `output_dir`
- **THEN** 保留未註冊警告，不猜測或發布命令中的路徑

### Requirement: 歷史資料延續

平台 SHALL 保留舊工作、日誌、產物及復原紀錄的原路徑與存取限制。

#### Scenario: 新舊並存
- **WHEN** 切換後查詢舊 job 或核對新註冊
- **THEN** 舊資料仍按原識別可讀，新產物只發布到核准目錄，未授權者不能讀取，兩者不互相覆寫

### Requirement: 版本化環境

平台 SHALL 保留舊名稱及完整路徑，使用新 CPython 3.12.3 獨立重建 WAN／eval v002，且 MUST 在兩套均通過四台實測及核准後才發布新名稱。

#### Scenario: 未通過或名稱衝突
- **WHEN** 任一節點缺少同一建置的 GPU 運算證據或名稱已有其他目標
- **THEN** 不發布或覆寫，v001 和原直譯器仍可用

#### Scenario: 驗收完成
- **WHEN** 八組測試通過且獲准發布
- **THEN** `list_venvs` 同時提供兩套 v001 和兩套 v002，新名稱使用新直譯器，內部目錄不列入環境或錯誤清單

### Requirement: 逐批退役

平台 MUST 先提供唯讀清單，僅處理本人確認歸屬、無使用或保留引用、有可還原備份且本批獲准的精確項目。

#### Scenario: 共用帳號留下的檔案
- **WHEN** 僅能確認檔案由 hank 建立或仍有歷史依賴
- **THEN** 保留原件並列明原因，不自動搬移或刪除
