# 範例：新使用者從零到第一次 training（官方 LTX-2）

用官方開源專案 [Lightricks/LTX-2](https://github.com/Lightricks/LTX-2) 示範新使用者的完整路徑：
設定 client → 程式放進 intelligart → 選 venv → 送五步 LoRA → 讀結果。
主線是 2026-12-10 新帳號 `mcpdemo` 實際送出的 job **551**；照著改成自己的值即可。

[回使用者包](README.md) · [三分鐘快速開始](../mcp-quickstart.md) · [Git 存取](git-access.md) ·
[送 job 前檢查](../mcp-quickstart.md#送-job-前檢查) · [常見問題](../../MCP_GUIDE.md#常見問題與停止條件)

## 結果

| 步驟 | Job | username | 結果 |
|---|---|---|---|
| 環境 smoke（venv 綁別台節點的 Python） | 547 | hank | 失敗：`Invalid job venv` |
| 環境 smoke（共用 venv `ltx2`） | 549 | hank | 通過 |
| 五步 LoRA | 550 | hank | 通過 |
| **五步 LoRA，新使用者流程** | **551** | **mcpdemo** | **通過**：5/5 steps、loss 0.2773、peak GPU 27.13 GB、LoRA checkpoint 已保存 |

這證明流程可行，不代表模型品質；正式長跑另做資源與 output 規劃。

## 0. 設定 client（每人每台機器一次）

依 [quick start](../mcp-quickstart.md#claude-code)：

```bash
claude mcp add --scope user --transport http slurm-gpu-cluster http://192.168.51.48:8766/mcp
```

在 `~/.claude/settings.json` 的 `permissions.allow` 加入 7 個只讀／監控工具與 `submit_job`；
`cancel_job` 不加，每次確認。**加完重開 Claude Code session**，再請 AI 執行 `list_venvs`，
有回應即完成。之後在任何目錄都能用。

## 1. 程式放進 intelligart

官方 repo 不能直接當 `repo_url`。先 fork 成 `intelligart/LTX-2`，
用 fork 中存在的完整 commit SHA（本例 `a95ab856bf29407b6b066ede0abe1846050db56c`）。
細節見 [Git 存取](git-access.md)。

## 2. 選 venv

`list_venvs` 只列出目錄，不保證在目標節點能用。本例用共用 `ltx2`（`/usr/bin/python3.10` 建立）。
第一次用某個 venv 或節點，先送一個不訓練的 smoke job 確認 `torch.cuda.is_available()`、
主要套件 import 與資料路徑（job 549）。曾經失敗的原因：另一個 venv 在 AI-Server-6 用
Python 3.12 建立，到 `ia-ai-server-5` 就無法啟動（job 547）。規則見
[user-guide §5](../user-guide.md#5-建立-shared-venv)。

## 3. 資源依節點調整

| 項目 | 值 | 原因 |
|---|---|---|
| `nodelist` | `ia-ai-server-5` | A6000 48 GB；先用 `gpu_status` 確認空閒 |
| `gpu` | 1 | 五步 LoRA 只要一張 |
| `mem` | `100G` | 節點實體 RAM 約 123 GB，歷史 job 545 的 128G 排不上 |

實測：模型準備後 GPU 21.11 GB，訓練 peak 27.13 GB。

## 4. Output 放自己的 experiments 目錄

路徑規則：`/storage/Internal_NAS/slurm_workspace/users/<username>/experiments/<project>/<run-id>/`。
本例在 job 內複製既有 YAML，只換 `output_dir`，目錄已存在就停止：

```bash
set -euo pipefail
OUT=/storage/Internal_NAS/slurm_workspace/users/mcpdemo/experiments/ltx2/"$SLURM_JOB_ID"
SRC=/storage/Internal_NAS/hank/ltx25-direct-1420cdde/configs/smoke-20261020-0040.yaml
OLD=/storage/Internal_NAS/hank/ltx25-direct-1420cdde/run-20261020-0040
if [ -e "$OUT" ]; then echo "STOP: $OUT already exists"; exit 1; fi
mkdir -p "$OUT"
echo "== versions"; python -c "import importlib.metadata as m; [print(d.metadata['Name'], d.version) for d in m.distributions() if d.metadata['Name'].lower().startswith(('ltx','torch'))]"
sed "s#$OLD#$OUT/run#g" "$SRC" > "$OUT/config.yaml"
if grep -q "$OLD" "$OUT/config.yaml"; then echo "STOP: old output_dir still in config"; exit 1; fi
echo "== config diff"; diff "$SRC" "$OUT/config.yaml" || true
echo "== git"; git rev-parse HEAD
echo "== train"; timeout --signal=TERM --kill-after=30 1800 python -u packages/ltx-trainer/scripts/train.py "$OUT/config.yaml"
echo "== done"; ls -la "$OUT/run" "$OUT/run/checkpoints" || true
```

開頭印版本、config diff 與 SHA，結尾 `ls` 產物：log 本身就是這次執行的證據。
自己重跑時把 `mcpdemo` 換成自己的 username、`20261210-lora5` 換成新的 run-id。

## 5. 送出

在 Claude Code 請 AI 先列出參數摘要，確認後呼叫 `submit_job`：

```json
{
  "username": "mcpdemo",
  "repo_url": "git@github.com:intelligart/LTX-2.git",
  "branch": "a95ab856bf29407b6b066ede0abe1846050db56c",
  "venv": "ltx2",
  "gpu": 1,
  "mem": "100G",
  "nodelist": "ia-ai-server-5",
  "job_name": "ltx25-example-lora5",
  "command": "<上面的 script>"
}
```

回應中要核對：`source_commit` 等於送出的 SHA；`log_path`、`run_path` 都在
`.../<自己的 username>/...` 底下。Job 551 的回應：

```text
job_id 551
log_path   /storage/Internal_NAS/logs/mcpdemo/6609fbf4…/slurm_551.out
run_path   /storage/Internal_NAS/slurm-runs/mcpdemo/6609fbf4…
source_commit a95ab856bf29407b6b066ede0abe1846050db56c
```

## 6. 追蹤與驗收

- `list_jobs` 看是否仍在 queue；`job_history` 的 `submitted` 不會更新，不能當完成依據。
- 離開 queue 後 `get_logs(job_id)` 讀完整 log，確認 `Training 5/5`、有限 loss、
  `Lora weights for step 5 saved`、`Peak GPU memory`，以及結尾 `ls` 有 `checkpoints/`。
- **用 `get_logs`，不要自己到 NAS 讀檔。** Job 以 `hank` 執行，log 與 output 目錄是
  `hank:sudo`、不開放其他帳號，新使用者 `ls`／`cat` 會 `Permission denied`。
  需要取用 checkpoint 檔案時找 Operator。

Job 551 產物：`/storage/Internal_NAS/experiments/mcpdemo/ltx2/20261210-lora5/run/`
（`checkpoints/lora_weights_step_00005.safetensors` 214 MB、`training_state_step_00005.pt`）。

## 套到自己的專案

1. 完成第 0 步，`list_venvs` 有回應。
2. 程式在 intelligart repo，記下完整 SHA。
3. 選 venv，第一次先送環境 smoke；沒有合適的 venv 時請 Operator 依 [user-guide §5](../user-guide.md#5-建立-shared-venv) 建立。
4. 依 `gpu_status` 與節點 RAM 設 `nodelist`／`gpu`／`mem`。
5. Command 開頭印版本、SHA、config，output 用 `experiments/<username>/<project>/<run-id>/` 並在已存在時停止。
6. 短跑通過後，才調整 steps／資料量安排正式 training。
