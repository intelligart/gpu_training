## Purpose

讓受信任內部使用者以一般 Linux 帳號讀取明確登記的 job log 與輸出，包含原本以私有權限建立的 checkpoint。發布範圍、最後檢查狀態及異常必須可追溯，不擴張成任意 NAS 權限修改、source 分享或跨使用者執行隔離。

## ADDED Requirements

### Requirement: Output 由呼叫者明確登記
MCP 與內部 API SHALL 接受 additive 可選 `output_dir`，並保留既有提交欄位、username/venv 要求及手動 HTTP 相容規則。呼叫者 SHALL 讓其 command/config 寫入同一個登記路徑；平台 MUST NOT 解析任意 shell/config 推測實際 output，也 MUST NOT 宣稱能阻止 shared-hank command 寫入其他位置。

#### Scenario: 登記新的 job 專用輸出
- **WHEN** 使用者提供核准 namespace 下的新 `output_dir` 並確認提交
- **THEN** 平台記錄該目錄與 submission、job 及 log 的關聯
- **AND** 回應包含登記的 output 路徑及產物存取狀態

#### Scenario: 相容的舊請求
- **WHEN** 請求未提供 `output_dir`
- **THEN** 原本有效的提交仍依既有規則處理
- **AND** 回應與指南明示 output 未登記，不保證 command 自行產生之檔案可被一般帳號讀取
- **AND** 不將它呈現為已完成的 managed-output 或其靜默降級模式

#### Scenario: 尚未啟用產物發布
- **WHEN** Operator 尚未啟用產物存取功能而請求要求登記 `output_dir`
- **THEN** 平台明確拒絕該登記請求
- **AND** 不在無發布能力時回報可保證讀取的 submission 成功

### Requirement: 登記範圍專屬且在提交前持久化
1.0.2 的 output 位於 `/storage/Internal_NAS/experiments/<username>/`；工作區切換後該位置僅供歷史紀錄使用。新 output SHALL 是 `/storage/Internal_NAS/slurm_workspace/users/<username>/experiments/<project>/<run-id>` 的全新專用目錄，MUST NOT 是 namespace root、另一 submission 的 output、已登記目錄的祖先或子目錄。平台 SHALL 在 `sbatch` 前持久化已核准的 log/output 登記；並行、提交失敗或 metadata finalize 失敗不得遺失已建立的關聯或誤用別的 job 目錄。

#### Scenario: 不合法或重疊路徑
- **WHEN** 請求指定 namespace 外路徑、含不安全路徑元件，或與另一登記重疊
- **THEN** 在 `sbatch` 前拒絕該請求並回報原因
- **AND** 不修改目標及其他 submission 的檔案

#### Scenario: 同時登記相同輸出
- **WHEN** 兩個並行請求指定相同目錄
- **THEN** 最多一個請求取得該目錄
- **AND** 另一請求明確失敗，不共享 output

#### Scenario: Slurm 接受後 metadata finalize 失敗
- **WHEN** Slurm 已取得 job ID，但正常 metadata 寫入失敗
- **THEN** 平台保留真實 submission/job ID、登記路徑及可重跑補處理的 recovery 資訊
- **AND** 不將該結果回報為完整成功

### Requirement: 已發布產物提供帳號層級群組唯讀
在功能啟用且一次發布成功後，`slurm-users` 的一般帳號 SHALL 可遍歷必要父目錄並讀取已登記 log/output 的一般檔案，包含原本 `0600` 的檔案，但不可新增、覆寫或刪除產物。非 owner、非特權且不在該群組的帳號 SHALL 無法讀取；同群組成員可以互讀。資料檔 MUST NOT 因發布而新增執行權限。

#### Scenario: 非 sudo 的提交者讀取 checkpoint
- **WHEN** `mcpdemo` 屬於 `slurm-users`、不屬於 sudo 群組，且 job 建立一個 `0600` checkpoint
- **THEN** 發布後該帳號可列目錄並讀取 log、output 及 checkpoint
- **AND** checkpoint bytes/checksum 不變
- **AND** 對驗收用檔案的寫入及在產物目錄新增檔案均被拒絕

#### Scenario: 群組外的一般帳號
- **WHEN** 非特權、非 owner、非 `slurm-users` 帳號嘗試讀取已發布產物
- **THEN** 目錄遍歷或檔案讀取被拒絕

### Requirement: 發布僅限登記的產物
發布 SHALL 限於經驗證的該 submission log/output 及核准父目錄，MUST NOT 遞迴處理 NAS root、整個 user namespace、`slurm-runs`、source cache、dataset、venv 或模型輸入。發布 MUST NOT 跟隨 symlink、修改共享 hardlink 的目標、跨 filesystem 走訪或修改非預期 owner 的項目；遇到不支援項目須保留原物並明確回報。

#### Scenario: Output 包含指向共享輸入的連結
- **WHEN** 已登記 output 中出現 symlink、與外部輸入共用的 hardlink 或非預期 filesystem 項目
- **THEN** 發布器不修改連結目標及共享輸入
- **AND** 記錄受影響的項目與原因，不宣稱全部發布成功

### Requirement: 發布不依賴 training 正常退出
系統 SHALL 能在沒有 batch EXIT trap 或 completion marker 的情況下，對已登記、已持久寫入 NAS 的產物重跑發布；非零退出、取消、SIGKILL、節點掉電與發布服務重啟不應使這些產物永久失去補處理路徑。無法寫入 NAS 的資料不在復原保證內。

#### Scenario: 異常中止後沒有 completion marker
- **WHEN** 登記已持久化、NAS 存在 `0600` output，但 job 在 completion marker 之前中止
- **THEN** 後續發布仍可只根據登記完成該檔案的群組讀取設定
- **AND** 不必重新執行 training 或重送 job

#### Scenario: 小型驗收案例的發布時間
- **WHEN** 已啟用的發布服務及 NAS 健康，且驗收案例最多包含 100 個一般檔案
- **THEN** 產物停止變動後 60 秒內，已登記 log/output 符合群組唯讀條件
- **AND** 此時間不作為任意大型目錄或故障 NAS 的無條件保證

### Requirement: 發布狀態與錯誤獨立於 training 結果
系統 SHALL 顯示是否登記 output、發布狀態、最後檢查時間及可定位的錯誤。狀態 MUST 區分 pending、published、error、stale 與 disabled；published 僅代表最近一次成功檢查，不代表 training 成功或之後新建檔案已立即可讀。

#### Scenario: 發布失敗或服務中斷
- **WHEN** 權限設定失敗、登記內容無效，或發布狀態超過健康檢查期限
- **THEN** 回報 error 或 stale 及其原因
- **AND** 不沿用舊成功狀態冒充當前可用
- **AND** 不改寫真實 training exit code，不取消或重送原 job

### Requirement: 遷移與回滾需要獨立核准
群組建立、成員調整、NAS 權限修改、既有產物登記、service 切換與 canary SHALL 逐步列出節點、成員/GID、精確路徑、影響、窗口、驗證及回滾，取得 Owner 核准後執行。MUST NOT 以提案或程式合併視為 production 授權。

#### Scenario: 修復既有 job 551
- **WHEN** Operator 已核對 submission/job 關聯及精確 log/output，保存 owner/group/mode/ACL 回滾資料並取得核准
- **THEN** 只登記及修復核准的既有產物及必要父目錄
- **AND** 不覆寫 checkpoint、不重跑 training、不變更來源或其他 job 內容

#### Scenario: 尚未核准 rollout
- **WHEN** 節點、GID、成員、維護窗口或可重跑回滾資料不完整
- **THEN** production 任務維持 blocked
- **AND** 不先行加群組、chmod/chgrp、重啟服務或提交驗收 job
