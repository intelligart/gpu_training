## Purpose

提供獲准的 Operator／agent 可重跑的新 training venv 建立、驗證與發布流程，保留指定來源、依賴及節點驗收證據，避免未完成環境被誤用、修改正在使用的版本或因搬移而破壞固定路徑。

## ADDED Requirements

### Requirement: 工作區切換
切換後新建置 SHALL 使用 `slurm_workspace/_system/venv-builds`，新名稱只發布到 `slurm_workspace/shared/venvs`，舊環境原地保留。

#### Scenario: 舊名仍有使用者
- **WHEN** 新版與舊版同時存在
- **THEN** 兩個版本分別解析到自己的實體目錄，不改動舊直譯器

### Requirement: 唯讀計畫與執行核准分離
流程 SHALL 先確認 project、username audit label、版本、Python 路徑／版本、CUDA compatibility、repo/full commit、lock、必要 imports 與允許節點，輸出可供核准的正規化計畫及 digest。Plan MUST NOT 建立目錄、下載／安裝套件、執行環境 Python、改權限或送 job；後續執行 SHALL 要求相符計畫及明確核准資訊。

#### Scenario: 必要資料缺少
- **WHEN** agent 未提供 lock 或允許節點
- **THEN** 流程明確指出缺少欄位並停止
- **AND** 不猜測、建立環境或提交測試

#### Scenario: 核准後輸入改變
- **WHEN** 來源、lock、目標路徑或其他計畫輸入與已核准 digest 不符
- **THEN** 執行被拒絕，必須重新 plan 與核准

### Requirement: 固定路徑與版本化環境
流程 SHALL 預設使用 `/usr/bin/python3.10` 與包含 project／Python／CUDA／版本的名稱，例如 `my-training-py310-cu128-v001`。環境 SHALL 從開始即建立於最終實體 prefix，不搬移或複製既有 venv；依賴變更 MUST 建立新版本，不在已發布版本原地安裝／升級。

#### Scenario: 更新既有環境的套件
- **WHEN** 使用者要求變更已發布 v001 的依賴
- **THEN** agent 提出 v002 的新計畫
- **AND** v001 的 prefix、套件及既有 jobs 保持不變

#### Scenario: 要求其他 Python 版本
- **WHEN** 選擇 Python 3.10 以外的 runtime
- **THEN** 必須使用 Operator 已提供且所有允許 worker 都能使用的同一路徑 interpreter
- **AND** 不自行安裝系統 Python，也不宣稱 NAS venv 自帶可攜式 runtime

### Requirement: 依賴來源與驗證結果可追查
建立 SHALL 使用指定完整 commit checkout 中、受支援且版本固定的 dependency lock，核對並保存 lock checksum、實際 Python／runtime 路徑、pip check、必要 imports、resolved freeze、時間及建置狀態。安裝／檢查 SHALL 使用新 prefix 的 Python，不改用系統 pip 或其他環境；錯誤 MUST 明確回報且不洩露套件來源憑證。

#### Scenario: 來源或依賴不適合重建
- **WHEN** checkout／lock 不符指定來源，或只有未固定依賴、未支援格式
- **THEN** 明確停止，要求先提交適用的 lock
- **AND** 不暗中安裝最新套件或改用其他 dependency 檔案

#### Scenario: 安裝或 import 失敗
- **WHEN** pip 安裝、依賴一致性或必要 import 檢查失敗
- **THEN** 結果為非成功且保留具體診斷
- **AND** 不發布環境，也不把 freeze 當作完整 hashes 的重現保證

### Requirement: 同名建立與部分失敗不得污染其他環境
建立 SHALL exclusive 保留新 prefix；同名競爭只接受一次，不同名稱使用獨立的可變建置狀態。已存在、失敗或不確定的 reservation MUST NOT 被自動覆寫、刪除或重用。

#### Scenario: 兩個 agent 同時建立相同版本
- **WHEN** 兩個已核准建立同時請求同一個名稱
- **THEN** 只有一個能取得新 prefix
- **AND** 另一個明確回報衝突，不修改先前建置

#### Scenario: 建立過程被中斷
- **WHEN** 建置未完成或留下失敗／未完成紀錄
- **THEN** 該 prefix 不會以 managed 名稱發布
- **AND** 後續執行不把它當成可直接重用的成功環境

### Requirement: 發布前驗證所有允許節點
發布 SHALL 要求建置檢查及每個允許節點的另外核准 Slurm MCP smoke 證據；證據須對應同一建置 digest／prefix，包含真實 job/submission ID、實際節點、Python／CUDA 資訊及最小 GPU 運算結果。只有 listing、單一節點成功或 Slurm COMPLETED MUST NOT 取代完整核准。

#### Scenario: 只完成部分節點
- **WHEN** 計畫允許兩台 worker，但只有一台通過 smoke
- **THEN** 不發布，也不推論另一台相容

#### Scenario: 證據與本次建置不符
- **WHEN** smoke 指向不同 prefix、digest、節點，或缺少必要結果
- **THEN** 發布被拒絕，並指出不一致項目

#### Scenario: 尚未取得 GPU 資源授權
- **WHEN** agent 只獲准建立環境或閱讀指南
- **THEN** 不自動提交 GPU smoke
- **AND** 不改用本機 training、raw HTTP、直接 sbatch 或虛構的 gpu=0／TimeLimit 參數

### Requirement: 只有驗收完成的 managed 環境進入發布名稱
建置中的實體 prefix SHALL 位於 discovery root 之外。全部驗收與 Operator 核准完成後，流程 SHALL 不覆寫既有名稱地發布到標準 venv namespace，並保留最終實體 prefix。Legacy discovery 的名稱／完整路徑及靜態無執行副作用契約 MUST 保持。

#### Scenario: 建立及發布前後
- **WHEN** managed 環境仍在建立、失敗或僅通過 CPU 檢查
- **THEN** 標準 `list_venvs` 不會因該建置出現新的 managed 可用名稱
- **AND** 發布完成後，新名稱可沿用既有 MCP venv 參數使用，不搬移實體 prefix

#### Scenario: 發布名稱已存在
- **WHEN** 該名稱已指向不同目標，或不符相同建置與核准紀錄
- **THEN** 明確拒絕，不覆寫或切換既有名稱
- **AND** 同一有效建置的重複發布可明確回報 already-published，不再次建立環境

#### Scenario: 查詢舊環境
- **WHEN** 使用者透過既有 listing 查詢 legacy venv
- **THEN** 不新增 interpreter／pip／CUDA 執行副作用或新的核准推論
- **AND** 仍可依既有最低結構契約列出沒有 pip 的環境

### Requirement: 使用者與 agent 取得一致且完整的指南
系統 SHALL 提供單一英文建立指南與可複製的 agent 請求範本，明示角色、必要資料、plan/build/check/publish、版本升級、失敗停止與權限界線。既有 onboarding tool/resource/prompt SHALL 提供相同版本的相關內容；只有 MCP access 的 client 不需讀取 server filesystem 才能取得完整指引。

#### Scenario: MCP-only client 取得建立指引
- **WHEN** client 透過現有 onboarding tool 取得指南
- **THEN** 可取得完整英文流程及請求範本，與 resource/prompt 使用相同來源
- **AND** 閱讀本身不建立 venv、不取得 shell／sudo，也不提交 job

#### Scenario: 乾淨 release 或指南缺失
- **WHEN** 從宣告 inputs 重建並執行乾淨 release
- **THEN** CLI 與指南存在且內容版本一致，不包含未列入 allowlist 的私有檔案
- **AND** 指南缺失或無法讀取時明確失敗，不回傳缺段落的成功結果
