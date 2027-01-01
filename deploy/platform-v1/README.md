# GPU Platform v1 deployment artifact

Candidate 1.0.3 changes the registration layout. Do not run the historical
1.0.2 rollout against this release. Artifact access is disabled by default.

### Workspace cutover and rollback

1. Obtain approval for the release digest, Server5 downtime and rollback.
   Check all four NAS mounts, free space and UID/GID mapping. Keep old roots.
   Under `/storage/Internal_NAS/slurm_workspace` provision `_system/recovery`
   and `_system/source-cache` for the service owner only, and `shared/venvs`
   for discovery. For each approved user provision `users/<username>` with
   group traversal only, private `runs` and `datasets`, and `logs` and
   `experiments` owned by `hank:slurm-users` with mode 2750 and no extra ACLs.
   Keep parents operator-controlled; do not grant group write or follow links.
2. With `ProtectSystem=strict`, the shipped units alone do **not** grant new
   user writes. Prepare one site drop-in per approved user per service.
   Example for `alice` (replace with the confirmed label, no wildcards):

   ```ini
   # slurm-api.service.d/30-workspace-alice.conf
   [Service]
   ReadWritePaths=/storage/Internal_NAS/slurm_workspace/users/alice/runs /storage/Internal_NAS/slurm_workspace/users/alice/logs
   ReadWritePaths=/storage/Internal_NAS/slurm_workspace/users/alice/experiments
   ```

   ```ini
   # slurm-artifact-publisher.service.d/30-workspace-alice.conf
   [Service]
   ReadWritePaths=/storage/Internal_NAS/slurm_workspace/users/alice/logs /storage/Internal_NAS/slurm_workspace/users/alice/experiments
   ```

   Omit API experiments access if registration is disabled. When enabled,
   include the supplementary group drop-in. Verify effective paths for every
   provisioned user; never grant the entire NAS, workspace or users directory.
3. Pause submissions, drain jobs and publisher, then back up SQLite, unit
   files, overrides, environment, ACLs and release pointer. Verify the archive
   and replace stale release overrides including the VPN ExecStart. Validate
   merged units before reloading and starting API, MCP and publisher/timer.
4. Verify health, guide, old job 551, legacy registration rejection, new
   output permissions and authorized four-node canaries before reopening.
   On failure keep writes paused, drain, preserve new records and restore
   previous units, overrides, settings and release. Never overwrite a newer
   DB or remove either environment. Recheck historical reads and account
   for new submissions before resuming. No Slurm or Munge restart is needed.
The service venv remains 1.0.0; source, package, installed and running versions are separate.
Packaging copies only declared source/deployment inputs, not unrelated local rollout scripts.

此目錄是離線 release 輸入，不是 live `/etc` 設定。`artifact.json` 固定 release、Python、service 與 network boundary；`requirements-service.lock` 僅供獨立 service venv 使用，不得套用至 training venv。

Internal API 綁定 `127.0.0.1:8765`；Owner 核准的 pilot MCP 綁定 controller 的私有位址 `192.168.51.48:8766`。Reverse proxy 範例仍為 loopback-only，留作未來 HTTPS/VPN/SSO gateway 使用。MCP listener 不得改成 `0.0.0.0` 或公開到 Internet。

Owner 另行核准的 VPN Dashboard/API profile 使用兩個 systemd drop-in：`slurm-api-vpn-bind.conf` 將完整 Dashboard/API 綁定至 `192.168.51.48:8765`，`slurm-mcp-vpn-backend.conf` 同步 MCP backend URL。此 profile 保留 submit/cancel routes，只能在已確認的 VPN/private network boundary 內使用；rollback 為移除兩個 drop-in 後重啟 application services。

建立 artifact：

```bash
ARTIFACT_OUTPUT_DIR=/tmp/gpu-platform-artifacts ./scripts/build-platform-v1-artifact.sh
```

此命令只建立 deterministic tar 與 SHA-256，不安裝套件、不寫入 `/etc`、不重啟 service。

部署後的 read-only MCP 驗收：

```bash
bash /opt/gpu-platform/current/deploy/platform-v1/smoke-mcp.sh
```

Artifact delivery is off by default. Before enabling it, review the
[team access boundary and export directory requirements](../../docs/mcp-tool-reference.md#artifact-delivery).
Do not replace an installed 1.0.3 release with a candidate build.

The source smoke check expects guide 1.4.0. For the deployed 1.0.3 release
use `EXPECTED_GUIDE_VERSION=1.2.0`. When deliberately checking an
older 1.0.1 deployment with this script, use `EXPECTED_GUIDE_VERSION=1.0.0`.
This changes only the expected validation version, not server behavior.

Live 操作只能依 `docs/platform-v1-rollout.md`，在完整填寫核准紀錄並取得 Owner approval 後執行。