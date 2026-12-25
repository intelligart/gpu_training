狀態：implementation，17/18；functional fixed，待非實作者驗證。議題 4 與產物發布已部署 1.0.2，job551 原產物實帳號驗收通過。兩個各別核准的 MCP canary 均完成：562 COMPLETED／0:0、563 刻意 FAILED／7:0，原0600 fixture 分別12.421／12.295秒實際可讀，全部角色檢查分別12.626／12.503秒；群組帳號 append／create 被拒、nobody 讀取被拒、checksum／scope 不變。5.2–5.5 完成，5.6 reporter/reviewer 重跑與明確 verified 尚未完成。最終唯讀重查551／562／563均 current published，module／legacy／canary hashes、API/MCP／Slurm/Munge PIDs、受保護NAS邊界不變，queue空、monitors已退出。僅送兩個核准 job 各一次，不沿用額度、不重送／部署／adoption／改UID，不新增 Dashboard 或 venv builder，不自標 verified/archive。主要 writer 為本 session，branch fix/venv-artifact-access；target gpu_training，不修改 DCGM／Slurm／LTX-2 原始碼。

共通 gate：Owner review design 後，先指定 review branch、主要 writer 與 file lane，保留現有 dirty worktree。若發布／認領 GitHub lane issue，先取得明確 WAVE_GH_REPO、驗證登入並顯示 mutation 預覽；本文件不冒充已建立或認領 GitHub issue。以下每個二級標題是一個 lane。

## 1. 議題 4：可信的 venv discovery

File lane：slurm_server.py、mcp_server.py、tests/test_legacy_http.py、tests/test_mcp_submission.py。單一整合 writer；無 live 依賴。

- [x] 1.1 在既有 API 模組集中最低結構檢查，讓 `/venvs` 的可用陣列排除缺 activate、不可執行或斷連結的 python/python3，保留 invalid 原因及 I/O 錯誤；驗證：temporary fixtures 的完整／缺 activate／斷連結／無 pip 案例得到規格結果，不執行任何 fixture executable。
- [x] 1.2 更新 MCP 清單呈現以區分可用、被排除及查詢失敗，並兼容舊 backend 的明確 `exists=false`；驗證：在既有 mocked MCP tests 覆蓋 mixed/empty/error payload，無效名稱不出現在 Available，讀取失敗不變成成功空清單。
- [x] 1.3 保留 worker 啟動驗證及 no-fallback，確認 discovery 不寫入／刪除環境；驗證：經核准 MCP 執行 focused venv/MCP tests，失效 worker interpreter 不執行 user command，合法無 pip fixture 仍可通過最低檢查，保存實際命令、job ID 及 exact log。

## 2. 議題 3：明確 output 登記與相容 contract

依賴 Lane 1；沿用同一整合 writer，不能與 Lane 1 平行改共享檔。
File lane：slurm_server.py、mcp_server.py、artifact_access.py 的登記介面、tests/test_submission_api.py、tests/test_mcp_submission.py、tests/test_submission_repository.py、tests/test_submission_artifacts.py、tests/test_artifact_access.py 的登記 cases。

- [x] 2.1 Additive 加入可選 output_dir、namespace/owner/連結/重疊驗證、登記鎖及 exclusive directory creation，註冊錯誤在 sbatch 前回報；驗證：mocked API 測越界／既有／ancestor-child 重疊與並行同路徑只接受一次，原 MCP 必填 username/venv 及手動 HTTP 相容測試維持。
- [x] 2.2 在 sbatch 前原子持久化 submission log/output 登記，additive migration 及 recovery 保存 output_dir/登記路徑，保留失敗準備的可追溯記錄；驗證：temporary SQLite 舊 rows 保留，模擬 metadata finalize 失敗仍回報真實 job ID 與完整 recovery，無另一 job 路徑混用。
- [x] 2.3 加入預設關閉的 artifact-access gate、output_registered/warning 及 submit/history 存取狀態欄位；驗證：disabled 的 output 登記明確失敗，舊請求不加新必填欄位，未登記 output 不宣稱可讀，發布狀態不覆寫 training status 或 exit code。

## 3. 受控發布器與異常補處理

依賴 Lane 2 的登記 contract。File lane：artifact_access.py、tests/test_artifact_access.py；若需修改 Lane 2 contract，回交同一整合 writer，不自行擴張 API。

- [x] 3.1 實作單次 reconcile/dry-run，以核准 root identity、owner、filesystem 及不跟隨連結的走訪處理群組唯讀；驗證：0600 fixture 發布後可群組讀、不可群組寫，checksum 不變；symlink、regular-file hardlink、錯 owner、替換 root、越界項目不修改外部目標，結果明確失敗而非完整成功。
- [x] 3.2 實作原子狀態、診斷及可重跑補處理，區分 pending/published/error/stale/disabled；驗證：沒有 completion marker 仍能發布，重啟後重讀持久登記，I/O/permission error 可追查，單筆錯誤不阻擋其他登記，超時舊 published 不冒充當前成功。
- [x] 3.3 加入 controller oneshot service/timer 的實際入口及 readiness 診斷，固定單一發布邏輯、非 root、無 sudo，預設 15 秒間隔且不重疊；驗證：以 fixture 確認 repeated passes 冪等且不重送 training，不需 worker release 路徑或 user venv，沒有登記時不掃任意 NAS output。

3.2 復原補強：job 559 先重現本機 st_dev 改變造成拒絕、以及不同 filesystem 重用 device/inode 被誤認的兩個失敗；schema 2 改用穩定 filesystem ID 與 inode，保留當輪 st_dev／owner／nofollow 檢查。Job 561 全部 68 tests 通過，涵蓋模擬重掛載、替換 filesystem、舊／不完整登記拒絕及 adoption 的 filesystem/device/inode 核准釘選；實際 NAS 的新唯讀識別也通過。未執行真正 remount／reboot，不以 fixture 冒充正式環境補處理或帳號權限驗收。

## 4. 封裝、文件與離線整合 gate

依賴 Lanes 1-3。File lane：deploy/platform-v1/artifact.json、deploy/platform-v1/systemd/**、相關 deployment validators、onboarding.py、MCP_GUIDE.md、docs/mcp-quickstart.md、docs/user-guide.md、既有 onboarding/packaging tests 及新增 scoped rollout runbook。文件以遠端較新版本整合，不覆蓋 user-scope、job 551 及 venv 規則。

- [x] 4.1 同步共用指南及 tool/resource/prompt、輸出路徑登記範例、未登記限制、同群組互讀及唯讀邊界；驗證：onboarding content/protocol tests 三種入口一致，明示 caller command/config 需寫同一路徑，不宣稱完整 managed-output、身份隔離或無 output schema。
- [x] 4.2 在新版本 artifact 納入 publisher 模組/service/timer，限制 API/publisher 的 experiments 寫入及 supplementary group，不開放 venv/source write；驗證：clean-artifact imports、packaging tests、deploy config validator 通過，重複 build checksum 一致，不覆寫已安裝 1.0.1。
- [x] 4.3 經核准 MCP 一次跑相關 Python selectors，並執行非 Python gates；驗證命令為 `PYTHONPATH=.:tests python -m unittest test_legacy_http test_mcp_submission test_submission_api test_submission_repository test_submission_artifacts test_artifact_access test_onboarding test_onboarding_protocol test_onboarding_packaging`，保存 job ID/exact log 並檢查錯誤；另跑 `git diff --check`、`./scripts/validate-wave-workflow.sh`、`openspec validate fix-venv-discovery-and-job-artifact-access --strict`。MCP／環境不可用時 blocked，不本機 Python 或 raw HTTP fallback。

## 5. Production migration、job 551 與獨立驗收

依賴 Lane 4。File lane：scoped rollout runbook、核准後的 deployment evidence、ISSUES.md、TEAM_LOG.md 及本 change tasks。群組／NAS 準備、registered-resume、legacy 與兩個各別核准 MCP canary 均完成，5.5 實帳號／60秒／唯讀／outsider／checksum 與失敗補處理通過。保留 job551／562／563 及所有 metadata／備份，不重送／adoption／部署／改 UID 或 Slurm/Munge。5.6 尚待非實作者按 runbook reviewer handoff 重跑並明確驗收；不必另開 chat，但不能由實作者自行 verified。

- [x] 5.1 取得唯讀節點清單核准後完成精確 rollout/rollback 計畫：controller ia-ai-server-5、核准 workers、NAS 掛載/GID/ACL、hank 與使用者成員、service/process 版本、所有待改路徑、attributes 備份及非群組測試身分；驗證：Owner 可逐項確認影響，沒有 active jobs、未識別存取者或無法還原 ACL 時停止，不先修改。
- [x] 5.2 Owner 核准節點／窗口／影響／rollback 後才建立一致 slurm-users GID、加入核准成員並遷移 logs/experiments 的核准父目錄；驗證：mcpdemo 仍無 sudo/docker，直接登入取得正確群組，owner/group/mode/ACL 符合計畫，slurm-runs/source/cache/dataset/venv 均未擴權。
- [x] 5.3 核對既有 job 551 真實 submission/log/output，執行 dry-run，另取核准後 legacy adoption 與指定路徑修復；驗證：mcpdemo 可列目錄及讀取 log/checkpoint，checksum 與備份一致，沒有重跑 training 或遞迴處理其他 user/job。
- [x] 5.4 Owner 核准後在 controller 切換新 API/MCP artifact、安裝啟用 publisher units，再開 artifact-access flag；驗證：process/release、有效群組、ReadWritePaths、health、MCP read-only discovery 與 publisher readiness 通過；不重啟 Slurm/Munge、不刪 spool、不取消既有 job，失敗按計畫回滾。
- [x] 5.5 逐次核准 username/venv/node/GPU/mem/time/command/output/停止條件後，僅經 MCP 送小型成功與非零退出 canary；驗證：最多 100 個 fixture 檔案含 0600 checkpoint，停止寫入後 60 秒內可讀，群組成員實際寫入／新增被拒，非成員讀取被拒，同群組可互讀，記錄 exact logs、狀態與 checksum。
- [ ] 5.6 交非實作者重跑 read-only discovery、job 551 及 canary acceptance，回填原始命令、節點、版本、job IDs 與 evidence；驗證：議題 4 的壞環境不再出現在 Available，議題 3 的直接帳號唯讀及失敗補處理證據齊全。更新 ISSUES/TEAM_LOG，實作者至多標 fixed，僅 reporter/reviewer 標 verified，全部通過後才提出 archive。

驗證紀錄：MCP job 555，submission 20c759b73f4340c9bd50f33474e8c7bd，
ia-ai-server-5／hank／service venv 1.0.0／1 GPU／4G；
`PYTHONPATH=.:tests python -m unittest -v test_legacy_http test_mcp_submission`，
27 tests passed，TEST_EXIT_CODE=0。Exact log：
`/storage/Internal_NAS/logs/hank/20c759b73f4340c9bd50f33474e8c7bd/slurm_555.out`。
測試 source bundle SHA256：
`3b1e77acd77654469d569f3511723267cedfe2d04b51a0e5bcfae3ae4198b808`。
這是候選 source 驗證，不代表已安裝服務已切換或 production 議題已 verified。

整合驗證：MCP job 558，submission 3fca0c16b32043ce8ce09b83393bbcd7，
同一組核准的 ia-ai-server-5／hank／1.0.0 service venv／1 GPU／4G／600s timeout；
Lane 4.3 的九個 selectors 加 `-v` 共 63 tests passed，2.135s，TEST_EXIT_CODE=0。
Exact log：`/storage/Internal_NAS/logs/hank/3fca0c16b32043ce8ce09b83393bbcd7/slurm_558.out`。
完整 code/tests/scripts/deployment source snapshot SHA256：
`9fd77fac0e4d8d07db4dd80e0c53503b8ccb36cf2d488d35ddd05a1b0a728215`。
涵蓋 100 個 0600 fixture、bytes/checksum 不變、60s threshold、拒絕 unsafe inode/ACL、
並行登記、failed preparation、精確 legacy adoption、real SDK 與 clean-package 重複建置。
一般 Linux 使用者／群組外帳號的實際 NAS 存取仍屬未授權的 Lane 5，並未以 mode fixture 代替。

測試歷程：job 556 的 54 tests 有 2 failures（failed preparation 狀態及 SGID fixture
初始 mode 斷言），修正後由 job 558 全部覆蓋。誤送的 job 557 是不帶核准節點／資源設定的
`true` 請求；已送出取消且獲 accepted 回應，exact log 顯示 worker4 在 user command 前因
service venv 不存在而停止。此誤送已告知 Owner，計入 4 次額度，不宣稱為成功測試。
部署 validator exit 0；host netplan 權限及 snapd RestartMode 既有 warnings 保留揭露。
Wave 0 errors/0 warnings、OpenSpec strict、tracked/untracked whitespace 與 shell syntax 通過。

候選 release 1.0.2 已在 session artifact directory 建置兩次，`cmp` 相同且
`sha256sum --check` 通過；tarball SHA256：
`8fef304d1defe2b9677965c70cf2cfa187451b12978c339473e220cadbe707bb`。
可重跑：`ARTIFACT_OUTPUT_DIR=<new-directory> ./scripts/build-platform-v1-artifact.sh`。
此為離線候選產物，沒有覆寫 installed 1.0.1。

唯讀 preflight（2026-12-11）：Owner 核准 controller 與三台候選 workers，僅使用既有受信任 SSH，未 sudo／執行 Python／送 job／改權限或服務。四台 hank UID/GID 分別 1004/1004、1011/1011、1003/1003、1014/1014；NAS owner 1004 在三台 worker 皆映射到非 hank 的既有帳號，不記錄其名稱，不推定實際 Slurm job credentials。API/MCP process 仍為 installed 1.0.1，非候選 1.0.2。Job 551 的 metadata／exact log／saved training_config.yaml 相互對照確認 submission 6609fbf437574848950a0bb0a498c875 與 experiments/mcpdemo/ltx2/20261210-lora5/run；0600 safetensors、log/config/state checksums 與指定路徑 attributes 已記入 docs/artifact-access-rollout.md。這不是 helper adoption dry-run 或實際帳號驗收；5.1 仍未完成，3.2 需補強後才可啟用產物功能。

最新驗證（2026-12-12）：job 559 在原 publisher 上的 18 tests 有預期的 2 failures；
job 560 的 68 tests 有 1 個新測試隔離錯誤，修正後另取核准執行 job 561，
submission 33811fb2da33432896a6e1a2a82ab30d，68 tests passed／2.341s／TEST_EXIT_CODE=0。
Exact log：`/storage/Internal_NAS/logs/hank/33811fb2da33432896a6e1a2a82ab30d/slurm_561.out`。
Source snapshot SHA256：`4921e1da0f87ab55e3482edab85c1e8a026afdfa90a386ec134b255009ebd8dd`。
Job 內只讀開啟實際 logs/experiments descriptor，兩者回報相同預期的 NFS server/port/FSID；
沒有改 live attributes 或真正重掛載。MCP 工具不提供 Slurm TimeLimit 欄位，
600 秒是合併 tests/probe 的 command timeout，不宣稱 Slurm allocation header 已改為 600 秒。
新候選 1.0.2 重複建置相同，packaged runtime modules 與此測試 snapshot 一致，
SHA256 `a84ac78c2462bbbb238c8fbc2470779ecfb9bf6623a763bef3c0d7e7097e4a2d`，
取代前述尚未安裝的 `8fef304d...` 候選；live 仍為 1.0.1。

有限部署前的離線檢查發現 smoke script 仍檢查舊 guide 1.0.0，已改為預期 1.1.0，
並保留顯式 EXPECTED_GUIDE_VERSION 以驗證舊 release。Bash 語法、離線 units、
現行服務以 EXPECTED_GUIDE_VERSION=1.0.0 的完整唯讀 protocol smoke 均通過；
四個 Python runtime modules 與 job 561 snapshot 完全一致，未新增 Python 行為。
最終重複建置候選 SHA256 為 `470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0`；
原核准的 a84ac78c... 並未安裝，新 checksum 及同範圍窗口需再次確認後才部署。

Owner 後續已核准 470ff708... 與相同有限範圍；sudo -A 安全授權未完成，
管理腳本未開始。06:20Z 唯讀確認 current/health 仍為 1.0.1，API/MCP PIDs
6111/6112 及原 drop-ins 未變；1.0.2 release、備份與兩個新 overrides 均不存在。
沒有中斷服務或執行 database migration；待 Owner 指示新的授權方式／窗口，
不自動重試。議題 4 尚未上線，議題 3 未宣稱完成。

Owner 再核准相同有限範圍與安全 sudo 視窗後，第二次 sudo -A 仍未取得密碼，
管理腳本未開始。2026-12-12T15:31Z 唯讀確認仍為 1.0.1／原 PIDs，
新 release／備份／兩個 overrides 均不存在；不自動重試，待手動部署或暫停選擇。
準備腳本另補強 squeue 非零退出時立即停止，不把查詢失敗視為沒有工作；
Bash 語法與離線 systemd parser 通過，核准封裝 checksum 不變，進度維持 12/18。

手動部署與重試準備（2026-12-14）：Owner 執行原交易，05:34:49Z 開始 cutover，
30 秒 stop wrapper 超時，rollback 同樣等待過短而回報 incomplete。MCP journal
05:34:50Z 等待長連線，05:36:20Z 舊版重新啟動，符合有效 systemd stop budget 90 秒。
後續 health／實際 cwd／完整 MCP protocol 唯讀驗證通過，API PID 6111 未重啟、
MCP PID 2852802、current 都是 1.0.1；Slurm/Munge PIDs 未變，無待處理 systemd jobs。
1.0.2 已解壓但 inactive，原 root-only 備份存在、兩個新 overrides 不存在，
未執行候選 API startup/database migration，不能重跑會撞既有 targets 的原指令。

Owner 另核准同一 470ff708... 產物的 Server5-only 修正交易，執行起最多 15 分鐘，
預計 MCP 中斷 90–120 秒。依序停止、105 秒各別等待及實際狀態判斷、
預留 rollback 時間、不重停未變動的 API、完整驗證既有 release 後重用，
新增 exclusive retry1 備份且保留原備份；feature=0，不送 job、不動身份／NAS 權限／Slurm/Munge。
修正版 7 個離線 fixture cases 及 --check-only 通過，後者逐一核對 17 個 archive files、
owner/type、live inputs、health/Dashboard／舊 MCP protocol。重試尚未執行，仍為 12/18。

有限部署完成（2026-12-14）：Owner 於 06:49:15Z 執行修正交易，94 秒後回報
DEPLOYMENT_READY／warnings=0／available=3／excluded=1／history identities preserved。
獨立唯讀確認 current 及實際 API/MCP cwd 為 1.0.2，PIDs 2933149/2933269、
Python 3.10、health ok、四個 modules hash 均吻合核准封裝；Slurm/Munge PIDs 未變。
以全新 server-side MCP session 呼叫 onboarding、list_venvs、cluster_info、
job_history 通過，未送 job。清單保留 comfyui/ltx2/yujong，排除缺 bin/activate 的
my-project-py310-cu128-v001，不據此推論 worker/package/CUDA 相容。

本 editor MCP connector 曾在部署中斷時初始化失敗；Owner 停止再啟動目前 Copilot
session 的連線後，07:08Z 本對話 get_onboarding_guide／list_venvs／cluster_info／
job_history(limit=5)／list_jobs(username="") 全通過，可重跑相同唯讀工具確認。
未改 endpoint/config，API/MCP 及 Slurm/Munge PIDs 未變，未送新 job。
Client 連線恢復不代表 training acceptance。API process feature=0、
ReadWritePaths 未擴至 experiments/venvs，publisher service/timer not-found/inactive，
沒有群組／NAS 權限遷移或 job 551 修復。5.4 含完整 publisher/flag gate，保持未勾選，
總進度 12/18；保留原備份及 retry1 備份，不重跑交易、不自行 verified/archive。
可重跑唯讀命令見 docs/artifact-access-rollout.md 最新 deployment evidence。

議題 3 第一階段授權（2026-12-14）：Owner 提供並核准 hank、mcpdemo、jeff、ken、
lemono、ryan、wolfy、yptsai、ian.lin、jin、kimbo、victoria、wolfyt、yujong。
Server5 全部存在；Server4/6 缺 mcpdemo/jeff/victoria，5090 缺 mcpdemo/jeff，
不建立缺少帳號。四台 group22000/slurm-users 都未配置，job 551 四個 checksum 不變。
Owner 另確認手動工作可承受上述基底權限收斂，只核准 Operator-manual preparation，
沒有授權本階段啟用 publisher、重啟服務、adoption apply 或新 job。
Session 的 issue3-prepare-access.sh 已通過 Bash syntax、7 個 guard cases 及四台
--check-only；待 Operator 執行後保存 root-only backup、真實 NAS roundtrip 與 dry-run
identities，才能進入後續核准及帳號驗收。5.1–5.6 均未冒稱完成，仍為 12/18。

議題 3 第一階段完成：Owner 回傳 PREPARATION_READY（四台、兩個基底）及
NAS_ATTRIBUTE_ROUNDTRIP_PASSED=1；備份為
/opt/gpu-platform/backups/issue3-artifact-access-20261214，不得重跑準備腳本。
17:37Z 唯讀確認精確群組名單、基底 group22000／2750、原 inodes／四個 checksum，
API/MCP 與 Slurm/Munge PIDs、flag0、NAS root/runs/cache/venv 權限未變。
Worker fresh SSH 取得 group22000；Server5 NSS 顯示 mcpdemo 1013/22000、
wolfyt 10000/22000、nobody65534。Server5 self-SSH 被拒，沒有修改 auth；
不把 NSS 當成 fresh mcpdemo 權限驗收。Dry-run 釘選
nfs:v4:c0a833b2:801:ed6bc2de74d3c96b:0／device91，
log inode1267613767、output inode942911552；adoption apply 仍未執行。
第二階段完整節點／路徑／15 分鐘窗口／帳號／回滾提案見 runbook，待 Owner 核准。
5.1 的 outsider／最終窗口與 5.2 的實帳號／其餘父目錄 gate 尚未完整通過，
不因第一階段成功提前勾選，維持 12/18，沒有新 job 或 fixed/verified 宣告。

第二階段 session-only issue3-activate-access.sh 已完成，Bash syntax、10 個離線
guard/rollback cases、四台精確群組／7-entry legacy tree／所有 hashes 與公開唯讀
--check-only 通過。離線 unit 組合器補上既有 base file 缺少的結尾換行，並拒絕候選
config 的任何非預期診斷；只剩既有 host netplan/snapd warnings，未改 live units。
Root-only 備份內容及 fresh-group Python helper checks 仍須 Operator 先驗證。
Helper SHA256 為 f9300ca430f4cdb6635af2eab7c657bdf9284a9d552cf293edc3b60c8b98294a；
尚未取得第二階段核准或執行，flag0／publisher absent／job551 未 adoption，維持 12/18。

第二階段執行與回滾（2026-12-15）：Owner 核准完整 Server5-only 窗口及
mcpdemo／wolfyt／nobody 帳號驗收，手動交易於 21:11:13Z 開始。Job551 adoption
完成、publisher 首輪成功，兩個一般群組帳號實際列目錄／讀取四個檔案，hashes 相同；
nobody 確實無法讀取，但我們錯將 GNU `/usr/bin/head:` 診斷要求為 `head:`，造成
不必要回滾。Rollback 在應用 readiness 前驗 PID/exe，又誤報 incomplete。
21:17Z 唯讀確認復原已穩定：API/MCP1365592/1365602、1.0.2／flag0、
publisher 與新配置 absent，原 legacy group27／0600 checkpoint／四個 hashes、
Slurm/Munge 與受保護 NAS 路徑不變；保留 group22000／兩個基底及既有登記。
本對話 MCP list_venvs／list_jobs／job_history 仍可用，queue 空。

修正版 shared helper SHA256：
6e1892bebfee66e5d13bd48c56cde546be7ac64c3479045ade668d3898a5ce97，
含真實 GNU head 權限拒絕與 readiness-before-PID regression 的 12 案通過。
新 session-only issue3-activate-access-retry.sh SHA256：
6c109c3a6660fc48e942a6571dd6f5e5fe0843e291008805f51a01eee634b72f；
另 4 案涵蓋既有 root／history mapping 不符拒絕、不再 adoption／submit 與
--check-only 不進入 mutation。重跑：
`bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access-tests.sh && bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-retry-tests.sh`。
新 helper 同 SHA470ff708... 參數的 --check-only 通過四台 roster、hashes、
restored inventory、唯一 schema2/ready manifest／public history 及 offline units；
protected 原 adoption-result 與 fresh-group Python helper checks 留給 Operator。
新備份使用原 activation-20261214-retry1，不覆蓋舊備份、不還原 DB 或刪除 metadata。
Owner 已另核准新的 15 分鐘手動窗口，尚待執行／回傳結果；canaries 另行逐次核准。
5.1 完成、13/18；
其餘正式啟用及獨立驗收未完成，不宣稱 fixed／verified。

Registered-resume 實際成功：Owner 回傳 2026-12-15T22:26:27Z 開始、
97 秒後 ARTIFACT_ACCESS_READY，feature1／job551／adoption_repeated0、
transaction_warnings1（MCP 實際停止已證明），備份 activation-20261214-retry1。
Fresh mcpdemo／wolfyt 的四個原檔案實讀／hash 與 nobody 兩個實際拒絕通過。
12/15 及 12/17 獨立確認 API/MCP1469509/1469525／1.0.2／Python3.10／
group22000、publisher timer active／最新 oneshot success、job551 current published。
原 module／legacy hashes、11 個路徑 attributes、Slurm/Munge2025483/1938/1208
與 NAS root/runs/cache/venv 未變。可重跑 MCP list_jobs／gpu_status／cluster_info、
systemctl show，以及 pinned session helper 的 verify_baselines／legacy_inventory published／
verify_history_row published（source 函式，不執行 deployment main）。
5.3／5.4 完成，15/18；5.2 direct-login 由新 probe 另驗，不自行 verified。

第一個成功 canary（2026-12-17）已精確核准，尚未送出：audit mcpdemo、
ia-ai-server-5、/opt/gpu-platform/venvs/1.0.0、1GPU／4CPU／4G、
command timeout45 秒＋5 秒終止寬限，不宣稱 Slurm allocation TimeLimit。
Output 為 experiments/mcpdemo/issue3-canary-20261217-01-success，
只寫一個極小 private checkpoint，不執行模型／CUDA／套件安裝。
Owner 選 approve_secure_probe，允許先以 sudo-A 啟動 bounded fresh-account monitor，
實際 file operations 用 mcpdemo／wolfyt／nobody，不是 root；ready 後才經 MCP 送一次。
精確 command／停止與回復見 runbook §5；排隊超120秒或 command 超50秒只取消本次新 ID，
失敗保留 evidence、不重送、不碰原551／服務／群組／其他工作。Exit7 尚未核准。
Session-only issue3-canary-accounts.sh SHA45554f26eb81ddce707dda20fb97bd7eb969285d0577c85d3581baa22ed585cb，
4 個 offline regressions 通過，含60s精確邊界／超1ns拒絕、真實非特權 append denial；
重跑 `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-canary-probe-tests.sh`。

成功 canary 實際完成：secure sudo 沒有取得密碼，未啟動 monitor／job、不自動重試。
Owner 在既有終端機手動啟動同一 pinned probe，fresh credentials／mcpdemo login
通過並 ready；agent 唯讀核對 root monitor PID1699703、age36s 與新 output 不存在，
才透過 MCP 送唯一 job562／submission65fc587d005f4c5bb5f93cc988f10f5f。
Exact log：/storage/Internal_NAS/logs/mcpdemo/65fc587d005f4c5bb5f93cc988f10f5f/slurm_562.out。
MCP log 的 PRIVATE_MODE600、checksum／expected exit0 與 scontrol COMPLETED／0:0、
Server5／1GPU／4CPU／4G／Restarts0 相符。實際 allocation TimeLimit08:00:00，
不以45秒command timeout冒充已變更 allocation。
Owner 回傳 CANARY_ACCOUNT_ACCEPTANCE_PASSED：首次實讀12.421秒、
mcpdemo12.493秒／wolfyt12.550秒、final12.626秒，均從寫入前timestamp保守計算；
兩帳號 append／create 被拒、nobody log／checkpoint 被拒、scope／屬性／bytes 不變。
Checkpoint SHA256：86850decb66a94d2ad6841747ffffdc2c1892c2d466465cfe161dd2ef2ec83aa。
2026-12-18T02:43:28Z 獨立唯讀重查 hash／current published／空 queue／Server5 compute，
新 exit7 output 尚不存在，第二個 job 沒有核准或送出。
可重跑 MCP get_logs(job_id="562")、list_jobs、exact checkpoint sha256sum、
`scontrol show job -o 562`（controller仍保留時）。不得重送或對已保留 output 重跑 create-only
monitor；5.2 完成／16/18，5.5／5.6 仍未完成，不自標 verified。

下一個 exit7 canary 已列入 runbook 的待核准計畫，不沿用 job562 授權：
audit mcpdemo／Server5／service venv1.0.0／1GPU／4CPU／4G、
45秒command timeout＋5秒寬限，新 output
experiments/mcpdemo/issue3-canary-20261217-01-exit7；只產生 private fixture 後 exit7，
不建立 completion-marker file／EXIT trap，不執行模型／CUDA／套件安裝。
Owner 另核准並在既有終端機啟動 pinned monitor exit7、ready／PID 確認後，
才經 MCP 送一次；排隊超120秒或 command超50秒只取消該新 ID。
驗收須保留 FAILED／7:0 與 published 的獨立意義、同一實帳號60秒／唯讀／checksum 證據。
失敗不重送、不刪資料、不動原551／562／服務／群組或其他工作；目前尚未核准或送出。

第二個 exit7 已另行核准並完成：Owner 選 approve_exit7_manual_ready、回傳完整
fresh credentials／ready，agent 核對 pinned SHA／root monitor2183240 age24s、
新output不存在／空queue／Server5 compute後，只經MCP送一次 job563，
submissionaa9900528c0e497fba3e8a61f0cf569b。Exact log：
/storage/Internal_NAS/logs/mcpdemo/aa9900528c0e497fba3e8a61f0cf569b/slurm_563.out。
MCP log 的 PRIVATE_MODE600／expected exit7／SHA
1877d19a786c26dd4ecba50efe26773b80a8bf61e0d09ec4b906f45247669077，
與 scontrol FAILED／NonZeroExitCode／7:0、Restarts0／核准node/resources相符。
Owner 回傳 CANARY_ACCOUNT_ACCEPTANCE_PASSED：首次實讀12.295秒、
mcpdemo log/checkpoint12.372秒、wolfyt12.428秒、final12.503秒；
兩帳號 append／create 真正被拒、nobody log／checkpoint 真正被拒，hash／mode／scope不變，
不靠 completion-marker file／EXIT trap 或重送job。

Owner 貼出的前段另有一次手動執行 job-content command，因MCP尚未建立output，
在第一個redirection得到ENOENT、set-e即停止，沒有建立fixture；此錯誤不是MCP驗收，
不應重試。已將runbook的歷史job內容標為不可直接貼入terminal，只用MCP提交。
2026-12-18T05:21:32Z 最終唯讀重查551／562／563均 current published（約9秒前），
兩個canary／原4個legacy／modules hashes、原API/MCP／Slurm/Munge PIDs、
NAS受保護路徑不變；MCP queue空／壞venv仍排除、兩個monitors均已退出。
5.5完成、17/18；ISSUES只加既有change cross-reference，不創造本地#3/#4或GitHub編號。
5.6 reviewer handoff 已寫入runbook，含legacy唯讀驗證mode及pinned函式重查既有fixtures，
不重送／不重跑create-only monitor、不以舊fixture假裝重測當時60秒。
獨立reporter/reviewer尚未完成或明確標verified，因此5.6仍未勾選、不archive。
