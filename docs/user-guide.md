# GPU Platform v1 使用指南

本指南描述工程師如何把自己的測試、training code、dataset 與 Python environment 接到目前已上線的 GPU Platform v1。

第一次連線先看 [三分鐘只讀 quick start](mcp-quickstart.md)；
需要參數、輸出與副作用時看 [MCP 工具參考](mcp-tool-reference.md)。
平台／guide／協定／SDK 版本分別見 [MCP 指南](../MCP_GUIDE.md#版本與相容性)。

已會 training、只要遷移執行方式：從 [Training 使用者包](training-user-pack/README.md) 開始。
先填自己的原始 command/venv，完成一次經核准的短跑，不需要先學 Slurm 維運。

## 1. 標準 flow

For multiple jobs sharing one input, see [Learning rate sweeps](training-user-pack/learning-rate-sweep.md).

```text
Git commit + approved venv + versioned dataset
  -> MCP submit_job
  -> submission ID + Slurm job ID
  -> immutable source commit
  -> Slurm GPU allocation
  -> exact log + NAS experiment output
```

四種資料各有固定位置：

| 內容 | 權威位置 | 原則 |
|---|---|---|
| Code、config、tests、dependency lock | Git repository | Job 前 commit/push；提交完整 commit SHA |
| Dataset、base checkpoint | `/storage/Internal_NAS/` | 不放 Git；使用 versioned path 與 checksum |
| Shared venv | `/storage/Internal_NAS/slurm_workspace/shared/venvs/<name>/` | Operator 建立、版本化，核准後不原地修改 |
| Output、checkpoint | `/storage/Internal_NAS/slurm_workspace/users/<username>/experiments/<project>/<run-id>` | [Migration guide](workspace-migration.md) |

AI-assisted training 只使用內部 MCP `http://192.168.51.48:8766/mcp`，
須有核准 VPN／內網 access；`8766` 是 MCP，`8765` 是 API，不可混用。
完整 Dashboard/API 的 VPN URL 由 Operator 提供給受信任使用者；AI client 不得將 raw API 設成 fallback action。

人類手動 curl 不是 AI fallback。已部署的 1.0.1 恢復舊 HTTP payload 與
Operator per-node default venv；詳見 [手動 HTTP 相容入口](manual-http-submission.md)。
MCP 的 username／venv 必填規則不變。Hank 已在 server6 用固定 Git source 加 NAS YAML
完成 LTX-2.5 五步短跑，詳見 [training 交接紀錄](mcp-training-handoff-2026-10-20.md)。
這不驗證手動 curl submission、歷史 default venv、所有 workers 或新帳號隔離；這些仍需分別驗收。

## 2. 第一次 onboarding

管理員提供下列資訊：

- 已確認的 `username`
- 可用 shared `venv` 名稱
- 可讀取的 Git repository
- 可讀取的 dataset/checkpoint path
- 允許的 GPU 數量、memory 與 node policy

Claude Code 原生支援 remote HTTP MCP，不需要 Node.js／npx。
建議每人每台機器加一次 user scope，所有目錄都能用、不需 `.mcp.json` 核准，加完重開 session：

```bash
claude mcp add --scope user --transport http slurm-gpu-cluster http://192.168.51.48:8766/mcp
```

權限放 `~/.claude/settings.json`，細節見 [quick start](mcp-quickstart.md#claude-code)。
只想在單一目錄啟用時，改用 project scope：在工作目錄建立
`.mcp.json`（或用 `claude mcp add -s project --transport http slurm-gpu-cluster http://192.168.51.48:8766/mcp`）：

```json
{
  "mcpServers": {
    "slurm-gpu-cluster": {
      "type": "http",
      "url": "http://192.168.51.48:8766/mcp"
    }
  }
}
```

`.mcp.json` 只放 `type` 與 `url`，不要加 `"tools": [...]` 等其他 client 欄位，
否則 Claude Code 會整個略過該 server。工具限制改用 `.claude/settings.local.json`
的 permissions（只讀、監控工具與 `submit_job` 放 `allow`；`cancel_job` 不放 allow 也不放
deny，每次執行前由本人確認）。`username` 只是自填稽核標籤，一律填自己的；`cancel_job`
不檢查擁有者，只取消自己的 job。project-scope server
第一次要在該目錄執行 `claude` 走信任／核准對話框，之後 `claude mcp list` 應顯示
`✔ Connected`；不要手改 `~/.claude.json` 去繞過核准。詳見
[三分鐘只讀快速開始](mcp-quickstart.md#claude-code)。

若團隊政策要求走 local bridge profile，可改用 `mcp-remote`（需要 Node.js／npx，
首次會下載 package）：

```json
{
  "mcpServers": {
    "slurm-gpu-cluster": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "http://192.168.51.48:8766/mcp", "--allow-http"]
    }
  }
}
```

以上使用團隊核准的內部 MCP URL；只連線 client，不需安裝 MCP server。
個人設定與 credentials 不提交到 Git，公開發佈文件前另做去識別。
明文 HTTP 與 `--allow-http` 僅適用核准 VPN/private LAN；HTTPS profile 移除該旗標。
From 1.0.1 onward, call `get_onboarding_guide` or read
`slurm://guides/onboarding` resource / `slurm_onboarding` prompt；三者內容相同且不提交 job。
只支援 tools 的 client 不需要 resources/prompts。
此 endpoint 只允許受信任的 private LAN。設定完成後先執行 read-only 驗證：

```text
請用 Slurm MCP 列出 cluster 狀態、GPU 狀態與可用 venv，不要提交 job。
```

預期使用 `cluster_info`、`gpu_status`、`list_venvs`，不應呼叫 raw HTTP API。1.0.1 已修正 nested GPU payload 的 formatting；若仍沒有 device rows，請 Operator 比對 backend telemetry，在確認實際 device occupancy 前不要提交 GPU job。

## 3. Training repository

提交前提供 username/program repo/ref/command、dataset（或明確「不需要」）、venv、
GPU/memory、output/checkpoint/cache 摘要，取得本次明確確認後才呼叫既有 `submit_job`。
Dataset remains a command/config convention. Candidate 1.0.3 adds optional `output_dir`;
there is still no worker path/GPU preflight. Check the deployed version before
submitting: 1.0.2 uses the legacy layout; 1.0.3 rejects legacy output registrations.
指南確認不是 backend authorization；實際 jobs 以 shared `hank` 執行，username 僅供稽核。
沒有強制 dataset/venv 唯讀、sandbox 或跨使用者權限隔離；獨立 output 是使用規範。
Slurm IDLE 不代表無手動 GPU processes。Bubblewrap、強制 writable paths 與 preflight 另案實作。
狀態使用 `list_jobs`/`job_history`；目前沒有 `job_status`，queue 消失不能證明 terminal state。

建議專案結構：

```text
my-training/
├── README.md
├── requirements.lock
├── configs/
│   ├── smoke.yaml
│   └── train.yaml
├── tests/
│   ├── smoke_gpu.py
│   └── smoke_distributed.py
├── train.py
└── evaluate.py
```

Code、config 和 dependency lock 放 Git；dataset、model weights 與 output 不放 Git。提交前：

```bash
git add -A
git commit -m "Add training experiment"
git push origin HEAD
git rev-parse HEAD
```

把最後一行的 40 字元 commit SHA 當成 MCP `branch` 參數。不要提交未 push 的 branch 或未 commit 的 working tree；job 只會看到 remote 可取得的 commit。

## 4. Dataset 與 output

建議 NAS layout：

```text
/storage/Internal_NAS/slurm_workspace/shared/datasets/<project>/<dataset>/<version>/
/storage/Internal_NAS/slurm_workspace/shared/models/<project>/<model>/<version>/
/storage/Internal_NAS/slurm_workspace/users/<username>/experiments/<project>/<run-id>
```

每個 dataset version 建議包含：

```text
dataset-v001/
├── manifest.json
├── SHA256SUMS
├── train/
└── validation/
```

`manifest.json` 至少記錄 dataset 名稱、版本、建立日期、來源、license、sample count 與 preprocessing version。Job 開始前由 test code 檢查必要檔案可讀；training 不應修改 dataset 或 base checkpoint。

Do not write output into immutable source. When candidate 1.0.3 artifact access is enabled,
choose a new run-id before submission and use the exact same path in both places:

```json
{
  "command": "python -u train.py --output /storage/Internal_NAS/slurm_workspace/users/alice/experiments/my-training/run-001",
  "username": "alice",
  "venv": "<approved-venv>",
  "repo_url": "<approved-repository>",
  "branch": "<pushed-full-commit-sha>",
  "output_dir": "/storage/Internal_NAS/slurm_workspace/users/alice/experiments/my-training/run-001"
}
```

This is an illustrative MCP argument object, not authorization to run it. The API creates
the dedicated output root; do not pre-create it. Existing directories, namespace roots,
traversal, symlink components and overlapping reservations fail before sbatch.
The platform does not rewrite commands/config or automatically allocate a job-ID output.
Without `output_dir`, old requests remain accepted with `output_registered=false` and
an explicit warning; writing to an unregistered path has no artifact-access guarantee.

After publication, ordinary `slurm-users` accounts can read registered logs/output,
including 0600 checkpoints, but cannot create/write/delete files there. Group members
can read each other's artifacts. This does not isolate shared-hank training commands.
Only registered roots and necessary ancestors are published, not source/datasets/venvs.
`artifact_access.state` is pending/published/error/stale/disabled; UTC Unix timestamps
describe permission checks, not training completion. The healthy <=100-file acceptance
target is 60 seconds after writes stop. Rollout and job 551 adoption remain separately
gated; see [the Operator runbook](artifact-access-rollout.md).

Legacy, unregistered output example using the runtime job ID (no read-access guarantee):

```bash
output=/storage/Internal_NAS/slurm_workspace/users/hank/experiments/my-training/$SLURM_JOB_ID && \
mkdir -p "$output" && \
python -u train.py \
  --config configs/train.yaml \
  --data /storage/Internal_NAS/slurm_workspace/shared/datasets/my-training/images/v001 \
  --output "$output"
```

Platform log 另存於 `/storage/Internal_NAS/slurm_workspace/users/<username>/logs/<submission-id>/`，使用 `get_logs(job_id)` 查詢，不用 wildcard 猜檔名。

## 5. 建立 shared venv

目前 v1 的 engineer MCP 只有 `list_venvs`，沒有 `create_venv`。建立或更新 shared venv 是 Operator workflow，不應讓每位 engineer 直接修改共同環境。

**目前規範：**

| 項目 | 規則 |
|---|---|
| Python | Use the approved interpreter available at the same path on all target nodes. |
| 位置 | Build in `slurm_workspace/_system/venv-builds/<name>`; publish a link in `shared/venvs` only after acceptance. |
| 命名 | `<project>-py310-<cuda>-v<NNN>`，例如 `my-training-py310-cu128-v001` |
| 依賴 | 由 repo 內的 lock 檔安裝，可重建 |
| 更新 | 已核准的 venv 不原地 upgrade；依賴改變就建 `v002` |
| 核准 | 每個允許節點各跑一次 smoke job 通過後才給使用者 |

**不要直接複製既有 venv 到新名稱或新路徑。** Venv 內寫死兩種路徑：`bin/python` 指向建立時的
直譯器，`bin/activate` 的 `VIRTUAL_ENV` 與 `pip` 等 script 的 shebang 寫死 venv 自己的路徑。
複製到別的路徑後 `activate`／`pip` 仍指向舊位置；在別台主機建的則可能缺直譯器。
要以既有環境為基礎，請在新路徑重建並用同一份 lock 安裝。

`list_venvs` 只列出目錄，不驗證內容；缺 `bin/activate` 的未完成目錄也會列出，
送 job 時會被判定 `Invalid job venv`。

建議命名包含 project、Python/CUDA compatibility 與版本，例如：

```text
my-training-py310-cu128-v001
```

The shared-environment policy from the newer upstream guide is retained:

- Build at the final NAS path with `/usr/bin/python3.10` (currently 3.10.12 on the approved
  A6000 nodes); names include project, Python, CUDA compatibility and version.
- Install from the repository lock. Never move/copy an existing venv to a new name:
  interpreter links, activation scripts and entrypoint shebangs embed paths.
- Do not modify an approved venv in place; build `v002` for dependency changes.
- Other Python versions require an Operator-provided interpreter at the same NAS path
  on every allowed worker. A NAS venv does not carry its interpreter with it.
- Inspect `readlink -f "$venv/bin/python"` and `pyvenv.cfg`, then obtain approval for a smoke
  job on every allowed node before approving the environment.
- Historical jobs 547/548 rejected a Python 3.12 environment on server5; shared Python 3.10
  `ltx2` passed there in job 549. These examples do not certify every current worker.

Candidate discovery now excludes missing/unreadable activation scripts and broken or
non-executable python/python3. Pip is not a minimum discovery requirement. Listing does
not execute Python and does not prove worker/CUDA compatibility; I/O failures are errors.

Live API 雖有 `/venvs/create` schema，但目前 hardened systemd unit 沒有授權 service 寫入 venv root，因此它不是已支援的建立入口。Operator 在 controller 的受控 shell 建立空環境：

```bash
umask 0027
/usr/bin/python3.10 -m venv /storage/Internal_NAS/slurm_workspace/_system/venv-builds/my-training-py310-cu128-v001
```

接著依 repository 中的 exact lock 安裝並驗證：

```bash
venv=/storage/Internal_NAS/slurm_workspace/_system/venv-builds/my-training-py310-cu128-v001
"$venv/bin/python" -m pip install -r requirements.lock
"$venv/bin/python" -m pip check
"$venv/bin/python" -m pip freeze > environment.freeze.txt
```

若 dependency 會編譯 CUDA extension，Operator 必須在相容的 approved node/build workflow 建立，再於所有允許的 GPU node 跑 smoke test。環境核准後不原地 upgrade；dependency 改變時建立 `v002`。

**Venv 不自帶 Python。** `bin/python` 只是指向建立時那台主機的直譯器；venv 放在 NAS
所有節點都看得到，不代表每台都能執行。建立時用**每個允許節點都有、且路徑相同**的直譯器：
Legacy environments may use `/usr/bin/python3.10`; ANCHOR1 uses NAS CPython 3.12.3.
需要其他版本時，把直譯器本身也放在 NAS（例如 uv 安裝到 NAS 的 Python），不要用只有單一節點才有的系統 Python。

建立後驗證：

```bash
readlink -f "$venv/bin/python"   # 必須指向每個允許節點都存在的路徑
cat "$venv/pyvenv.cfg"            # home／version 與預期一致
```

再於**每個**允許的 GPU node 各送一個 smoke job（`import torch`、`torch.cuda.is_available()`、主要套件 import），
全部通過才核准。實例：`/storage/Internal_NAS/hank/venvs/server6-ltx25-smoke-py312`（job 542 在 AI-Server-6 建立）
的 `bin/python` 指向 `/usr/bin/python3.12`，在 `ia-ai-server-5` 被平台判定 `Invalid job venv`（job 547、548）；
改用 3.10 建立的 shared `ltx2` 後同一節點通過環境測試（job 549）。

Operator 完成後，Engineer 用 MCP `list_venvs` 確認新名稱，再以該名稱提交。不得把 `/venvs/create` 設成 AI client tool；下一版應以獨立、可稽核的 environment builder 取代手動步驟。

## 6. 測試階梯

### 6.1 CPU-only tests

Lint、format 與不需要模型/GPU 的 unit tests 應在 repository CI 執行。v1 `submit_job` 目前要求 1-7 GPU，不適合用來跑純 CPU checks。

### 6.2 1-GPU smoke

先在 repository 放最小 GPU test：

```python
import json

import torch


assert torch.cuda.is_available()
assert torch.cuda.device_count() == 1
value = (torch.ones((1024, 1024), device="cuda") @ torch.ones((1024, 1024), device="cuda"))[0, 0]
torch.cuda.synchronize()
print(json.dumps({"device": torch.cuda.get_device_name(0), "result": value.item()}))
```

提交 prompt：

```text
我的 username 是 hank，venv 是 my-training-py310-cu128-v001。
請只透過 Slurm MCP submit_job，從 git@github.com:org/my-training.git
的 commit <full-commit-sha>，用 1 GPU、8G memory 執行
python -u tests/smoke_gpu.py；job name 是 my-training-smoke-1g。
先不要指定 node，讓 Slurm 排程。
```

### 6.3 2-GPU distributed smoke

`gpu=2` 只負責保留兩張 GPU，不會自動把單 GPU Python 程式變成 distributed training。Code 必須支援 DDP，command 也要使用 launcher：

```text
我的 username 是 hank，venv 是 my-training-py310-cu128-v001。
請從同一個完整 commit，用 2 GPU、16G memory 執行
torchrun --standalone --nproc_per_node=2 tests/smoke_distributed.py；
job name 是 my-training-smoke-2g，讓 Slurm 自動選 node。
```

Test 應驗證 `WORLD_SIZE=2`、每個 rank 的 CUDA device 不同，並完成一次 collective operation。

### 6.4 Training

1 GPU command：

```bash
output=/storage/Internal_NAS/slurm_workspace/users/hank/experiments/my-training/$SLURM_JOB_ID && \
mkdir -p "$output" && \
python -u train.py --config configs/train.yaml \
  --data /storage/Internal_NAS/slurm_workspace/shared/datasets/my-training/images/v001 \
  --output "$output"
```

2 GPU command：

```bash
output=/storage/Internal_NAS/slurm_workspace/users/hank/experiments/my-training/$SLURM_JOB_ID && \
mkdir -p "$output" && \
torchrun --standalone --nproc_per_node=2 train.py \
  --config configs/train.yaml \
  --data /storage/Internal_NAS/slurm_workspace/shared/datasets/my-training/images/v001 \
  --output "$output"
```

先通過 1-GPU smoke，再跑 2-GPU smoke，最後才送長時間 training。不要用正式 dataset 與完整 epoch 當第一個驗證 job。

## 7. GPU 數量與型號

目前 MCP 接受 `gpu=1..7`，但實際可否排程取決於 `cluster_info` 的 live state。
GPU 型號、數量與 occupancy 以 `gpu_status` 或 Operator 核對的 read-only telemetry 為準，
不要用文件內的靜態 inventory 決定排程。只有 node healthy 且 typed GRES 可可靠區分時才選型號。
`nodelist` 選的是 node，不是特定 GPU index，也不能在 mixed node 保證 GPU model。

一般 job 留空 `nodelist`，讓 Slurm 排程。只有測試硬體 compatibility 且 Owner/Operator 核准時才指定 node。v1 MCP 尚未提供 typed GPU constraint、multi-node parameters 或特定 GPU index；不要把 `gpu=4` 解讀成可以自動跨兩台 2-GPU node。

提交前必須同時確認 scheduler allocation 與實際 device occupancy。`cluster_info` 顯示 `idle` 只代表 Slurm queue 沒有 allocation；若 `gpu_status` 或 Operator 的 read-only telemetry 仍看到其他 process/大量 VRAM，停止提交，由 Operator 判斷是合法外部 workload、遺留 process，或應先 drain node。不得由 engineer 自行 kill process。

## 8. 追蹤與判定結果

成功 submission 必須回傳：

```json
{
  "success": true,
  "submission_id": "<uuid>",
  "job_id": "<slurm-job-id>",
  "source_commit": "<40-char-sha>",
  "status": "submitted"
}
```

後續操作：

```text
請列出 hank 的 pending/running jobs。
請顯示 job <job-id> 的 exact log。
請顯示最近的 job history 與 source commit。
```

- `list_jobs`：判斷 job 是否 PENDING/RUNNING。
- `get_logs`：讀取 metadata 綁定的 exact log。
- `job_history`：確認 submission ID 與 source commit。
- `cancel_job`：取消錯誤或不再需要的 active job。

目前 MCP 沒有獨立 `job_status` tool，history status 也不是 authoritative terminal state。正式驗收 terminal state 仍需 Operator 查 Slurm；這是下一版優先補強項目。

## 9. 建議的 landing 順序

### v1 現在就採用

1. Code/config/lock 全部由 Git commit SHA 識別。
2. Dataset 與 checkpoint 使用 NAS versioned path + manifest/checksum。
3. Venv 由 Operator 建立 immutable version；engineer 只選用。
4. 每個專案先有 1-GPU 與 2-GPU smoke，再提交 training。
5. Output 以 `$SLURM_JOB_ID` 分目錄，log 由 platform metadata 查詢。

### 下一個 platform change

1. 修正 MCP `gpu_status` nested payload formatting，並建立 Slurm allocation 與 device process reconciliation gate。
2. 新增 MCP `job_status` 並同步 terminal state 到 metadata。
3. 新增受控 environment build/approve workflow，取代手動 shared venv 安裝。
4. 新增 dataset registry、ACL、manifest 與 checksum validation。
5. 新增 task profile：CPU-only、GPU type/count、time limit、memory 與 single/multi-node policy。
6. 將 `submission_id` 注入 job environment，讓 experiment output 可直接與 submission metadata 關聯。
7. Slurm 完成 typed GRES 後才開放 A6000/4090/5090 型號選擇。

在 SSO/RBAC 與 per-user Slurm identity 完成前，所有 job 實際仍以 service identity `hank` 執行；本平台只適合受信任的內部工程師。
