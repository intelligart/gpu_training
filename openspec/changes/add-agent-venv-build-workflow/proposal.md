## Why

議題 4 的靜態過濾可排除結構不完整的 venv，但沒有可重跑的建立、依賴驗證、節點核准與發布流程。使用者已選擇「英文 guideline＋標準建立／驗證腳本」，讓獲准的 agent 能建立新版本，而不是修改正在使用的共同環境。

## What Changes

- 新增獨立的 `venv_workflow.py` CLI，分開執行唯讀 plan、明確核准後的 build/check，以及附帶節點驗收證據的 publish。
- 預設使用 `/usr/bin/python3.10`，名稱採 `<project>-py310-cu128-v001`；依賴變更建立 `v002`，不覆寫、搬移或複製既有 venv。
- 從指定完整 Git commit 的 dependency lock 建立，保存 lock checksum、實際 Python／套件資訊、錯誤及核准紀錄。
- 在 discovery root 外的固定最終 prefix 建立，全部檢查及允許節點的 smoke 通過後，才以不覆寫既有名稱的 symlink 發布。避免 build 中的環境提早列出，也避免搬移破壞 activation script／entrypoint 路徑。
- 新增單一英文使用者／agent 指南與可複製的請求範本，透過既有 onboarding tool/resource/prompt 提供；同步更新相關入口與乾淨封裝測試。
- 保留既有 `list_venvs` 的靜態、無執行副作用契約，以及 legacy 名稱／完整路徑用法；不把 listing 當成所有 worker 的核准證明。

## Capabilities

### New Capabilities

- `managed-training-venvs`：受控的新環境建立、固定 prefix、版本／發布保護、依賴及節點驗收證據，以及一致的 agent 指南。

### Modified Capabilities

無。沿用另一 active change 的 `shared-venv-discovery` 契約，不修改其過濾需求。

## Impact

- Target repo：`gpu_training`。新增 CLI、英文指南及 focused tests；整合涉及 `onboarding.py`、相關指南、release allowlist、artifact builder 和 onboarding packaging/protocol tests。
- 不新增第三方 runtime dependencies，不新增 `create_venv` MCP tool，不啟用既有但未受支援的 `/venvs/create`。
- 後續 source integration 必須與現有 `fix-venv-discovery-and-job-artifact-access` lane 排序，保留其未提交內容；任何新封裝都需獨立核准，不能沿用既有 1.0.2 checksum 的部署授權。
- NAS build/publish roots、執行主機、存取權、磁碟與網路影響及 rollback 須另行核准；本 proposal 不授權建立環境、安裝套件、提交 job 或重啟服務。

## Non-goals

- 不實作一般使用者可自行呼叫的環境建立 API、SSO/RBAC、per-user execution 或 sandbox。
- 不修正跨節點 UID/GID、不建立群組、不變更既有 NAS ACL／權限，也不完成議題 3 的產物存取 rollout。
- 不新增 CPU-only Slurm profile、不自動送 GPU smoke、不遷移／刪除舊 venv，不自動修改正在執行的 job。
