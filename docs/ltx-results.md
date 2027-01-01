# LTX-2.5 LoRA sweep and handoff

Jobs 602–605 ran sequentially on Server4 (one A6000, 100G host RAM,
`ltx2`, `intelligart/LTX-2` at `a95ab856bf29407b6b066ede0abe1846050db56c`).
All finished with Slurm exit 0:0. Each used 69 examples, seed 42, batch 1,
1,000 steps and alpha = rank. Two prompts (paper boat and waterwheel) were
sampled at steps 0, 200, 400, 600, 800 and 1000.

| Run | Job | LR | Rank | Last loss | Sampled GPU GB | Weights MB | Elapsed |
|---|---:|---:|---:|---:|---:|---:|---:|
| a | 602 | 1e-4 | 16 | 0.1147 | 28.74 | 214.24 | 33:19 |
| b | 603 | 5e-5 | 16 | 0.1151 | 28.74 | 214.24 | 33:20 |
| c | 604 | 1e-4 | 32 | 0.1151 | 29.42 | 428.15 | 33:19 |
| d | 605 | 5e-5 | 32 | 0.1150 | 29.42 | 428.15 | 33:20 |

Doubling rank doubled trainable parameters (106,954,752 to 213,909,504).
Sampled GPU usage is not a minimum VRAM requirement. A single seed and
last-step training loss do not establish a winner for video quality.

## Retrieve a result

Confirm completion separately from `job_history` publication. For a published
run, open its Output directory on an authorized NAS client or via Remote SSH
and download to a distinct local folder. For example, from a local terminal:

```sh
scp -r USER@HOST:/storage/Internal_NAS/slurm_workspace/users/hank/experiments/ltx2/sweep-20270101-a ./run-a
```

Use the matching base model with `checkpoints/lora_weights_step_01000.safetensors`.
Keep `training_config.yaml` and both `samples/step_001000_*.mp4` files.
The output is group-readable, not a public URL.

## Rebuild the offline comparison

With Node.js and ffprobe on a machine with authorized NAS access:

```sh
mkdir -p dist
node docs/ltx-demo.cjs /storage/Internal_NAS/slurm_workspace/users/hank dist/ltx-demo.html
```

Open the generated file in a browser supporting H.264. The generator checks
200 logged loss samples, 48 videos (512×320, 25 frames) and matching initial
videos. It refuses to overwrite the output. Keep generated media internal;
do not commit the HTML bundle, source clips, logs or checkpoints.
