## Context

見 [proposal.md](proposal.md)。API 與發布器目前各有 NAS 常數；舊 manifest 保存實體路徑，服務限制可寫位置。現有 `slurm_workspace` 已有內容，不能當成空目錄初始化。四台共用 hank 執行，`username` 不是所有權證據。

## Goals / Non-Goals

新提交單寫新位置、歷史依紀錄讀取。保留提交識別、工作副本、失敗復原與授權讀取。此案不搬 SQLite、服務安裝、節點暫存或任意使用者檔案，不提供帳號隔離，不解析 shell 來限制所有寫入。

## Decisions

1. 共用路徑解析，以 `/storage/Internal_NAS/slurm_workspace` 為根。`users/<username>/{runs,logs}/<submission_id>` 分開；`experiments/<project>/<run-id>` 與 `datasets` 位於同一使用者下。`shared/{datasets,models,venvs}` 供共用；`_system/{interpreters,venv-builds,source-cache,recovery}` 供平台。保留快取的使用者、來源鎖與復原識別。新 job 的 `--chdir` 指向已準備的 run，不繼承 API release 目錄。
2. 不用舊根重導或雙寫。註冊前驗證使用者與每段路徑、拒絕跨界與符號連結並獨占建立。舊欄位值立即報錯，要求同步更新命令／設定；未指定仍警告未註冊。先調整尚未歸檔的舊規格使其按版本區分。
3. 依已記錄的 submission、根目錄與檔案身份分流歷史讀取、復原和既有 manifest 核對，不推算新位置、不重複收編。沿用受限目錄操作。使用者父層只給必要穿越權；僅核准的 log/output 可群組讀取，發布器不可寫整個 workspace。舊資料不納入例行自動清理。
4. 在 `_system/interpreters` 另裝 CPython 3.12.3；由 `intelligart/ltxrefinement-repro` 的 `1dfafcd2164e5c7639d39941cb42caac712de126` 取 `experiments/ANCHOR1/env/requirements-{wan,eval}.txt`，核對 v001 留存雜湊。直接在 `_system/venv-builds/anchor1-{wan,eval}-py312-cu128-v002` 分別建置，不複製 v001。雙根靜態查詢保留舊名與絕對路徑，略過底線名稱，異目標同名拒絕。驗收後才在 `shared/venvs` 新增連結。

## Risks / Trade-offs

- 舊客戶端失敗 → 提前公告新路徑、提供一致範例及明確錯誤，不靜默改寫。
- NAS 缺掛載、權限外溢或容量不足 → 四台核對掛載、可執行性、ACL 與兩版並存空間；不遞迴改權限。
- 誤刪共享資料 → 以提交來源、本人確認、引用清單與可還原備份共同判定；缺一保留。

## Migration Plan

先整合最新主線並保留未提交工作；測試後只推審查分支。另核准 NAS 準備與建置。無活動 job 且暫停新提交後備份資料庫、設定、版本與權限，依核准 checksum 切換 Server5 API、MCP、發布器。先驗歷史與新路徑，再測四台及發布 v002。若失敗停止新提交、保留新紀錄，還原先前版本與設定，不用舊 DB 覆寫新資料；無法安全讀取新紀錄時維持停寫待復原。另案逐批移除已核准且不再引用的舊資料。
