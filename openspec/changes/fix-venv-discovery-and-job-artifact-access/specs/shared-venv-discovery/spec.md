## Purpose

讓 MCP 使用者取得符合現行 job 啟動最低要求的共享 venv 清單，避免把未完成目錄當成可用環境。發現結果只代表查詢主機上的靜態結構，不冒充所有 worker、套件或 GPU 相容性驗證，也不觸發環境建立或修復。

## ADDED Requirements

### Requirement: 可用清單符合 worker 最低結構契約
系統 SHALL 僅將 `bin/activate` 可讀、`bin/python` 與 `bin/python3` 可執行且其 symlink 可解析的共享環境列為可用。系統 MUST NOT 只以目錄存在或 activation script 存在判定可用。

#### Scenario: 未完成目錄
- **WHEN** NAS root 下存在目錄，但缺少可讀的 `bin/activate`
- **THEN** API 的可用環境陣列與 MCP 的 Available 清單均不包含該目錄

#### Scenario: 直譯器缺少或失效
- **WHEN** activation script 可讀，但任一直譯器缺少、不可執行或指向不存在的目標
- **THEN** 該環境不列為可用

#### Scenario: 不包含 pip 的有效環境
- **WHEN** 環境符合最低結構要求，但沒有 `bin/pip`
- **THEN** 系統仍將該環境列為結構有效
- **AND** 不將 pip 當作 training 啟動的額外必要條件

### Requirement: 發現操作沒有環境執行副作用
環境發現 SHALL 只查核檔案結構及存取條件，MUST NOT 執行列舉到的 Python、import 套件、探測 CUDA、寫入目錄、建立環境或刪除不完整目錄。

#### Scenario: 查詢包含自訂直譯器的目錄
- **WHEN** 使用者呼叫 `list_venvs`
- **THEN** 不會啟動環境內的任何 executable
- **AND** 所有被檢查目錄的內容及權限維持不變

### Requirement: 排除與讀取失敗可辨識
系統 SHALL 向 Operator 提供被排除目錄及原因；無有效環境與無法讀取環境 root MUST 可區分。MCP MUST NOT 把明確標記無效的舊 backend 項目重新包裝成可用，也 MUST NOT 將查詢失敗回報為成功的空清單。

#### Scenario: 同時包含有效及無效環境
- **WHEN** 發現一個有效環境與一個缺 activation script 的目錄
- **THEN** 可用清單只含有效環境
- **AND** Operator 可查到另一目錄被排除的具體原因

#### Scenario: 環境 root 無法讀取
- **WHEN** root 存取被拒絕或 NAS I/O 失敗
- **THEN** API/MCP 回報可辨識的查詢錯誤
- **AND** 不宣稱目前沒有任何 venv

### Requirement: 靜態清單不取代 worker 驗證
系統 SHALL 保留已核准環境的名稱／路徑契約及 worker 啟動前檢查，並 SHALL 明示結構有效不保證目標節點的 Python 啟動、套件、driver 或 CUDA 相容。

#### Scenario: 只在查詢主機上可啟動
- **WHEN** 環境在查詢主機通過結構檢查，但在分配的 worker 上直譯器無法啟動
- **THEN** job 在執行使用者 command 前明確失敗
- **AND** 不降級使用系統 Python 或其他 venv
