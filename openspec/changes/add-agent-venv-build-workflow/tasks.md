狀態：planning-ready，0/13。Owner 已選 guideline＋標準建立／驗證腳本，尚未核准 design/apply 或任何真實環境建立。本 change 不授權套件安裝、NAS 新 root／權限、job、service restart；議題 3／4 的限定部署授權不能沿用。

共通 gate：target repo 為 gpu_training。Owner review design 後由 coordinator 指定 branch／主要 writer，保留所有既有 dirty changes。未設定 WAVE_GH_REPO 不建立／認領 GitHub issue。每個二級標題是一個 lane；共享檔由單一整合者排序，不與現有 fix-venv-discovery-and-job-artifact-access 撞檔。

## 1. 唯讀計畫與獨占建置

File lane：新增 venv_workflow.py、tests/test_venv_workflow.py；同一 writer，先以 fixtures／subprocess stubs 實作，不安裝真實套件。

- [ ] 1.1 實作 JSON request、來源/full commit/lock、名稱／Python／節點與 canonical roots 驗證，提供無副作用 plan/digest 及明確執行核准；驗證：缺資料、越界、不符來源／核准 digest 時失敗，plan 不建立目錄、不執行 interpreter／pip／網路／Slurm。
- [ ] 1.2 實作固定最終 prefix 的 exclusive reservation、逐環境鎖與原子狀態；驗證：同名並行只成功一次、不同名稱不共享可變檔案，既有／failed reservation 不重用，中斷或 I/O 失敗沒有發布 alias。
- [ ] 1.3 從指定 checkout 的固定 lock 呼叫新 prefix Python 建立／安裝，保存來源及失敗診斷，不使用系統 pip fallback；驗證：stubs 覆蓋安裝失敗與路徑含空白，舊 venv bytes 不變，無憑證寫入紀錄。

## 2. 依賴、節點證據與發布

依賴 Lane 1；沿用同一 writer 及 file lane，不與 Lane 1 平行修改 helper/tests。

- [ ] 2.1 加入 check 與 runtime／pip check／必要 imports／freeze metadata；驗證：使用實際 prefix，版本或 import 不符明確失敗，記錄 lock/freeze digest，沒有 pip 的 legacy discovery 契約不變。
- [ ] 2.2 驗證逐節點 MCP smoke evidence 與 Operator 核准，綁定 job/submission、實際節點、prefix/digest、Python/CUDA 與運算結果；驗證：缺一節點、錯版本／路徑、只有 COMPLETED 的 fixtures 都拒絕，helper 不送 job、不呼叫 raw HTTP／sbatch。
- [ ] 2.3 實作驗收後的 exclusive alias publication、同一有效建置的明確冪等結果及 drift 檢查；驗證：未通過前 discovery 不見新 managed 名稱，完成後相同名稱可解析，不搬移 prefix、不覆寫不同 alias，既有 venv／無 pip fixture 仍遵守原靜態契約。

## 3. 英文指南、MCP 入口與封裝

依賴 Lanes 1–2 的 CLI contract。File lane：新增 docs/venv-build-guide.md，整合 onboarding.py、MCP_GUIDE.md、docs/user-guide.md §5、docs/mcp-quickstart.md、docs/mcp-tool-reference.md、deploy/platform-v1/artifact.json、scripts/build-platform-v1-artifact.sh、必要的 guide-version smoke 期待值，以及既有 onboarding/protocol/packaging tests。單一整合者；不覆寫另一 session 的 docs/onboarding.md。

- [ ] 3.1 完成 canonical 英文 guideline 與可貼給 agent 的 request/plan/approval/build/check/smoke/publish 範本；驗證：內容涵蓋 py310/cu128/vNNN、v002、固定實體 prefix、必要輸入、失敗停止、Operator 權限與逐節點核准，現有入口導向相同流程。
- [ ] 3.2 讓既有 get_guide/tool/resource/prompt 提供同一份完整英文建立指引，同步 guide content version；驗證：real SDK protocol tests 三種入口一致，只有 MCP access 也能取得全文，缺檔回報明確錯誤，無 backend/build/job 呼叫。
- [ ] 3.3 明確 allowlist CLI 與單一指南，更新 clean-artifact fixtures 及相依版本期待值；驗證：只用宣告 inputs 重建可載入完整指南／CLI，私有 fixture 不進封裝，重複 build bytes 相同，不修改已核准 1.0.2 產物。

## 4. 整體驗證與另外核准的正式試行

依賴 Lanes 1–3。File lane：TEAM_LOG.md、本 change tasks，以及 scoped operator acceptance 紀錄。原議題 3／4 的測試額度已用完，不當成本 change 的授權。

- [ ] 4.1 執行 focused CI／另核准 MCP 測試與文件 gates；驗證：`PYTHONPATH=.:tests python -m unittest -v test_venv_workflow test_legacy_http test_onboarding test_onboarding_protocol test_onboarding_packaging`、`git diff --check`、`./scripts/validate-wave-workflow.sh`、`openspec validate add-agent-venv-build-workflow --strict` 通過，保存 runner／版本／exact logs；不以本機 training 或 raw HTTP 補測。
- [ ] 4.2 取得正式 pilot 的 builder host、canonical roots、實際執行身份／worker access、request、lock、磁碟／下載影響、節點／資源／timeout、reviewer 與 rollback 核准；驗證：逐項可追查且 paths 已獲准，缺權限／runtime／還原能力就 blocked，不改 UID/GID/ACL、不沿用舊 checksum／維護窗口。
- [ ] 4.3 在核准 host 建立全新測試版本，只經逐次核准 MCP 執行允許節點的最小 smoke，再核准發布；驗證：記錄 canonical prefix、來源／lock／freeze、job/submission／實際節點／運算結果，發布前後 list_venvs 符合契約，v001 或其他 job 未改動，command timeout 不冒充 Slurm allocation TimeLimit。
- [ ] 4.4 交非實作者按指南重跑 agent 請求、失敗停止及發布接受測試，記錄 rollback；驗證：reporter/reviewer 留下實際命令與證據，沒有 active jobs 使用 alias 前不移除它，prefix 不自動刪除，實作者至多 fixed、不自行標 verified，未完成正式 gate 不 archive。
