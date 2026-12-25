# GPU Platform Issues

本文件是尚未形成 OpenSpec change 的 bug 與小型修正之本地權威來源。跨 repo 功能、
架構變更、deployment 或 production rollout 應建立 OpenSpec change。

## 狀態

- `open`：已記錄但尚未認領
- `in-progress`：已由一位 contributor 認領
- `fixed`：實作與 focused validation 已通過
- `verified`：由 reporter/reviewer 重跑驗證

## Active

### #1 - MCP gpu_status 未格式化 nested device payload

- Status: open
- Reporter: GitHub Copilot，2026-09-30
- Target repo / files: `gpu_training`; `mcp_server.py`、focused MCP tests
- Reproduction: live `GET /gpu-status` 對每個 node 回傳 `{state, gpus}`，但 MCP `gpu_status` 只處理 top-level list 或 `{error}`；目前 tool output 只有 node 標題，沒有 model、VRAM、utilization 或 process rows
- Expected: MCP 逐 node 顯示 state 與 backend `gpus` 中每張 device 的 index、model、VRAM、utilization 及 process summary，並保留 error behavior
- Acceptance command: 透過 Slurm MCP 執行 focused mocked formatter test，再執行 protocol-aware MCP `gpu_status` read-only smoke；A6000 node 必須出現 device rows

### #2 - Slurm idle 狀態與實際 GPU process occupancy 不一致

- Status: open
- Reporter: GitHub Copilot，2026-09-30
- Target repo / files: cluster operations；後續 OpenSpec security/resource-accounting change
- Reproduction: `squeue` 無 jobs 且 `scontrol show node ia-ai-server-{4,5}` 為 `IDLE`/無 `AllocTRES`，但 live GPU telemetry 顯示 server-5 兩張 A6000 約 42 GiB、100% utilization，server-4 也有非零 Python process/VRAM
- Expected: 可被 Slurm allocation 的 GPU 不存在未歸屬 process；若合法外部 workload 必須由 policy 排除、reserve 或 drain，scheduler availability 不得誤導 submission
- Acceptance command: Owner 核准 node/impact/rollback 後，比對 `squeue`、`scontrol show node`、read-only GPU telemetry 與 process-to-job mapping；不得以未核准 kill/restart 作為修正，最後以低風險 MCP canary 驗證無 collision

### #3 - 使用者讀不到自己 job 的 log 與 output

- Status: open
- Reporter: hank（以新使用者帳號 `mcpdemo` 驗證），2026-12-10
- Target repo / files: cluster operations（NAS 群組與目錄權限）；`slurm_server.py` 產生 log／run 目錄與 sbatch script 的部分；`docs/training-user-pack/example-ltx2.md`、`MCP_GUIDE.md` FAQ
- Reproduction: 以 `username=mcpdemo` 送 job 551（成功）。OS 帳號 `mcpdemo`（uid 1012，只在 `mcpdemo` 群組）對自己的產物全部 `Permission denied`：
  - `/storage/Internal_NAS/logs/mcpdemo/`：`drwxr-s--- hank:sudo`，`slurm_551.out` 無法讀
  - `/storage/Internal_NAS/slurm-runs/mcpdemo`：無法 stat
  - `/storage/Internal_NAS/experiments/`（job 自建）：`drwxr-s--- hank:sudo`；output 內檔案為 `640`，`lora_weights_step_00005.safetensors` 為 `600`
  - 原因：job 與服務都以 `hank` 執行，`UMask=0027`（`deploy/platform-v1/systemd/slurm-mcp.service`），群組沿用 `/storage/Internal_NAS` 的 setgid 群組 `sudo`；使用者不在 `sudo`，也不應為了讀檔加入 `sudo`
  - 目前只能用 `get_logs` 讀 log；checkpoint 等檔案只能請 Operator 取出
- Expected: 送 job 的使用者能讀（不需能改）自己 `logs/<username>/`、`slurm-runs/<username>/`、`experiments/<username>/` 下的檔案，且不必加入 `sudo` 群組。建議做法（由 Operator 決定）：
  1. 建專用群組（例如 `slurm-users`），把使用者 OS 帳號與 `hank` 加入
  2. 上述三個 root 改為 `hank:slurm-users`、`chmod 2750`（setgid 讓新目錄沿用群組）；既有 `<username>` 目錄一併 `chgrp -R`、`chmod -R g+rX`
  3. 產生的 sbatch script 在 job 結束前（含失敗路徑，例如 `trap ... EXIT`）對該 job 的 output 與 log 目錄執行 `chgrp -R slurm-users` 與 `chmod -R g+rX`；只靠 umask 不夠，因為部分 writer 以 `600` 建檔（例：safetensors）
  4. 文件中的「NAS 上 `Permission denied`，請用 `get_logs`」改為新的讀取方式
  - 限制：同群組使用者看得到彼此的產物，與目前「目錄分隔是使用規範、不是安全隔離」一致；真正的 per-user 隔離見 ROADMAP 的 identity／job ownership 項目
- Acceptance command: Owner 核准 node/impact/rollback 後套用；以非 `hank` 且不在 `sudo` 的帳號（例如 `mcpdemo`）透過 Slurm MCP 送一個小 job（寫 log 並在 `experiments/<username>/<project>/<run-id>/` 寫一個 `600` 檔案），結束後該帳號能 `cat` log、`ls` run／output 並讀取該檔案，但無法寫入；不屬於 `slurm-users` 的帳號仍無法讀

### #4 - `list_venvs` 列出不完整的 venv `my-project-py310-cu128-v001`

- Status: open
- Reporter: hank，2026-12-10
- Target repo / files: cluster operations（`/storage/Internal_NAS/venvs/`）；`slurm_server.py` venv listing
- Reproduction: `list_venvs` 列出 `my-project-py310-cu128-v001`；該目錄 `bin/` 只有 `python`、`python3`、`python3.10`，沒有 `activate` 與 `pip`。平台送 job 時檢查 `bin/activate`（`slurm_server.py` venv validation），以此 venv 送出應會被判定 `Invalid job venv`
- Expected: 不完整的目錄不出現在 `list_venvs`，或刪除／依 `docs/user-guide.md` §5 重建；listing 至少過濾缺 `bin/activate`、`bin/python` 的目錄
- Acceptance command: `list_venvs` 不再列出不完整目錄；若重建，於每個允許節點透過 Slurm MCP 送 smoke job（`import torch`、`torch.cuda.is_available()`）通過

### #5 - 部分節點 log 出現 `couldn't chdir to /opt/gpu-platform/releases/1.0.1`

- Status: open
- Reporter: hank（帳號 `mcpdemo`），2026-12-10
- Target repo / files: `gpu_training`; `slurm_server.py`（`/usr/bin/sbatch` 呼叫處）
- Reproduction: Job 553（`nodelist=ia-ai-server-4`）log 開頭兩行 `slurmstepd-ia-ai-server-4: error: couldn't chdir to '/opt/gpu-platform/releases/1.0.1': No such file or directory: going to /tmp instead`；同參數 job 552 在 `ia-ai-server-5` 沒有。MCP 服務 `WorkingDirectory=/opt/gpu-platform/releases/1.0.1`（`deploy/platform-v1/systemd/slurm-mcp.service`），sbatch 未指定 `--chdir` 而沿用；`ia-ai-server-4` 沒有該目錄。產生的 script 之後 `cd` 到 run 目錄，job 正常完成
- Expected: sbatch 明確指定所有節點都存在的工作目錄（例如 `--chdir` 為該 submission 的 `run_path` 或 log 目錄），log 不再出現 `error:` 行，避免使用者誤判失敗
- Acceptance command: 修正部署後透過 Slurm MCP 對 `ia-ai-server-4` 與 `ia-ai-server-5` 各送一次 `test_case1_single_gpu.py` smoke，`get_logs` 無 `couldn't chdir`，且以 `Training 完成！` 結束

## OpenSpec-tracked fixes

The implementations for local issues 3 and 4 are tracked
by [fix-venv-discovery-and-job-artifact-access](openspec/changes/fix-venv-discovery-and-job-artifact-access/tasks.md),
with independent acceptance still pending. Status: **fixed, pending independent
verification** (17/18). Release1.0.2 is active; success562 and intentional
nonzero563 passed actual-account access/read-only/outsider/checksum acceptance
within13 seconds. Evidence and the remaining reporter/reviewer procedure are in
[the rollout runbook](docs/artifact-access-rollout.md). No verified/archive claim;
the unrelated local issues1/2 above are not changed by this status.

## 條目格式

```markdown
### #N - 標題

- Status: open
- Reporter:
- Target repo / files:
- Reproduction:
- Expected:
- Acceptance command:
```