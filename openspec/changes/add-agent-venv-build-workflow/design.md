## Context

動機見 [proposal.md](proposal.md)。目前有以下約束：

- `slurm_server.py` 的 discovery 只列舉 `/storage/Internal_NAS/venvs` 的第一層，並靜態檢查 activate/python/python3；不執行環境，也不驗證套件或 CUDA。
- 現有指南要求最終 NAS 路徑建立、預設 Python 3.10、版本化依賴及逐節點 smoke，但沒有可重跑 builder。HTTP `/venvs/create` 不是受支援入口，engineer MCP 沒有建立工具。
- venv 的 activation、entrypoint 與 interpreter 資訊可能含絕對路徑。因此「臨時目錄建立後 rename 成正式名稱」不成立。
- `onboarding.py` 是現有 tool/resource/prompt 的共同內容入口。Release builder 使用明確 allowlist，clean packaging test 會從宣告 inputs 重建。
- 既有議題 3／4 change 有尚未提交的共同檔案，production 仍是 1.0.1；跨節點 UID/GID 也未修復。不得從 username label 推定實際執行身份或 NAS 權限。

## Goals / Non-Goals

**Goals:**

- 使用一個標準 CLI 與一份英文指南，讓獲准的 agent 提出計畫、建立全新版本並提供可追查驗收結果。
- 建立中、失敗、僅有 CPU 檢查的環境不進入 managed 發布名稱；原本已核准的 legacy 環境繼續使用。
- 讓來源／依賴／Python／節點證據與同一個建置綁定，並處理重複名稱、並行建立與部分失敗。

**Non-Goals:**

- 指令列的確認旗標、approval reference、username 不是 backend authentication 或安全隔離。
- 不授予一般 agent 通用 shell／sudo；不新增 API/MCP 建立工具，也不把套件安裝放進 API service。
- 不保證所有節點相容、不遷移 interpreter、不處理舊環境 GC，也不替本 change 核准正式建置或 jobs。

## Decisions

### 1. 單一獨立 CLI，執行與核准分離

新增標準函式庫實作的 `venv_workflow.py`，提供 `plan`、`build`、`check`、`publish`。
它不 import 會啟動服務或修改資料庫的 server module，不加入第三方 dependencies。

- `plan` 只讀取及驗證 request、來源與既有檔案，輸出正規化計畫及 digest；不下載、安裝、建立目錄、執行環境 Python 或送 job。
- `build`／`check`／`publish` 需明確執行旗標、相符的核准 plan digest 與 approval reference。輸入改變就重新 plan，不沿用舊確認。
- 執行者必須已具有 Operator 核准的 host/path 權限。腳本不自行 sudo、不更改 UID/GID/ACL、不安裝系統 Python。
- GPU smoke 由 agent 在另外取得資源核准後呼叫既有 Slurm MCP，CLI 不呼叫 sbatch、raw HTTP submission 或本機 training。

選擇 CLI 而非新增 MCP tool，可先提供可重跑機制而不擴大服務寫入範圍及授權模型。

### 2. 結構化請求與來源固定

第一版 request 使用 JSON，包含 project、確認過的 username audit label、版本、Python 路徑／預期版本、
CUDA compatibility tag、repo URL/full commit、lock 相對路徑、必要 imports 與允許節點。
Host、build/publish roots 與資源影響由 Operator 確認，不由 request 任意擴大。

Builder 使用 Operator 準備好的指定 commit checkout；檢查 commit 及 lock 內容，不自行實作另一套 Git fetch/cache。
第一版接受 repository 內可直接交給 pip 的固定版本 dependency lock；只有浮動需求、未固定的轉遞依賴、
非支援格式或不足的來源資訊時明確拒絕，要求先產生並提交 lock，不暗中改用最新套件。
保存 lock SHA256；含 hashes 的 lock 使用 pip hash 驗證。Freeze 是實際安裝快照，不冒充有 hashes 的重現保證。

預設 `/usr/bin/python3.10`，名稱由輸入衍生為 `<project>-py310-cu128-v001`。
其他版本只能使用 Operator 已提供、所有允許 worker 都能使用的同一路徑 runtime。
拒絕路徑穿越、不安全名稱、憑證內嵌 URL、來源／lock 不符及缺少必要輸入。

### 3. 固定實體 prefix，加上發布 alias

採用以下 layout；父目錄須先經另外核准與準備，builder 不自動建立 NAS 基礎設施：

| 用途 | 預設路徑 |
|---|---|
| 最終實體 prefix（workspace 切換後） | `/storage/Internal_NAS/slurm_workspace/_system/venv-builds/<name>` |
| 發布 alias（workspace 切換後） | `/storage/Internal_NAS/slurm_workspace/shared/venvs/<name>` |
| 建置／驗收紀錄 | 該 prefix 下的專用 metadata 檔案，不覆寫套件檔案 |

從一開始就在最終實體 prefix 執行 venv 建立與安裝，永不 rename/copy prefix。
全部驗收通過、紀錄持久化後，才以 exclusive symlink creation 發布 alias；alias 指向同一固定 prefix。
Discovery 已支援可解析的 directory symlink，因此不需修改 `slurm_server.py` 或其 API 契約。

不採用臨時目錄 rename，因其破壞 venv 路徑；不採用在 discovery root 直接建立加 marker，
因其需要改動目前 issue 4 的 discovery 判斷及 legacy 相容政策。
實體 prefix 雖位於 discovery root 外，仍是最終且不可搬移的 NAS 路徑。

### 4. 版本、並行與失敗保留

先以 exclusive 建立 prefix 取得名稱，再進行安裝；相同名稱的另一建立者立即失敗，
不同版本使用各自 prefix／lock，不共用可變 venv。
已存在 prefix、alias、失敗 reservation 或未知 symlink 不覆寫、不刪除，也不自動重用。
依賴變更建立 `v002`，不在已發布 `v001` pip install/upgrade。

紀錄至少區分 building、built、validated、failed；發布結果另外確認 alias 是否存在且指向該 validated prefix。
寫入狀態使用 atomic replace 及同步，所有非零退出、I/O、pip/import 失敗均留下可追查錯誤，
不能輸出成功或發布 alias。不可攔截的中斷可能留下 building，但仍沒有 alias，不當作 validated。

相同 prefix／digest 的有效 alias 可明確回報 already-published；不同目標或不符驗收的既有名稱是錯誤。
發布前再核對輸入、結構與安裝快照，避免用舊證據認可已改動的建置。
這是 workflow 的不可變約束，不宣稱 shared-hank 下有強制唯讀或防竄改隔離。

### 5. 建置檢查與逐節點核准是兩個關卡

所有安裝與檢查使用指定 prefix 的 `bin/python`，不使用含糊的裸 pip 或系統 Python fallback。
Builder 保存實際 Python 版本、`readlink`/`pyvenv.cfg` 資訊、lock digest、pip check、
必要 imports、resolved freeze、時間、狀態與錯誤；不得將 index credentials 寫入紀錄。
Pip 是 builder 的能力需求，不更改 legacy discovery 可接受沒有 pip 的環境之契約。

允許節點每台都需另外核准的 MCP smoke 證據：真實 job/submission ID、實際節點、相同 prefix／建置 digest、
Python 與 CUDA/PyTorch 版本及最小 GPU 運算結果。只有 Slurm COMPLETED 或「GPU 可見」不足以通過。
缺少、失敗、對錯建置／節點的證據都不能發布；只驗證 Server5 不推論其他 workers。
CLI 檢查證據完整性與一致性，最後由 Operator 核准；它不把自行提供的 evidence 當成可信身分認證。

現有 MCP 只接受 1–7 GPU，沒有 Slurm TimeLimit 欄位。不得假稱支援 gpu=0；
若以 command timeout 限制 smoke，需區別它與 allocation TimeLimit，並另取得資源授權。

### 6. 指南的單一來源與乾淨封裝

新增英文 `docs/venv-build-guide.md`，包含兩種角色、必要輸入、唯讀計畫、建立與發布流程、
失敗停止條件、v002 升版及可貼給 agent 的範本。
既有 `get_guide()` 組合 onboarding 內容與此 canonical guide，使 tool/resource/prompt 都能取得全文，
不要求只有 MCP access 的 client 自行讀取 server filesystem 或 clone 私有 repo。
讀取缺檔或內容失敗明確報錯，不降級回不完整的成功指南。

Release allowlist 明確加入 CLI 與該指南，禁止把整個 docs/scripts 目錄打包；
更新 clean artifact fixtures、內容一致性與 reproducible build 驗證。
Guide 與 artifact 各自版本化，整合 lane 同步版本期待值及 smoke，不沿用現有候選 SHA 的部署授權。

## Risks / Trade-offs

- [NAS 新 root／UID 權限不符] → 正式建置前確認 builder 與所有允許 worker 的存取；無權限就停止，不自動改 ACL 或帳號。
- [套件安裝可能執行第三方程式並大量下載] → 只允許核准來源、固定 lock、核准主機／磁碟與網路影響；不宣稱隔離執行。
- [依賴固定不等於 byte-for-byte 重現] → 保存來源、hashes 與實際 freeze，明示沒有完整 hashes 時的保證界線。
- [驗收後其他同權限程序仍可修改] → 版本不原地修改、發布前重新檢查；真正權限隔離另案處理。
- [失敗 prefix 留存耗空間] → 回報精確路徑及狀態；由 Operator 另行核准清理，不做自動遞迴刪除。
- [共同 onboarding／packaging 檔案撞 lane] → 新 helper/tests 先獨立實作，共同入口由單一整合者在 issue 3／4 lane 排序後更新。

## Migration Plan

1. Owner review 此設計，核准後另啟 apply；本輪只產生規劃。
2. 先完成 isolated CLI/fixture tests，再整合指南與 packaging，不變更舊環境或現有 discovery。
3. 執行 focused tests、Wave/OpenSpec gates、乾淨封裝與 repeat-build 比對；不沿用已消耗的 MCP 測試額度。
4. 另外核准 builder host、root/權限、磁碟／下載影響、request、逐節點 smoke 資源、維護／回滾及 reviewer。
5. 新 release 若需更新 API/MCP 的指南，使用新的 checksum／備份與獨立窗口；不啟用議題 3、不重啟 Slurm/Munge。
6. 用全新測試版本驗收，再由 reporter/reviewer 標 verified。未批准的節點不列為支援範圍。

回滾時停止推薦新版本，讓後續 jobs 改選舊的已核准名稱；不改動既有 job 或 prefix。
只有確認沒有 active jobs 使用該 alias、且 alias 仍指向本次 prefix 後，Operator 才能另行核准移除該 alias；
無法確認時保留。失敗或已發布 prefix 不在此流程自動刪除。
