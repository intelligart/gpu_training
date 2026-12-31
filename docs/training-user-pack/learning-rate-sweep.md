# Run three learning rates with Slurm MCP

Use three independent `submit_job` calls, not `gpu=3` on a single job.
Leave `nodelist` empty for automatic placement. Jobs may overlap, queue,
or run on the same server. Slurm does not promise round-robin placement.

## Prompt for your agent

> Read the onboarding guide. Prepare three single-GPU jobs for `<username>`
> using `<repo_url>` at `<pushed-full-SHA>`, `<venv>`, `<versioned-input>`,
> `<training-command-or-config>` and `<host-RAM>` per job. Keep the starting
> checkpoint, seed, batch size, steps and validation split fixed. Vary only
> learning rate: 1e-3, 1e-4, 1e-5. Let Slurm choose nodes. Show the commands,
> fresh registered output paths and total resource request. Check cluster_info,
> list_venvs and gpu_status; flag external workloads. Wait for my approval.
> Then submit each approved run once. Report submission and job IDs, resolved
> commits, exact logs, terminal states and measured metrics. Do not retry
> failed or uncertain submissions without approval.

## Commands and output registration

For a trainer that accepts `--data`, `--lr` and `--output`, replace the
placeholders below. Use a fresh batch label on every attempt. Each line is
the `command` for **one** MCP call, not a local shell loop.

```text
python -u train.py --data <input> --lr 1e-3 --output <base>/<batch>-1e-3
python -u train.py --data <input> --lr 1e-4 --output <base>/<batch>-1e-4
python -u train.py --data <input> --lr 1e-5 --output <base>/<batch>-1e-5
```

Expand `<base>` to `/storage/Internal_NAS/slurm_workspace/users/<username>/experiments/lr-sweep`.
Set MCP `output_dir` to the **same literal absolute path** as `--output`.
Registration requires Operator enablement and creates the directory. Do not
pre-create it. The platform does not rewrite your command. Keep writable
caches, metrics, checkpoints and temporary files separate. Treat shared inputs
and venvs as read-only; the shared execution account does not enforce isolation.

### LTX-2: use YAML instead of assuming `--lr`

For the LTX trainer that accepts a positional config, copy the complete
approved YAML into each job's private checkout. Example edits for the middle
run (not a complete config):

```yaml
optimization:
  learning_rate: 0.0001
output_dir: /storage/Internal_NAS/slurm_workspace/users/hank/experiments/lr-sweep/demo-b-1e-4
```

Preserve all other optimization fields. Use your confirmed label, a fresh
run ID and the same registered path. Run `python -u packages/ltx-trainer/scripts/train.py run.yaml`
inside the job after preparing `run.yaml`. Check resume settings so each job
starts from the intended weights. Never edit the shared YAML in place.

## What happened in the automatic-placement trial

The MCP trial used `intelligart/gpu_training` at
`9fdd494d0a29c025cd2c5dc3d06089ec9e1d90e4`, `anchor1-wan-py312-cu128-v001`,
one GPU, four CPUs and 4 GB host RAM per job. The inline PyTorch exercise
was 100 SGD steps on `x=1..8`, `y=2x`, initial scalar weight zero and MSE.
The command timeout was 120 seconds, not a Slurm allocation limit.

| Job | LR | Submitted | Started / ended (controller time) | Result |
|---|---|---|---|---|
| 591 | 1e-5 | 02:10:17 | 02:10:18 | GPU busy, exit 1 |
| 592 | 1e-4 | 02:10:20 | 02:10:21 | GPU busy, exit 1 |
| 593 | 1e-3 | 02:10:22 | 02:10:24 | GPU busy, exit 1 |

All three had distinct checkouts, logs and output registrations. None requested
a node. Each landed on Server4 GPU 0 and the command's own occupancy check
stopped it before training. The next request arrived **after** the previous
allocation ended. Slurm could reuse the same GPU even though an external
process was still visible to `nvidia-smi`. A job failure does not automatically
exclude the node. Even overlapping jobs can share a multi-GPU server.

This verifies submission and startup only, not parallel training, convergence
or LTX-2. There are no loss values from this attempt. On a busy allocation,
stop and ask the Operator to check occupancy before approving another batch.

## Compare results

Use `list_jobs`, `job_history` and `get_logs` for each ID. Confirm terminal
state and exit code with the Operator; an empty queue or published files are
not proof of success. Compare validation metrics at the same step, elapsed
time and peak memory if recorded. Report GPU model and distinguish training
time from queue time. For other experiments vary one factor at a time:
batch size, seed, LoRA rank, dataset or model. For repeatability, change only
the run ID and output paths.
