## Why

工作副本、產物、日誌與環境分散在不同 NAS 根目錄。使用者難以區分平台建立的資料與自己的實驗，直接移動舊目錄也會破壞歷史查詢及 Python 絕對路徑。

## What Changes

- 以 `/storage/Internal_NAS/slurm_workspace` 下的 `users`、`shared`、`_system` 管理新資料。
- **BREAKING**：切換後立即拒絕新提交使用舊 `output_dir`，不改寫命令；既有歷史、產物及環境仍可讀取。
- 在新位置獨立重建 CPython 3.12.3 與 ANCHOR1 WAN／eval v002，四台驗收後才發布，保留 v001。
- 更新 MCP 指南、API、發布器及部署設定；逐批審核舊資料，不以共用執行帳號判斷歸屬。

## Capabilities

### New Capabilities

- `slurm-workspace-layout`：新寫入位置、舊資料相容、環境重建與退役界線。

### Modified Capabilities

目前主規格尚無對應條目。切換前須協調進行中的 `job-artifact-access` 舊輸出限制與 `managed-training-venvs` 舊路徑規劃，避免日後歸檔回復舊規則。

## Impact

目標為 `intelligart/gpu_training`，涉及新舊 MCP／HTTP 客戶端、四台 worker、NAS 權限、systemd 寫入範圍與版本回滾。規劃不執行推送、建置、部署或資料刪除。
