# 範例：用官方 LTX-2 走完一次 training

用官方開源專案 [Lightricks/LTX-2](https://github.com/Lightricks/LTX-2) 示範從「別人的 repo」
到「Slurm 上跑完五步 LoRA」的完整流程，以及途中實際遇到的卡點。
記錄日期：2026-12-02；執行者 audit label：`hank`。

[回使用者包](README.md) · [Git 存取](git-access.md) · [送 job 前檢查](../mcp-quickstart.md#送-job-前檢查) ·
[常見問題](../../MCP_GUIDE.md#常見問題與停止條件)

## 結果

| 步驟 | Job | 結果 |
|---|---|---|
| 環境 smoke（venv 在節點上可用） | 547 | 失敗：`Invalid job venv`，venv 綁定別台節點的 Python |
| 環境 smoke（改用共用 venv `ltx2`） | 549 | 通過：torch／CUDA、`ltx_core`／`ltx_trainer` import、資料與權重可讀 |
| 五步 LoRA training | **550** | 通過：5/5 steps、loss 0.2781、peak GPU 27.13 GB、LoRA checkpoint 已保存 |

這證明流程可行，不代表模型品質；正式長跑另做資源與 output 規劃。

## 流程

### 1. 程式放進 intelligart

官方 repo 不能直接當 `repo_url`。先 fork 成 `intelligart/LTX-2`，
用 fork 中存在的完整 commit SHA（本例 `a95ab856bf29407b6b066ede0abe1846050db56c`，
與歷史 job 545 相同，方便對照）。細節見 [Git 存取](git-access.md)。

### 2. 選 venv 並先跑環境 smoke

原本 job 545 的 venv 是在 AI-Server-6 用 Python 3.12 建的；那台節點下線後，
它在 `ia-ai-server-5` 上無法使用（job 547）。改用共用 venv `ltx2`（Python 3.10，
A6000 節點皆有），先送一個不佔訓練時間的 smoke（job 549）確認：

- `python -V`、`torch.cuda.is_available()`、GPU 型號
- `import ltx_core, ltx_trainer` 與套件版本
- 訓練入口、預處理資料、模型權重路徑可讀

原理與檢查方式見 [user-guide §5](../user-guide.md#5-建立-shared-venv)。

### 3. 資源依節點調整

| 項目 | job 545（歷史） | job 550（本例） | 原因 |
|---|---|---|---|
| `nodelist` | AI-Server-6 | `ia-ai-server-5` | 原節點下線 |
| `venv` | server6 專用 py3.12 | `ltx2` | 見步驟 2 |
| `mem` | 128G | **100G** | `ia-ai-server-5` 實體 RAM 約 123 GB，128G 排不上 |
| `gpu` | 1 | 1 | |

100G host RAM 載入 22B 模型足夠（模型準備後 GPU 21.11 GB，訓練 peak 27.13 GB，
單張 A6000 48 GB 有餘裕）。

### 4. 每次用新的 output

歷史 output 已存在，不能重送原 command。本例在 job 內複製原 YAML，
只把 `output_dir` 換成新目錄，並在目錄已存在時直接停止：

```bash
set -euo pipefail
OUT=/storage/Internal_NAS/hank/ltx25-example-20261201
SRC=/storage/Internal_NAS/hank/ltx25-direct-1420cdde/configs/smoke-20261020-0040.yaml
OLD=/storage/Internal_NAS/hank/ltx25-direct-1420cdde/run-20261020-0040
if [ -e "$OUT/run" ]; then echo "STOP: $OUT/run already exists"; exit 1; fi
mkdir -p "$OUT"
python -c "import importlib.metadata as m; [print(d.metadata['Name'], d.version) for d in m.distributions() if d.metadata['Name'].lower().startswith(('ltx','torch'))]"
sed "s#$OLD#$OUT/run#g" "$SRC" > "$OUT/config.yaml"
if grep -q "$OLD" "$OUT/config.yaml"; then echo "STOP: old output_dir still in config"; exit 1; fi
diff "$SRC" "$OUT/config.yaml" || true
git rev-parse HEAD
timeout --signal=TERM --kill-after=30 1800 python -u packages/ltx-trainer/scripts/train.py "$OUT/config.yaml"
```

開頭印出套件版本、config diff 與 `git rev-parse HEAD`，log 本身就是這次執行的證據。

### 5. 送出

```json
{
  "username": "hank",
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

回應中 `source_commit` 等於送出的 SHA，即平台已從 intelligart fork 準備好 source。

### 6. 追蹤與驗收

- `list_jobs` 看是否仍在 queue；`job_history` 的 `submitted` 不會更新，不能當完成依據。
- 離開 queue 後 `get_logs(job_id)` 讀完整 log，確認：
  - `Training 5/5` 與 loss 為有限值
  - `Lora weights for step 5 saved`
  - `Peak GPU memory`
  - 最後的 `ls` 有 `checkpoints/` 與 `training_config.yaml`

Job 550 產物：`/storage/Internal_NAS/hank/ltx25-example-20261201/run/`
（`checkpoints/lora_weights_step_00005.safetensors`、`training_state_step_00005.pt`）。

## 套到自己的專案

1. 程式在 intelligart repo，記下完整 SHA。
2. 確認或請 Operator 準備可在目標節點使用的 venv，先送環境 smoke。
3. 依目標節點 RAM 設 `mem`，GPU 數量依實際需求。
4. Command 開頭印版本、SHA、config，output 用新目錄並在已存在時停止。
5. 短跑通過後，才調整 steps／資料量安排正式 training。
