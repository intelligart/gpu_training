## 1. 控制面整合與路徑

- [x] 1.1 核准設計後在 `intelligart/gpu_training` 審查分支整合最新 main，保留未提交工作；對照差異確認工作目錄修正、底線過濾、既有指南與議題無遺失，協調兩份進行中的路徑規格並逐份嚴格驗證。
- [x] 1.2 統一 `slurm_server.py` 的工作副本、快取、日誌與復原位置；以 `test_source_preparation`、`test_submission_artifacts` 和 `test_submission_repository` 驗證併發隔離、NAS `--chdir` 與歷史讀取。
- [x] 1.3 實作新舊 venv 查詢及名稱解析；以 `test_legacy_http` 驗證新舊名稱、絕對路徑、底線過濾與異目標衝突。

## 2. 產物與相容性

- [x] 2.1 在 API 與 `artifact_access.py` 區分新註冊和既有紀錄；以 `test_submission_api`、`test_artifact_access` 驗證新目錄獨占、舊值和跨界拒絕且不送 job、省略欄位警告與歷史發布狀態。
- [x] 2.2 限制清理及復原範圍；用 `test_cleanup` 和新舊 manifest 混合案例驗證不刪舊資料、不跟隨連結、不擴大授權。

## 3. 指南、封裝與推送

- [x] 3.1 更新 MCP 工具說明、onboarding、HTTP 範例及英文遷移指南；測試 tool/resource/prompt 一致，命令與 `output_dir` 同址，舊客戶端可見遷移提示。
- [x] 3.2 更新發行版本、封裝清單、服務寫入範圍與回滾手冊；驗證乾淨封裝、離線 unit 檢查及 `scripts/validate-deployment-config.sh`，不得開放整個 NAS。
- [ ] 3.3 通過核准的 `PYTHONPATH=.:tests python -m unittest discover -s tests`、`git diff --check`、`./scripts/validate-wave-workflow.sh` 及本案嚴格驗證。確認 `WAVE_GH_REPO=intelligart/gpu_training`、身份及範圍後只推審查分支，以遠端 SHA 核對，不強推。

## 4. 受控重建及上線

- [ ] 4.1 另核准四台掛載／容量／權限檢查與 Server5 新目錄建立，保存原狀；重建指定 Python 和兩套 v002，以實際路徑、版本、依賴雜湊、`pip check`、freeze 及 v001 未變驗收。失敗保留未發布現場。
- [x] 4.2 核准 Server5 維護窗口、服務中斷、備份與發行雜湊後，停收提交並確認無活動工作，再切換 API、MCP 和發布器。驗證健康、歷史 job 551、舊輸出拒絕及授權界線；失敗依設計回退並保留新資料。
- [ ] 4.3 另核准 `ia-ai-server-5`、`ia-ai-server-4`、`AI-Server-6`、`ia-ai-server-5090` 每台兩個序列 MCP 測試，每次 1 GPU、4 CPU、4 GB，命令限 120 秒；先查實際占用。記錄 submission/job、建置摘要、實際目錄、imports、CUDA 運算、新產物讀取及無 chdir 錯誤；失敗只取消本輪工作且不發布。
- [ ] 4.4 八組通過後經核准獨占發布 v002；重查 `list_venvs` 與連結目標，確認 v001 仍可用。回退只撤銷無使用者且本輪新增的連結，交獨立 reviewer 重驗。

## 5. 舊資料逐批退役

- [ ] 5.1 產出唯讀清單，逐項列出來源、歸屬證據、大小、使用者及歷史引用；共用或不確定的項目必須標記保留。
- [ ] 5.2 只對本人逐批確認的無引用項目，在核准窗口驗證備份還原與清單未變後移除；記錄結果並重驗歷史讀取，失敗立即停批並復原。
