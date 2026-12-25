## Why

對話議題 4 的不完整 venv 仍被 MCP 顯示為可用，造成可避免的提交失敗；議題 3 的新使用者雖可完成 training，卻因 shared-hank、NAS 群組及檔案權限而無法取回 log/checkpoint。需要先讓環境發現可信，並為已明確登記的 job 產物提供可驗收的帳號層級唯讀存取。

## What Changes

- `list_venvs` 只將通過現行 worker 最低結構檢查的目錄列為可用，保留排除原因供 Operator 查核；不在列舉時執行 Python、安裝套件或刪除目錄。
- MCP 與內部 API additive 新增可選 `output_dir`，由呼叫者明確登記專用輸出目錄；驗證、保留並持久化該路徑與 submission/log 的關聯，不解析任意 shell/config 猜測 output。
- 既有未提供 `output_dir` 的請求保留相容性，但明示 output 未登記、不在本次發布保證內；這不是先前討論的 managed-output 模式或其自動降級。
- 規劃專用 `slurm-users` 群組，僅開放核准的 log/output 及必要父目錄，處理原本 `0600` 的檔案；不開放整個 `slurm-runs`、source cache、dataset、venv 或模型輸入。
- 以可重跑的受控發布器修正已登記產物的群組讀取權限，包含非零退出、取消、SIGKILL、節點中斷及服務重啟後的補處理；不單靠 batch EXIT trap，也不以權限發布狀態冒充 training terminal state。
- 分開規劃既有 job 551 的指定路徑修復、未來 submission 的持久修正，以及非 sudo 使用者／非群組使用者的獨立驗收。

已確認範圍：Owner 選擇先做明確 output 路徑登記；自動 submission/job-ID output、程式 adapter、attempt/resume 配置、venv builder 及身份隔離不在本 change。

## Capabilities

### New Capabilities

- `shared-venv-discovery`: 可用 venv 的最低結構、診斷與無副作用的發現契約。
- `job-artifact-access`: 明確 output 登記、受限群組唯讀發布、異常補處理及分階段遷移契約。

### Modified Capabilities

無。主規格目錄目前尚無已同步 capability；既有 active changes 的歷史規格與 checklist 不覆寫。本 change 明確擴充先前 onboarding 版本的 submission schema，實作時須同步共用指南，不再宣稱完全沒有 output 欄位。

## Impact

- Target repo：`gpu_training`。預期影響 `slurm_server.py`、`mcp_server.py`、`onboarding.py`、focused tests、發布器模組、deploy artifact/systemd 範本與直接相關使用文件。
- API／metadata：保留既有 request 欄位、手動 HTTP 相容入口與 submission/source/log 識別；新增欄位與 schema migration 採 additive，錯誤須可追溯。
- 營運：群組、NAS 權限、service 切換、job 551 修復與 MCP canary 均是另需 Owner 核准節點、影響、窗口及 rollback 的步驟。本提案只寫規劃，不授權這些操作。
- 信任邊界：同群組成員能讀取彼此已發布的產物；直接以一般帳號不可寫，不代表經 MCP 以 hank 執行的 command 不能寫。不得宣稱完成 per-user ownership、sandbox 或多租戶隔離。
- 實作須保留目前 dirty worktree，整合遠端較新的 onboarding／venv 文件，不以本機舊稿覆蓋。未明確設定 `WAVE_GH_REPO` 前不建立或修改 GitHub issues。
