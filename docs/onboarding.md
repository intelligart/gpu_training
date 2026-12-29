# 新成員 Onboarding：從零到第一次 training

照順序做完 6 步，就能用 Claude Code 透過 Slurm MCP 在 GPU 叢集上送 training。
每一步都有「做完的樣子」，對得上再往下。本流程已由新帳號 `mcpdemo` 實際走過
（2026-12-10，jobs 551–553）。

[回首頁](../README.md) · [常見問題](../MCP_GUIDE.md#常見問題與停止條件) · [工具參考](mcp-tool-reference.md)

## 交給 Claude 做（最快的方式）

先完成[第 0 步](#0-開始前向-operator-取得)拿到 username，再開一個 Claude Code 對話，
**把本頁全文貼上**（repo 是 private，Claude 不一定讀得到 GitHub 網址；本機有 clone 的話也可叫它讀
`docs/onboarding.md`），接著貼下面的 prompt。中間有兩件事只能你自己做：**重開 session**，
以及**在 GitHub 網頁上加 SSH key／接受 intelligart 邀請**。

**第一段：設定連線**

```text
上面是我們團隊的 Slurm MCP onboarding 文件。我的 username 是 <你的 username>。
請照第 1 步幫我設定 Claude Code：
1. 執行 claude mcp add（user scope），再用 claude mcp list 確認。
2. 把第 1 步列的 8 個權限合併進 ~/.claude/settings.json，保留裡面原有的設定，
   改之前先備份；cancel_job 不要加。
3. 完成後停下來，告訴我要重開 session，不要繼續後面的步驟。
不要送或取消任何 job。
```

做完後**重開 Claude Code session**（VS Code：開新對話或 Reload Window），再開始第二段。

**第二段：檢查並送第一個 smoke job**

```text
我是 <你的 username>，已完成 onboarding 第 1 步並重開 session。請照我們的 onboarding 文件：
1. 第 2 步：呼叫 get_onboarding_guide、cluster_info、list_venvs、gpu_status，只讀，回報結果。
   如果看不到 Slurm 工具，停下來告訴我，不要用 curl 或其他方式替代。
2. 第 3 步：branch 用 main，選一台 gpu_status 顯示沒有其他程式在跑的 A6000 節點，
   列出 submit_job 的完整參數讓我確認；我說好之後才送出。
3. 送出後回報 source_commit（實際跑的 commit），確認 log_path 在我的 username 底下，
   job 離開 list_jobs 後用 get_logs 讀完整 log，回報是否以「Training 完成！」結束。
```

Claude 也會讀到 server 內建的 `get_onboarding_guide`，其中有三處比本頁保守：

| 項目 | Server 指南 | 本頁 smoke test |
|---|---|---|
| `branch` | 建議完整 commit SHA | 用 `main` 即可（只是測試，回應會給實際 SHA） |
| `nodelist` | Operator 核准才指定 | 指定 `gpu_status` 顯示無其他程式的 A6000 節點 |
| GPU 上有其他程式 | 停下來問 Operator | 改選沒有其他程式的節點；都有就停下來問 |

這是團隊核准的 smoke 做法；Claude 若因此停下來問，回答「依 onboarding 文件」即可。
自己的 training 仍照 server 指南：完整 SHA、確認後才送。

看到 `Training 完成！` 就完成了基本 onboarding。之後要跑自己的程式，再照第 4–6 步請 Claude 協助；
需要 SSH key 時 Claude 可以幫你產生，但**把 public key 加到 GitHub、接受組織邀請要你自己在網頁上做**，
沒有合適的 venv 時找 Operator。

## 全貌

```text
你（Claude Code）──MCP──> Slurm MCP server ──> 從 intelligart repo 取固定 commit
                                            ──> Slurm 排到 GPU 節點，用 shared venv 執行
                                            ──> log 用 get_logs 讀，產物寫到 NAS
```

你不需要 SSH 到 GPU 主機，也不需要安裝 Slurm。程式一律從 Git 取，不是從你的電腦複製。

| 步驟 | 做什麼 | 大約時間 |
|---|---|---|
| 0 | 向 Operator 取得帳號與資訊 | 一次 |
| 1 | Claude Code 接上 Slurm MCP | 5 分鐘，每台機器一次 |
| 2 | 只讀檢查 | 1 分鐘 |
| 3 | 送第一個 smoke job | 5 分鐘 |
| 4 | 把自己的程式放進 intelligart | 依專案 |
| 5 | 準備 venv、資源、output | 依專案 |
| 6 | 自己的第一次短跑 training | 依專案 |

## 0. 開始前向 Operator 取得

- [ ] VPN／內網能連到 `http://192.168.51.48:8766/mcp`
- [ ] 你的 **username**（之後每次送 job 都填這個，用來區分是誰送的）
- [ ] 要直接讀 NAS 上的 log／output：你在 `ia-ai-server-5` 的 Linux 帳號已加入 `slurm-users` 群組
      （用 `id` 確認；剛加入要重新登入）。沒有帳號也能送 job，log 改用 `get_logs` 讀
- [ ] GitHub 帳號已加入 [intelligart](https://github.com/intelligart) 組織
- [ ] 專案可用的 venv、可用節點與 GPU／記憶體上限

## 1. Claude Code 接上 Slurm MCP

**加 server（每台機器一次，之後任何目錄都能用）：**

```bash
claude mcp add --scope user --transport http slurm-gpu-cluster http://192.168.51.48:8766/mcp
claude mcp list
```

**設定權限：** 在 `~/.claude/settings.json` 的 `permissions.allow` 加入下面 8 項
（已有其他內容就合併，不要整份覆蓋）：

```json
{
  "permissions": {
    "allow": [
      "mcp__slurm-gpu-cluster__get_onboarding_guide",
      "mcp__slurm-gpu-cluster__cluster_info",
      "mcp__slurm-gpu-cluster__list_venvs",
      "mcp__slurm-gpu-cluster__gpu_status",
      "mcp__slurm-gpu-cluster__list_jobs",
      "mcp__slurm-gpu-cluster__get_logs",
      "mcp__slurm-gpu-cluster__job_history",
      "mcp__slurm-gpu-cluster__submit_job"
    ]
  }
}
```

`cancel_job` 刻意不加：它不檢查 job 是誰的，每次取消都會跳出確認，讓你核對是自己的 job。

**重開 Claude Code session**（VS Code：開新對話或 Reload Window）。新加的 server 只在啟動時載入。

**做完的樣子：** `claude mcp list` 顯示 `slurm-gpu-cluster: … - ✔ Connected`。

細節與替代做法（project scope、VS Code Copilot）：[quick start §2](mcp-quickstart.md#2-設定自己的-client)。

## 2. 只讀檢查

在 Claude Code 貼上：

```text
用 Slurm MCP 依序呼叫 get_onboarding_guide、cluster_info、list_venvs、gpu_status。
只做查詢，不要送或取消 job。回報工具是否都能用，以及各節點 GPU 是否有其他程式在跑。
```

**做完的樣子：** 四個工具都有回應；`list_venvs` 列出 `ltx2`、`yujong` 等 venv；
`gpu_status` 每個節點都有 GPU 列。

## 3. 送第一個 smoke job

用 gpu_training 內建的單 GPU 測試，確認你的 username 能走完整條路。在 Claude Code 貼上
（`<你的 username>` 換掉）。這一步還不需要你自己的 GitHub 權限：程式由平台去 clone。

```text
用 Slurm MCP 送一個 onboarding smoke job，送出前先列出參數給我確認：
command=python3 -u test_case1_single_gpu.py
username=<你的 username>
venv=yujong
gpu=1
nodelist=ia-ai-server-5
job_name=<你的 username>-onboarding-smoke
repo_url=git@github.com:intelligart/gpu_training.git
branch=main
送出後用 list_jobs 追蹤，離開 queue 後用 get_logs 讀完整 log 回報結果。
```

**做完的樣子：**

- 送出回應有 `source_commit`（平台實際取用的完整 SHA）；`log_path` 在 `logs/<你的 username>/` 底下
- 約 3–4 分鐘後 `get_logs` 結尾是 `Epoch 10/10 完成` 與 `Training 完成！`

實例：job 552（`ia-ai-server-5`）、553（`ia-ai-server-4`）都以 `username=mcpdemo` 通過；
job 554 照本頁「第二段 prompt」以 `branch=main` 送出，平台解析為當時 `main` 的
`18a00b6…`，同樣以 `Training 完成！` 結束。
Smoke test 用 `main` 即可；自己的 training 則一律填完整 SHA（第 4 步），結果才能重現。

## 4. 把自己的程式放進 intelligart

平台只從 `git@github.com:intelligart/<repo>.git` 取程式，個人帳號或外部組織的 repo 不能直接用。

| 情況 | 做法 |
|---|---|
| 新專案 | 在 intelligart 建 private repo |
| 已在個人帳號 | 請管理員 transfer，或在 intelligart 建新 repo 後 push |
| 官方開源專案 | Fork 到 intelligart（例：`intelligart/LTX-2`） |

送 job 前一定要 `git push`，再用 `git rev-parse HEAD` 取得**完整 SHA** 填進 `branch`。
未 push 的修改不會進到 job。SSH key 與多帳號設定：[Git 存取](training-user-pack/git-access.md)。

**做完的樣子：** `git ls-remote git@github.com:intelligart/<repo>.git` 列得出 branches。

## 5. 準備 venv、資源、output

**venv：** 用 `list_venvs` 找專案的 venv。沒有合適的就請 Operator 建，不要自己複製別人的
venv（裡面寫死了路徑，複製後會壞）。規則：用 `/usr/bin/python3.10` 建、命名
`<project>-py310-<cuda>-v001`，見 [user-guide §5](user-guide.md#5-建立-shared-venv)。
**第一次在某台節點用某個 venv，先送一個只檢查環境的 job**（`import torch`、
`torch.cuda.is_available()`、主要套件 import），通過再跑 training。

**資源：**

| 參數 | 怎麼決定 |
|---|---|
| `nodelist` | 先看 `gpu_status`，選沒有其他程式在跑的節點；留空的話 Slurm 可能排到 GPU 實際已滿的節點 |
| `gpu` | 需要幾張填幾張（1–7）；`gpu=2` 不會自動變成多卡訓練 |
| `mem` | 主機記憶體，不是 GPU 記憶體；不能超過節點實體 RAM（`ia-ai-server-5` 約 123 GB） |

**Output：** 一律放 `/storage/Internal_NAS/slurm_workspace/users/<username>/experiments/<project>/<run-id>/`，
每個 job 用新的 `<run-id>`。送出時把同一個路徑填進 `submit_job` 的 `output_dir`：平台會建立目錄，
並讓 `slurm-users` 成員可以讀（不能改）裡面的檔案。不要自己先建目錄。
舊路徑對照見 [workspace migration](workspace-migration.md)。

## 6. 自己的第一次短跑 training

`submit_job` 的 `output_dir` 填下面 `OUT` 的完整路徑（不能用變數），兩邊必須一致。
沒填 `output_dir` 的話，平台不保證你讀得到 checkpoint。

```bash
set -euo pipefail
OUT=/storage/Internal_NAS/slurm_workspace/users/<username>/experiments/<project>/<run-id>
export HF_HOME="$PWD/.cache/hf" TORCH_HOME="$PWD/.cache/torch"   # 快取放 NAS 的 run 目錄
git rev-parse HEAD                      # 證明跑的是哪個 commit
python -c "import torch; print(torch.__version__)"
python -u <你的 entrypoint> --output "$OUT" ...
ls -la "$OUT"                           # 讓 log 裡看得到產物
```

**做完的樣子：** `get_logs` 看到你的程式正常結束、結尾 `ls` 列出 checkpoint。

完整實例（官方 LTX-2 五步 LoRA，含遇到的卡點）：[LTX-2 範例](training-user-pack/example-ltx2.md)。

## 怎麼判斷 job 跑完了？

| 看哪裡 | 意義 |
|---|---|
| `list_jobs` 還有這個 job | 還在跑或排隊 |
| `list_jobs` 沒有了 | 結束了，**但不代表成功** |
| `get_logs` 有程式自己的完成訊息 | 成功 |
| `job_history` 的 `submitted` | 只是送出當下的紀錄，不會更新，不要拿來判斷 |

## 目前要知道的限制

- **所有 job 實際都以 `hank` 身分執行**；`list_jobs` 的 User 欄一律是 `hank`。
  誰送的看 `username`（反映在 `log_path`、`run_path`）。所以 username 一定要填自己的。
- **直接讀 NAS 上的 log／output 要在 `slurm-users` 群組**，而且 output 要有登記 `output_dir`。
  寫完後約 1 分鐘內可讀；同群組的人看得到彼此的檔案。Log 也可以用 `get_logs` 讀。
- **`ia-ai-server-4`、`AI-Server-6` 上的 job 寫不進 `/home/hank`**，Hugging Face
  等套件的預設快取會失敗。Command 開頭要像第 6 步那樣設定 `HF_HOME`、`TORCH_HOME`。
- **`cancel_job` 不檢查擁有者**：取消前先用 `list_jobs` 確認 job ID 是自己的。
- Training 一律透過 Slurm MCP 送；MCP 連不上就停下來找 Operator，不要改在本機跑。

## 卡住時

| 症狀 | 處理 |
|---|---|
| Claude Code 裡沒有 Slurm 工具 | 重開 session；`claude mcp list` 確認 `✔ Connected` |
| `git clone` 顯示 `Repository not found` | 帳號沒加入 intelligart 或沒有該 repo 權限，找管理員 |
| `Invalid job venv on <node>` | 該 venv 在這台節點不能用；換 venv 或找 Operator |
| Job 跑到不是自己的程式 | `repo_url` 沒填；每次都要填 repo 和完整 SHA |
| 其他 | [完整常見問題表](../MCP_GUIDE.md#常見問題與停止條件) |

## 誰負責什麼

| 你 | Operator |
|---|---|
| 程式放 intelligart、push、給完整 SHA | 開 VPN、加入 intelligart、給 username |
| 填自己的 username、選節點與資源 | 建立與驗證 shared venv |
| 用新的 output 目錄、只取消自己的 job | 節點／GPU 異常、NAS 權限、平台問題 |
