## Context

動機與已確認範圍見 [proposal](proposal.md)。Owner 已核准本設計及 source implementation；production migration、service 切換、既有產物登記與 canary 仍須逐步另取核准。

唯讀採證：
- `slurm_server.py` 的 `get_available_venvs` 收集所有目錄，只以 `exists` 標記 activation script；`mcp_server.py` 的 `list_venvs` 忽略該標記。
- Worker 的 `render_job_environment` 要求可讀 activation script、可執行 `python`／`python3`，再實際啟動直譯器；不要求 pip。
- API/MCP 以 hank 執行，effective `UMask=0027`。`mcpdemo` 只有自己的群組；已檢查的 NAS 使用者目錄為 hank:sudo、2750。
- Checkout 與已安裝 1.0.1 的 API/MCP 檔案 SHA256 相同；這不代替未來部署時的 process/release 採證。
- 現有 metadata 有 submission/source/run/script/log 關聯及 recovery record，但沒有 output 欄位。API unit 允許寫 logs/recovery/runs/cache，未允許寫 experiments。
- 主規格目錄尚未同步 capability；既有 active onboarding 規格描述的是未提供 output 欄位的版本。本 change 明確新增可選欄位並同步指南，不覆寫其歷史 checklist。

## Goals / Non-Goals

**Goals:**
- 先獨立修復 venv 清單，再落地明確 output 登記與受控群組唯讀發布。
- 讓權限修正不依賴 training command、選用 venv 或 job 正常退出。
- 保留舊 MCP／手動 HTTP request，讓未登記 output 與已發布 output 可區分。
- 任何發布錯誤均可查核、可重試，不重送 training、不修改 checkpoint bytes。

**Non-Goals:**
- 不自動產生 submission/job-ID output，不注入 output adapter，不改寫 command/config。
- 不建立 venv、不刪除不完整目錄，不引入身份驗證、sandbox、Slurm accounting 或新管理型 MCP tool。
- 不向群組開放 source、source cache、dataset、模型輸入或整個 NAS。
- 不保證 shared-hank command 無法跨目錄寫入；唯讀驗收針對直接以一般 Linux 帳號存取。

## Decisions

### 1. 靜態 venv 檢查沿用現行 worker 契約

在既有 API 模組集中表示最低檔案條件，API discovery 使用相同條件，並以 focused regression tests 防止它與生成的 worker guard 漂移。列舉不啟動任何 executable。

保留 `/venvs` 的 `venvs` 陣列及有效項目的 name/path 契約；additive 提供 invalid 項目及原因，MCP 不把 invalid 或舊 backend 明確 `exists=false` 的項目放入 Available。若 root 不存在，明示未設定；若 root 存取或 I/O 失敗，回報錯誤，不轉成成功空清單。

不要求 pip，不用每次 `import torch` 或 CUDA probe 代替靜態檢查。Worker 原本的啟動檢查仍保留，不因 discovery 通過而跳過。

### 2. Output 是明確登記，不是完整 managed-output

MCP `submit_job` 與 API request additive 加入 `output_dir: str = ""`；名稱、用途及回應在共用 onboarding 內容中一致。使用者仍須自行讓 command/config 指向相同路徑。

新登記只接受 experiments/username 下的全新專用子目錄；拒絕 namespace root、`..`、symlink 路徑元件、跨 filesystem、重疊登記、既有目錄及非預期 owner。以受控登記鎖及 exclusive directory creation 保護並行請求；鎖不涵蓋 training runtime。

舊請求不加新必填參數，也不修改手動 HTTP default venv 行為；未提供 output 時明示 `output_registered=false` 與 warning，不能宣稱 command 所有輸出已被保護。這只延續現有入口，不是尚未實作的 managed-output 模式或其 legacy fallback。

註冊錯誤必須在 `sbatch` 前失敗。若資料已準備但 source/sbatch 失敗，保留明確的 failed preparation 記錄，不自動刪除、覆寫或釋放成別的 job 可重用目錄。

### 3. 在 sbatch 前保存可恢復的登記

重用既有 submission UUID 及精確 log root，在該 root 保存原子寫入的版本化產物登記；內容限 submission、audit username、核准 log/output、預期 owner/GID 及 root filesystem/inode identity，不包含 credentials 或任意命令。

登記在 `sbatch` 前 fsync 完成。既有 SQLite schema additive 加入 `output_dir`、登記檔案路徑，保留舊 rows 的未登記含義；既有 metadata finalize recovery 同時帶上這些關聯。發布器不必等 SQLite finalize 才能補處理，也不以 wildcard 搜尋任意 output。

新提交登記不接受現有 output；既有 job 551 只能透過另行核准的 legacy-adoption 步驟，核對真實 submission/log/output、原始 root identity 與 attributes 備份後加入登記。不得將此特殊修復開成一般 API bypass。

### 4. 一個 controller 發布器處理所有權限修正

採用一個標準函式庫模組 `artifact_access.py`，集中登記驗證、單次 reconcile、dry-run 及診斷；API 重用它，不新增第三方套件。獨立 oneshot systemd service/timer 在 controller 執行，避免 API request 等待遞迴掃描，也不讓 worker 依賴只有 controller 才有的 release 路徑。

```text
MCP / HTTP --> validate --> durable registration --> sbatch
                                  |
                                  v
                       controller publisher timer
                                  |
                                  v
                        registered logs / output
```

發布器以 hank 與 `SupplementaryGroups=slurm-users` 執行，沒有 sudo/root 權限；只允許寫入核准 logs/experiments。預設每次完成後 15 秒再掃描，不重疊執行。可用受控 one-shot 加速修復，但不複製另一套 chmod 邏輯。

不依賴 EXIT trap、completion marker、queue 消失或 accounting。已登記檔案在 job 執行中也可被發布；這符合 live log 讀取需求，且讓取消、SIGKILL、節點掉電後已落盤 NAS 檔案仍能補處理。發布不表示檔案內容已完成或 training 已成功。

記錄目前路徑、最後嘗試／成功時間及錯誤；單一登記失敗不能停止其他登記的檢查，也不能被吞成成功。重新啟動後讀取持久登記，不依賴記憶體 queue。未登記 root 不掃描；此 change 不新增 retention/deletion。

### 5. 僅修核准範圍的 metadata

Root 及必要父目錄目標為 hank:slurm-users、2750；一般資料檔提供群組讀、移除群組寫與 other 權限，原本 0600 的檔案因此可讀。保留 owner 所需權限與既有必要執行位，不把資料檔一律加 executable。

發布器每次重新驗證 root identity、owner、namespace 及 filesystem，以不跟隨連結的 descriptor-based 走訪修改核准 inode。拒絕 regular file 的額外 hardlinks、symlink、device/FIFO/socket、跨 filesystem 或非預期 owner，列出原因且不宣告完整成功；不刪除這些項目，也不修改其目標。

Root identity 的持久比對使用 filesystem ID 與 inode，不以 client-local st_dev 識別同一 NAS。Linux NFS 使用 kernel volume 的 server／port／FSID；其他 filesystem 使用非零 kernel FSID，無法取得時明確失敗。每輪走訪仍以當次已驗證 descriptor 的 st_dev 阻擋跨 filesystem。新版登記 schema 為 2，拒絕缺少穩定 identity 的舊候選記錄，不猜測升級；Operator adoption 須同時釘住核准 dry-run 的 filesystem ID、device 與 inode，防止核准後更換掛載或 root。

不用 `chmod -R`／`chgrp -R` 掃整個 experiments、user namespace 或 NAS，不修改 slurm-runs。現有 POSIX/default ACL 或 NAS ACL 若會額外授權他人，須在 preflight 識別並保存；無法驗證一般帳號拒絕條件或可靠還原便阻擋 rollout，不靠假設 mode bits 已涵蓋所有 ACL。

此防護避免誤改輸入及其他路徑，不宣稱能抵禦同 UID 的惡意 job；共享 hank 仍能修改其他 hank-owned 資料。

### 6. 發布狀態、啟用及相容性

以 `GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED=0` 為預設，避免尚未建立群組或 NAS policy 時默默改權限。Disabled 時舊請求仍依既有行為；帶 `output_dir` 的請求明確失敗，不忽略新參數。Venv discovery 修正不依賴此 flag。

啟用前必須先驗證群組、父目錄、publisher readiness。API 只因新註冊目錄的建立增加 experiments 的受控 ReadWritePaths；保持 ProtectSystem、原本 Group、MCP network boundary 等限制。不要把 venv root 加進 write allowlist。

Submit/history additive 提供 output 路徑、是否登記及 `artifact_access`：pending、published、error、stale、disabled、最後檢查時間與原因。狀態來自原子更新的發布結果；超過 60 秒未成功檢查則顯示 stale，不能永遠展示舊 published。大量檔案或 NAS 故障時允許 pending/error/stale，不虛構即時可讀。

已 published 只代表上次掃描；之後新建 0600 檔案可能等待下一輪。健康、最多 100 個一般檔案的驗收案例在停止寫入後 60 秒內必須可讀。Training status/exit code 維持獨立；本 change 不補造 authoritative terminal-state 功能。

### 7. File lanes 與驗證

Venv/API、output/MCP contract 會共同修改 `slurm_server.py` 及既有 tests，因此同一整合 writer 依序完成，不以兩個平行 session 同時改檔。Publisher、deployment 與文件 lane 只在 contract 穩定後接續。

Focused Python tests 經 MCP 跑，不在本機或 raw HTTP fallback；現行 GPU 配額／核准 venv 不改，任何測試 job 仍需明確資源核准。以 temporary fixture 測完整／缺 activate／斷連結／無 pip、路徑保留競爭、0600 發布、連結不越界、無 completion marker、I/O 失敗與重啟重試。

Packaging 加入新模組及 service/timer，以 clean-artifact tests 確認不依賴 checkout。實作 docs 必須整合遠端較新的 user-scope、job 551 及 Python 規則，不覆蓋為本機舊稿。既有 onboarding schema-preservation 的文字明確標為前版行為並同步 tool/resource/prompt。

## Risks / Trade-offs

- [共同群組可互讀] → 明示是 trusted-team policy；不得宣稱 username 已認證、per-user ACL 或 sandbox。
- [Command 寫到未登記位置] → 回應只保證登記路徑；使用者檢查 command/config，一般請求不猜測、不自動適配。
- [大量 output 的掃描與 NAS 負載] → 只做 metadata、一次一個 pass；記錄耗時及 stale，不把小型驗收時限冒充無限制 SLA。
- [服務或 NAS 中斷] → 持久登記、失敗狀態及可重跑 pass；無法落盤的檔案不承諾復原。
- [縮小 root 權限影響既有使用者] → 先盤點現有存取者與核准成員，再逐路徑 migration；不能先改 root 再發現帳號被擋。
- [新群組尚未進入既有 process credentials] → 核對有效 supplementary groups，服務切換與使用者重新登入列入獨立核准步驟，不自動重啟。

## Migration Plan

本段是未執行的 rollout gate。Owner 核准 design 後才能 apply；下列 production 步驟仍須再次核准。

1. **離線實作／封裝**：保留 dirty worktree，指定 branch/整合 writer，先修 venv，後加 output 登記與 publisher。使用新 release，不覆寫 `/opt/gpu-platform/releases/1.0.1`。完成 focused tests、artifact、OpenSpec 與 Wave gates。
2. **唯讀 preflight**：在 controller `ia-ai-server-5` 及允許寫入產物的 workers 核對 hostname、掛載、UID/GID、ACL、NAS 可寫條件及現行 service/process 版本。候選 worker 為 `ia-ai-server-4`、`AI-Server-6`、`ia-ai-server-5090`；未核准不跨節點 SSH。確認無 active jobs，否則維持 blocked、不進行切換。
3. **顯示核准清單**：列出各節點的可用且一致 GID、hank 與核准使用者成員表、所有待修改父目錄及精確 job roots、API/MCP 短暫不可用窗口、新 service/timer、備份及 rollback command。`mcpdemo` 不加入 sudo/docker，也不為此在所有 worker 建立使用者帳號。
4. **群組與 NAS migration**：明確授權後，以 `sudo -A` 執行必要管理步驟。保留原 owner/group/mode/ACL 與內容 checksum；只調整 logs、experiments 及已核准父目錄／登記 roots。若 NAS 權限不支援，停止而非擴大權限或改成 root publisher。
5. **Job 551 修復**：核對 database／recovery 中的真實 submission/log，對照既有 output，產生 dry-run 路徑清單，再取核准執行 legacy adoption。只修權限與登記，確認 checkpoint checksum 不變，不重送原 training command。
6. **啟用及驗收**：核准後安裝新 API/MCP artifact 與 publisher units，驗證 service 有新群組、timer 可運作，再開啟 flag；不重啟 Slurm/Munge。任何 MCP canary 另列核准 username、venv、node、GPU/mem/time、command、output、停止條件及 job-specific 清理計畫。
7. **獨立驗收**：reviewer 以 mcpdemo 的新登入 session 確認已取得群組，讀 job 551 及核准 canary 的 log/output；canary 含 0600 fixture、成功及非零退出案例。對 fixture 實際嘗試寫入／新增須失敗；非群組的一般測試身分讀取須失敗。同群組互讀、60 秒時限、異常補處理及檔案 checksum 均留證據。沒有核准 outsider 身分時先阻擋驗收，不偷偷建新帳號。
8. **回滾**：停止 timer／停用新登記，恢復上一版 API/MCP artifact/config 與只讀 health checks。依備份、精確路徑及 active reference 檢查恢復 attributes；仍有使用新群組的 jobs/process/files 時保留必要成員與 GID，另約窗口，不強行刪群組。保留 additive metadata、logs、outputs、SQLite 及 Slurm spool；不取消既有 job、不刪產物。
