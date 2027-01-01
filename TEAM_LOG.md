# GPU Platform Team Log

最新紀錄放在最上方。每個 lane 完成或 blocked 時留下可重跑證據；實作者不得自行
將工作標記為 verified。

## 2027-01-02 · Published artifact tools (source only)

- Added four MCP tools and gated HTTP handlers. No live service changes; ZIP tests use a temporary directory.
- Recheck: `PYTHONPATH=.:tests python -m unittest discover -s tests`, `./scripts/validate-wave-workflow.sh`, `./scripts/validate-deployment-config.sh`.
- [Operator prerequisites and limits](docs/mcp-tool-reference.md#artifact-delivery). Candidate guide 1.4.0 is independent of the installed version.

## 2027-01-02 · LTX-2.5 experiment delivery

- Jobs 602–605: four completed runs, 48 clips, 200 loss samples. [Results and rebuild command](docs/ltx-results.md).
- Validation: `git diff --check`, `./scripts/validate-wave-workflow.sh` and the offline rebuild. No generated bundle or weights in Git.

## 2027-01-01 · MCP learning rate sweep (controller time)

- No node requested. Jobs 591 (`97339205726c40bda12a5216750f0919`), 592 (`f962e54ad65d4edbbdaa0627f4dfbafe`) and 593 (`3e6f5c32d082436c99b396b0277b5439`) all failed before training on busy Server4 GPU 0. No retry, deployment or training metrics.
- See [trial and commands](docs/training-user-pack/learning-rate-sweep.md). Check `get_logs` for each ID and `scontrol show job 591` (repeat for 592 and 593 while retained). Offline: `PYTHONPATH=.:tests python -m unittest discover -s tests`.

## 2026-12-24 01:06 +0800 · Copilot · Server5 workspace cutover

- Owner approved service-first deployment with v001 and labels `hank`, `mcpdemo`, `alice`, `wolfyt`. Release 1.0.3 SHA-256 `5c80cd6693342011c715b385b42d592594089f5e2418584a70994bd334166fb7`; previous 1.0.2 units, pointer and checked SQLite snapshot in `/opt/gpu-platform/backups/workspace-103`. No push, GPU submission, v002 build or legacy removal.
- Empty queue after shutdown; checked four-node traversal, group access, outsider denial and old output rejection directly in the staged validator. Historical job 551 log digest matched after switch. Check `curl -fsS http://192.168.51.48:8765/health`, `bash /opt/gpu-platform/current/deploy/platform-v1/smoke-mcp.sh`, `systemctl show slurm-api slurm-artifact-publisher -p Result -p ReadWritePaths`. MCP discovery confirmed both v001 names and guide 1.2.0.

## 2026-12-23T16:53Z · Copilot · Workspace migration candidate

- `unify-slurm-workspace-layout` 1.1–3.2: local integration on `feature/unify-slurm-workspace-layout` from `279c5b35`. No GitHub mutation or rollout.
- Offline checks: `PYTHONPATH=.:tests python -m unittest discover -s tests` with the locked service environment, `./scripts/validate-deployment-config.sh`, `git diff --check`, `./scripts/validate-wave-workflow.sh`, `openspec validate unify-slurm-workspace-layout --strict`.
- Confirm per-user systemd write paths and NAS permissions before cutover. Keep 1.0.2, legacy roots and v001 available. No real jobs or data migration in this lane.

## 2026-12-23T16:23Z · Copilot · NAS startup directory and venv discovery

- Source only: generated jobs pass their prepared NAS run path to `sbatch --chdir`;
  custom scripts retain their own working directory. Discovery skips `_` names.
- Offline validation: `PYTHONPATH=.:tests /opt/gpu-platform/venvs/1.0.0/bin/python -B -m unittest -v test_submission_artifacts test_legacy_http.VenvDiscoveryTests` passed 4 tests.
- No rollout or new jobs. After approved deployment, check worker startup logs
  for `couldn't chdir` and confirm `list_venvs` still diagnoses incomplete public environments.

## 2026-12-18 · GitHub Copilot · Both production canaries passed; independent review pending

- Separately approved nonzero canary563, submissionaa9900528c0e497fba3e8a61f0cf569b, was submitted exactly once through MCP after the Operator's exit7 monitor was ready and PID2183240/age24s, checksum, unused output and empty target queue/GPU were confirmed. Scope remained Server5/audit mcpdemo/shared-hank/service venv1.0.0/1GPU/4CPU/4G/45s command plus5s grace.
- MCP exact log /storage/Internal_NAS/logs/mcpdemo/aa9900528c0e497fba3e8a61f0cf569b/slurm_563.out records PRIVATE_MODE600, expected exit7 and SHA1877d19a786c26dd4ecba50efe26773b80a8bf61e0d09ec4b906f45247669077. Read-only scontrol independently confirms FAILED/NonZeroExitCode/7:0, no restart, correct resources/node, actual allocation TimeLimit08:00:00. No completion-marker file, EXIT trap or resubmission was used.
- Operator returned full exit7 account acceptance: first actual read12.295s, mcpdemo log/checkpoint12.372s, wolfyt12.428s and all final checks12.503s from before writing. Both accounts' append/create operations and nobody's reads were actually denied; hash, directory2750/file640 and scope were unchanged. This complements success562's COMPLETED/0:0 and12.421s first read/12.626s final acceptance.
- The pasted terminal transcript also contains an earlier manual invocation of the job-content command. It stopped at its first redirection because the MCP-reserved output did not exist; set-e prevented subsequent commands and no fixture was created. That failed manual attempt is not MCP validation evidence. Approval examples are job content for the MCP tool, not commands to paste into a terminal.
- Final independent read-only checks at2026-12-18T05:21:32Z: jobs551/562/563 all currently published, both canary hashes and all four original legacy hashes match, runtime modules/configuration/legacy identities/protected NAS paths match. API/MCP1469509/1469525 and Slurm/Munge2025483/1938/1208 unchanged; publisher timer active, last pass success, both account monitors exited, queue empty. Actual client list_venvs still excludes the broken environment.
- Task5.5 complete,17/18. Functional remediation is fixed, pending independent reporter/reviewer acceptance5.6; no self-verified/archive claim. Reviewer instructions and exact hashes/logs are in docs/artifact-access-rollout.md section5. ISSUES.md has only a change cross-reference, not invented local issue3/4 or GitHub numbers. Rerun MCP get_logs for562/563, list_venvs/list_jobs, exact checkpoint sha256sum and scontrol show job while retained. Do not resubmit jobs or replay create-only monitors. New venv-builder change remains planning-only.

## 2026-12-18 · GitHub Copilot · Success canary562 passed actual-account acceptance

- The secure sudo prompt returned no password, so that monitor attempt did not execute and no job was submitted. The Owner then manually started the same pinned monitor; its readiness and live PID1699703 were confirmed before exactly one MCP submission. No sudo retry, raw HTTP or local job fallback occurred.
- Job562, submission65fc587d005f4c5bb5f93cc988f10f5f, ran on ia-ai-server-5 with audit mcpdemo, shared-hank execution, service venv1.0.0,1GPU/4CPU/4G. MCP log and read-only scontrol show COMPLETED/0:0, no restart, initial fixture mode600. Actual allocation TimeLimit remained08:00:00;45s+5s was the approved command timeout, not an allocation change.
- Exact log: /storage/Internal_NAS/logs/mcpdemo/65fc587d005f4c5bb5f93cc988f10f5f/slurm_562.out. Output: experiments/mcpdemo/issue3-canary-20261217-01-success. Source commit:c3a0a5538b62988d151e9d9733f5275b55a202e8. Checkpoint SHA256:86850decb66a94d2ad6841747ffffdc2c1892c2d466465cfe161dd2ef2ec83aa.
- Owner returned the full CANARY_ACCOUNT_ACCEPTANCE_PASSED output: actual first read12.421s, mcpdemo log/checkpoint12.493s, wolfyt12.550s, all final checks12.626s measured conservatively from before writing. Both ordinary members' real append/create attempts were denied, nobody's real log/checkpoint reads were denied, checksum/scope/owner1004/group22000/directory2750/file640 matched.
- The fresh mcpdemo login check completed before the monitor-ready banner, closing task5.2. Independent read-only recheck at2026-12-18T02:43:28Z confirms the same bytes and current published status, with an empty queue/Server5 compute list. Tasks16/18;5.5 remains incomplete until a separately approved exit7 canary, and5.6 remains independent reporter/reviewer acceptance.
- Rerunnable evidence: MCP get_logs(job_id="562"), list_jobs(username=""), job_history(limit=5); `scontrol show job -o 562`; checkpoint sha256sum and exact paths above. Do not resubmit or rerun the create-only monitor against the reserved success output. The exit7 output remains unused and has not been approved/submitted. No service/group/Slurm/Munge/legacy changes, fixed/verified or archive claim.

## 2026-12-17 · GitHub Copilot · Artifact access active; first canary explicitly approved

- The Owner's registered-resume execution started2026-12-15T22:26:27Z and returned ARTIFACT_ACCESS_READY in97 seconds: feature1, job551, adoption_repeated0, one proven-settled MCP shutdown warning, backup /opt/gpu-platform/backups/issue3-artifact-activation-20261214-retry1. Fresh mcpdemo/wolfyt read/hash checks and actual nobody denials passed. No training/adoption/Slurm/Munge restart occurred.
- Independent read-only checks on12/15 and again12/17 confirm API/MCP1469509/1469525 run1.0.2/Python3.10 with group22000, API write scope adds only experiments, timer is active and the last publisher pass succeeded. Job551 is registered/currently published; four content hashes and all pinned legacy inodes/attributes match. Original Slurm/Munge2025483/1938/1208 and protected NAS roots/runs/cache/venvs are unchanged.
- Rerunnable evidence: MCP list_jobs, gpu_status and cluster_info; `systemctl show slurm-api.service slurm-mcp.service slurm-artifact-publisher.timer slurmctld.service slurmd.service munge.service -p Id -p ActiveState -p MainPID`; the read-only verify_baselines/legacy_inventory/verify_history_row functions in the pinned session helper. Do not rerun either deployment entry point.
- Tasks5.3/5.4 are now recorded complete,15/18. Task5.2 retains its direct-login check until the new bounded probe runs; canaries and independent reporter/reviewer acceptance remain pending. The previous pending-execution entry is historical, not the current deployed state.
- Owner explicitly approved exactly one successful MCP canary on Server5, audit mcpdemo, service venv1.0.0,1GPU/4CPU/4G,45-second command timeout plus5-second termination grace. Fresh output is experiments/mcpdemo/issue3-canary-20261217-01-success. Only a tiny private checkpoint is written; no model/CUDA/package installation. Approval includes secure sudo launch of the bounded fresh-account monitor before submission, fixture append/create denial tests and cancellation of only this new job on the stated limits. Exit7 requires another approval.
- Prepared session-only issue3-canary-accounts.sh, SHA45554f26eb81ddce707dda20fb97bd7eb969285d0577c85d3581baa22ed585cb. Four offline cases pass, including the exact60-second boundary/one-nanosecond-over failure and real nonprivileged Bash denial. Rerun `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-canary-probe-tests.sh`. No canary or sudo monitor has executed at this entry; no verified/archive claim.

## 2026-12-15 · GitHub Copilot · Issue 3 activation rolled back; registered-resume retry gated

- The Owner manually executed the separately approved Server5-only activation at 21:11:13Z. Job551 adoption persisted, the non-root publisher succeeded, and fresh mcpdemo/wolfyt processes read and hashed all four approved legacy files without sudo/docker. Nobody's actual file read was denied. No new job or Slurm/Munge restart occurred.
- Our transaction incorrectly expected `head:` instead of the actual `/usr/bin/head:` diagnostic, treating the successful denial check as failure. Rollback then inspected the new processes before waiting for application readiness and reported incomplete. These were deployment-validation bugs, not checkpoint corruption or a failed access-denial policy.
- Independent read-only checks at21:17Z confirm rollback settled: API/MCP PIDs1365592/1365602 are healthy1.0.2/flag0; publisher units/configuration are absent; original legacy group27/modes, all four hashes, protected paths and Slurm/Munge PIDs match. Phase-one group22000/bases remain. Current-conversation MCP discovery/history/empty-queue calls also succeed. Ordinary legacy access is not currently enabled.
- The ready job551 manifest and additive SQLite mapping are retained; history explicitly reports registered=true/access=disabled. Do not replay adoption, preparation or the original activation command. The first activation backup remains protected at /opt/gpu-platform/backups/issue3-artifact-activation-20261214.
- Corrected shared helper SHA256 is6e1892bebfee66e5d13bd48c56cde546be7ac64c3479045ade668d3898a5ce97. It now tests the actual GNU head diagnostic, waits for HTTP/listener readiness before PID/interpreter checks, and records the outsider phase accurately. Rerun `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access-tests.sh && bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-retry-tests.sh`: twelve shared and four retry cases pass; expected negative cases print errors.
- New session-only issue3-activate-access-retry.sh preserves the sole existing registration, validates its pinned identities and public history, and uses an exclusive new backup ending activation-20261214-retry1. It reconciles, never re-adopts or rewrites the job row. SHA256:6c109c3a6660fc48e942a6571dd6f5e5fe0843e291008805f51a01eee634b72f. Public rerunnable preflight: `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access-retry.sh 470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0 --check-only`; four rosters, hashes, restored inventory, retained metadata/history and offline units pass. Protected original-adoption evidence and fresh-group helper checks remain explicitly Operator-only.
- Task5.1 is complete because the exact plan, accounts and first execution were approved; overall13/18. Tasks5.2–5.4 remain unchecked after rollback. The Owner subsequently approved the new Server5-only15-minute manual retry window, including rollback; Operator execution/output is pending. Canaries and independent reporter/reviewer acceptance remain separately gated; neither issue3 nor the whole change is fixed/verified.

## 2026-12-14 · GitHub Copilot · Issue 3 activation transaction prepared, not executed

- Prepared session-only issue3-activate-access.sh for the proposed Server5 Operator-manual phase two. It pins the approved archive, installed inputs, current application PIDs, four group rosters, bases and all eleven pre-existing legacy paths; rejects any existing registration or unexpected drop-in; requires an idle queue/Server5 GPU and protected phase-one evidence before changes.
- The new API drop-in explicitly loads the shared flag file: the retained live base unit has no EnvironmentFile. The publisher runs non-root and is checked before API/MCP admission. The transaction preserves release1.0.2, retains additive/adoption metadata, backs up the stopped SQLite database/sidecars, and reserves seven of the fifteen minutes for bounded rollback. No Slurm/Munge restart, worker mutation or canary is included.
- Rerunnable validation: `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access-tests.sh` passed ten offline guard/rollback cases. Negative tests deliberately print errors. Public `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access.sh 470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0 --check-only` passed all four rosters, exact content/inventory checks and offline unit parsing. Protected-backup contents and fresh-account helper checks are explicitly deferred to the Operator, not claimed as already tested.
- Offline parsing first caught a missing newline in the temporary concatenation of the unchanged live base unit and its drop-ins. The assembler now adds file boundaries and rejects unexpected diagnostics; no live unit was edited. Only the previously disclosed host netplan permission and snapd RestartMode warnings remain.
- Helper SHA256 at validation: f9300ca430f4cdb6635af2eab7c657bdf9284a9d552cf293edc3b60c8b98294a. Await explicit phase-two authorization and Operator execution. Feature remains0, job551 remains unadopted, publisher is absent, source progress remains12/18.

## 2026-12-14T17:37Z · GitHub Copilot · Issue 3 preparation executed; activation still gated

- The Owner manually executed issue3-prepare-access.sh and returned PREPARATION_READY: GID 22000 on four nodes, two NAS bases prepared, protected backup /opt/gpu-platform/backups/issue3-artifact-access-20261214. The real NAS attribute roundtrip passed and its temporary fixture was removed. The first attempt omitted the checksum argument and exited at the entry guard, before changes; the corrected single-line invocation succeeded. Do not rerun preparation.
- Independent read-only checks confirm exact approved per-node membership and logs/experiments owner1004/group22000/mode2750 with unchanged inodes and base-only POSIX ACLs. Fresh worker SSH sessions acquire group22000; Server5 NSS lists mcpdemo in only its original group1013 plus22000, and wolfyt in10000 plus22000. The existing Copilot process still has its old supplementary groups; a Server5 self-SSH attempt was denied, so this is not claimed as a fresh mcpdemo login/access test. No SSH/authentication configuration was changed.
- The four legacy hashes match. API/MCP PIDs remain2933149/2933269 in1.0.2, feature0, publisher absent. Slurm/Munge PIDs2025483/1938/1208 and NAS root/slurm-runs/source-cache/venv attributes are unchanged. MCP queue is empty; other nodes' manual GPU workloads remain running and are excluded from acceptance.
- The returned job551 adoption dry-run pins filesystem nfs:v4:c0a833b2:801:ed6bc2de74d3c96b:0, device91, log inode1267613767 and output inode942911552, submission6609fbf437574848950a0bb0a498c875. Registration/apply and historical-file publication have not run.
- Proposed next approval is Server5-only, Operator-manual, 15 minutes including rollback: pin/adopt only job551; publish its exact roots and four necessary ancestors; install the publisher service/timer, non-secret flag file and an explicit API EnvironmentFile/group/experiments drop-in; restart only API/MCP after publisher readiness. Read-only account acceptance uses fresh mcpdemo/wolfyt and denial by nobody. No new job is included; canaries require separate exact approvals.
- Rerunnable read-only evidence: `getent group slurm-users`; `id mcpdemo`; `stat -c '%u:%g:%a:%d:%i:%n' /storage/Internal_NAS/logs /storage/Internal_NAS/experiments`; `systemctl show slurm-api.service slurm-mcp.service slurmctld.service slurmd.service munge.service -p Id -p ActiveState -p MainPID`; legacy SHA256 checks in docs/artifact-access-rollout.md; approved worker SSH `id` and `getent group slurm-users`; MCP `list_jobs(username="")` and `gpu_status`. Source remains12/18 pending the complete phase-two plan/approval and real-account checks; issue3 is not fixed/verified.

## 2026-12-14 · GitHub Copilot · Issue 3 phase-one scope approved; guarded Operator script ready

- Owner requested issue 3 completion and acceptance, explicitly accepted the existing shared-hank/cross-node UID-owner risk, and approved readers hank, mcpdemo, jeff, ken, lemono, ryan, wolfy, yptsai, ian.lin, jin, kimbo, victoria, wolfyt and yujong. No UID migration or sudo/docker additions are authorized.
- Fresh four-node read-only checks: GID 22000 and slurm-users are absent everywhere. Server5 has all 14 readers; Server4/Server6 lack mcpdemo/jeff/victoria; 5090 lacks mcpdemo/jeff. Only the existing per-node accounts will be added; no missing account will be created. All nodes see the same NAS log/experiment inodes. Legacy job 551's four content hashes still match.
- Owner separately approved Operator-manual phase one and confirmed current manual workloads do not depend on the old logs/experiments permissions. Scope: group setup on the four approved nodes; root-only backup at /opt/gpu-platform/backups/issue3-artifact-access-20261214; a temporary NAS attribute-roundtrip fixture; only logs/experiments base group/mode to 22000/2750; diagnose and job 551 adoption dry-run. No service restart, publisher/flag activation, adoption apply or job is included.
- Prepared session script issue3-prepare-access.sh checks source/release/content/identity/NSS/queue before changes, uses the Operator's terminal for each worker sudo prompt, refuses existing group/backup state, saves exact legacy attributes and identities, tests real NAS restoration, and restores base attributes on failure only when pinned identities still match. Partial groups/evidence are retained for inspection, not blindly deleted/replayed.
- Rerunnable validation: `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-prepare-access-tests.sh` passed seven focused guard cases; expected negative cases print explicit errors. `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-prepare-access.sh 470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0 --check-only` passed all four nodes and the seven-entry legacy tree without mutations.
- No production group/NAS change has run yet. Await Operator execution and the returned dry-run before approving phase two. Source progress stays 12/18; neither issue 3 nor real-account acceptance is claimed complete.

## 2026-12-14T07:08Z · GitHub Copilot · Copilot MCP client connection restored

- The client process retried discovery/initialization at 06:50:36–37Z during the approved MCP outage; this session entered failed state before the new server became ready. Later calls failed immediately, while fresh Server5 protocol calls worked. The configured HTTP endpoint was correct; no endpoint/proxy/config change was required.
- Owner stopped then started slurmGpuCluster for the intended Copilot session through the VS Code MCP controls. Current-session MCP `get_onboarding_guide`, `list_venvs`, `cluster_info`, `job_history(limit=5)` and `list_jobs(username="")` now all succeed. These same read-only tool calls are the rerunnable connectivity check; no shell/HTTP substitute is being used as client acceptance.
- Guide 1.1.0 is served; three venvs remain available and the incomplete my-project-py310-cu128-v001 remains excluded. Queue is empty. This does not establish worker/package/CUDA compatibility or post-upgrade job submission.
- API/MCP PIDs remain 2933149/2933269; Slurm/Munge remain 2025483/1938/1208, all active. Client reconnection did not restart platform/Slurm services or submit/cancel a job.
- Issue 4 filtering is deployed and current-client read-only acceptance passes. Issue 3 remains gated, publisher/flag remain off, source progress stays 12/18 and independent full acceptance is outstanding. The new venv creation workflow is still planning-only.

## 2026-12-14T06:55Z · GitHub Copilot · Venv-only 1.0.2 deployed; server checks pass; editor MCP reconnect pending

- Owner executed the corrected Server5-only transaction at 06:49:15Z. It reported `DEPLOYMENT_READY` after 94 seconds, zero transaction warnings, preserved history identities, three available venvs and one excluded incomplete environment. Startup connection-refused messages were followed by successful readiness retries, not final failures.
- Independent read-only checks: current and both actual process working directories are release 1.0.2, API/MCP PIDs 2933149/2933269 execute `/usr/bin/python3.10`, API health is ok/version 1.0.2, and all four runtime module hashes match the approved 470ff708... archive. Both release overrides are loaded. Protected Slurm/Munge PIDs remain 2025483/1938/1208; no active Slurm jobs were listed.
- Fresh server-side MCP initialization plus onboarding, list_venvs, cluster_info and job_history calls passed. Available: comfyui, ltx2, yujong. Excluded: my-project-py310-cu128-v001, missing/broken bin/activate. No interpreter/package/GPU compatibility or new training acceptance is inferred from this static listing.
- The current editor-session MCP connector still fails initialization. A fresh request from Server5 succeeds, so server readiness is established but this editor's connectivity and post-upgrade submission are not verified; the network/client root cause is not established. Reconnect the client before claiming end-to-end availability. No new job was submitted.
- No new live service was added: the existing API/MCP were upgraded. Publisher service/timer remain not-found/inactive, API process explicitly has GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED=0, and API write paths exclude experiments/venvs. Issue 3, identity/groups/NAS permissions and job 551 access are not resolved by this cutover.
- Backups retained: original issue34-venv-only-1.0.2 plus the new root-only issue34-venv-only-1.0.2-retry1. Do not rerun either deployment transaction. Rerunnable read-only checks: `readlink -f /opt/gpu-platform/current`; `systemctl show slurm-api.service slurm-mcp.service slurmctld.service slurmd.service munge.service -p Id -p ActiveState -p MainPID -p WorkingDirectory -p DropInPaths -p ReadWritePaths`; after client reconnection, MCP `get_onboarding_guide`, `list_venvs`, `cluster_info`, `job_history(limit=5)`.
- Source progress remains 12/18: task 5.4 also requires publisher/group/flag readiness and cannot be checked for a venv-only deployment. No verified/archive claim. The separate venv-builder change is planning-complete, not implemented.

## 2026-12-14T06:43Z · GitHub Copilot · Venv-only cutover failed; old services recovered; corrected retry prepared

- Owner manually ran the approved transaction. Cutover started at 05:34:49Z; its 30-second combined stop timed out and the rollback reported incomplete. The deployment script's wait design was incorrect: MCP logged waiting for connections at 05:34:50Z; systemd allows 90 seconds and the old MCP restarted at 05:36:20Z.
- Read-only recovery evidence: API PID 6111 never restarted; MCP PID 2852802 and API both run 1.0.1 under Python 3.10. Current/health are 1.0.1, original drop-ins only, no pending systemd jobs; Slurm/Munge PIDs remain 2025483/1938/1208. Full read-only MCP protocol/guide checks passed. The root-owned 1.0.2 directory and original root-only backup exist, but neither new override is installed; candidate API startup/database migration was not reached.
- Owner separately approved preparing a corrected Server5-only retry for the same 470ff708... artifact: a 15-minute execution window including rollback, expected MCP connection interruption 90–120 seconds, manual terminal execution, feature off, no jobs/UID/groups/NAS permissions/Slurm/Munge changes. No retry has been executed.
- Corrected session transaction: ordered 105-second per-unit stops covering the observed 90-second systemd budget, actual stopped-state checks, health-based recovery without stopping an unchanged API, explicit query errors, bounded rollback reserve, a new exclusive retry1 backup, and full verification before reusing the existing release. Original backup/release are not overwritten.
- Validation: `bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue34-venv-retry-tests.sh` passed seven focused cases; the earlier inline harness had a stderr-capture assertion error, corrected in this persistent runner. `bash <prepared-retry-script> 470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0 --check-only` passed, including every installed archive file (17), ownership/types, live inputs, health/Dashboard and legacy MCP protocol. No service changes occurred during those checks.
- Retry script SHA256: `e5968307995537758ca1c1b432dda70ac5df4b2d6282ca3d5867d3ab3aa0e13e`. Issue 4 remains not active; issue 3 still needs its separate identity/permission/acceptance gates; source progress remains 12/18. Do not rerun the original deployment command.
- Separate request: `add-agent-venv-build-workflow` plans guideline plus a standard CLI, with no MCP creation tool or live creation authorization. Planning does not establish an implemented guideline/builder or complete either production issue.

## 2026-12-12T15:31Z · GitHub Copilot · Renewed rollout authorization blocked before execution

- Owner explicitly renewed the same Server5-only scope and secure sudo prompt. The prompt again completed without a password, so the administrative transaction did not start. Do not retry automatically; await operator-manual execution or a pause decision.
- Read-only confirmation: current/health remain 1.0.1, API/MCP remain active with PIDs 6111/6112, and Slurm/Munge PIDs remain 2025483/1938/1208. The 1.0.2 release, protected backup and both new overrides are absent. No service interruption, migration or permission change occurred.
- The prepared transaction now checks the exit status of each squeue read before testing whether its result is empty; a query failure cannot be mistaken for an idle cluster. Bash syntax and offline unit parsing passed. The approved artifact is unchanged, SHA256 `470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0`.
- Rerunnable read-only checks: `readlink -f /opt/gpu-platform/current` and `systemctl show slurm-api.service slurm-mcp.service slurmctld.service slurmd.service munge.service -p Id -p ActiveState -p MainPID -p DropInPaths`. Progress remains 12/18; neither production issue is claimed complete or verified.

## 2026-12-12T06:20Z · GitHub Copilot · Venv-only rollout prepared; administrative execution not started

- Scope: Owner approved Server5-only venv deployment, artifact feature off, two release overrides/current pointer and API/MCP-only interruption/rollback; no jobs, UID/group/NAS/Slurm/Munge/venv/firewall changes.
- Preparation caught a coupled smoke-script bug: checks still expected guide 1.0.0. Updated to 1.1.0 with explicit EXPECTED_GUIDE_VERSION for legacy validation. `EXPECTED_GUIDE_VERSION=1.0.0 bash deploy/platform-v1/smoke-mcp.sh` passed the unchanged live 1.0.1 tool/resource/prompt protocol; Bash syntax and staged units parsed successfully.
- Final candidate SHA256: `470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0`, separately approved after the checksum change. Repeat builds match; all four Python runtime modules remain byte-identical to MCP job 561's 68-test snapshot. The final change is confined to the Bash smoke script and deployment README.
- Blocker: the `sudo -A` secure authorization was not completed, so the administrative script never ran. No automatic retry. Fresh read-only checks show current/health 1.0.1, original API/MCP PIDs 6111/6112, original drop-ins only; new release, backup and both overrides are absent. No outage or additive database migration occurred.
- Rerun after new explicit authorization/window: verify the approved artifact checksum, `bash -n` the prepared transaction and use sudo -A. Readiness is Dashboard/health/version/process checks, venv available/excluded diagnostics, preserved history/write scope/protected-daemon PIDs, feature=0 and the corrected packaged MCP smoke. The prepared transaction includes rollback to 1.0.1, never Slurm/Munge restart.
- Status: source 12/18; issue 4 not yet active in production, issue 3 still gated on identity/permissions/acceptance. Test budgets remain consumed. No fixed/verified claim, commit/push or archive.

## 2026-12-12T05:33Z · GitHub Copilot · Artifact recovery validated; production still gated

- Change: `fix-venv-discovery-and-job-artifact-access`, branch `fix/venv-artifact-access`, gpu_training only. Source progress 12/18; no Dashboard, UID migration, account/group/NAS changes, adoption, deployment, commit/push or archive.
- Fix: schema 2 persists filesystem ID plus inode rather than treating client-local st_dev as durable identity. Linux NFS identity includes kernel server/port/volume FSID; local filesystems require a nonzero kernel FSID. Every walk still uses its current descriptor's device, owner and no-follow checks. Unknown/old identities fail explicitly; Operator adoption pins filesystem ID, device and inode under the registration lock.
- Validation: MCP job 559 reproduced both pre-fix remount/replacement regressions. Job 560 passed 67/68 tests but had one new fixture-isolation error; corrected and obtained explicit approval for one more job. Job 561 passed all 68 tests in 2.341s, TEST_EXIT_CODE=0, Slurm COMPLETED/0:0, including SDK/clean packaging and the original venv/0600/access/recovery cases.
- Exact final log: `/storage/Internal_NAS/logs/hank/33811fb2da33432896a6e1a2a82ab30d/slurm_561.out`; source snapshot SHA256 `4921e1da0f87ab55e3482edab85c1e8a026afdfa90a386ec134b255009ebd8dd`. Rerun only under a new authorized MCP allocation: `PYTHONPATH=.:tests python -m unittest -v test_legacy_http test_mcp_submission test_submission_api test_submission_repository test_submission_artifacts test_artifact_access test_onboarding test_onboarding_protocol test_onboarding_packaging`.
- Actual NAS: job 561 read-only descriptor probes returned the expected same NFS identity for logs/experiments. No real remount/reboot or ordinary-account permission acceptance was performed. Job 551 log/config/checkpoint SHA256 values still match the preflight baselines.
- Candidate: repeat builds compare equal, checksum verifies and runtime modules match the final test snapshot. New uninstalled 1.0.2 SHA256 `a84ac78c2462bbbb238c8fbc2470779ecfb9bf6623a763bef3c0d7e7097e4a2d` supersedes the earlier uninstalled candidate. Rerun: `ARTIFACT_OUTPUT_DIR=<new-directory> ./scripts/build-platform-v1-artifact.sh`; static gates `git diff --check && ./scripts/validate-wave-workflow.sh && openspec validate fix-venv-discovery-and-job-artifact-access --strict && ./scripts/validate-deployment-config.sh` (Node 20 PATH). Deployment parser has only the previously disclosed host netplan/snapd warnings; Pylance reports no errors, only existing hints.
- Budget: original four jobs, two additional jobs and the separately approved rerun are consumed. MCP exposes no Slurm TimeLimit argument; tests/probe were bounded by command timeout 600s, not an altered allocation header. Completed test temporary trees and the duplicate package tree were cleaned.
- Live: current/release and API/MCP PIDs remain 1.0.1 / 6111 / 6112. Cross-node owner-UID collision remains a separate production gate. A controller-only venv deployment with artifact flag off can be considered independently, but needs explicit window/backup/rollback approval; it would not complete issue 3 or the full production lane.

## 2026-12-11T23:02Z · GitHub Copilot · Read-only artifact rollout preflight blocked

- Change: `fix-venv-discovery-and-job-artifact-access`, gpu_training; Owner approved read-only checks on Server5, Server4, Server6 and 5090, using existing trusted SSH. No sudo, Python execution, submission, account/group/NAS changes, adoption or service restart.
- Identity blocker: local hank UID/GID values are 1004/1004, 1011/1011, 1003/1003 and 1014/1014. NAS owner UID 1004 maps to another existing local account on each worker; names omitted. A new group cannot resolve owner-identity collisions. Actual worker job credentials remain unproven, and no UID migration or owner-check relaxation is authorized.
- Recovery blocker: the same NFS volume FSID has different client-local device numbers; statfs reports ID zero. Candidate root records bind persistent identity and traversal to st_dev, so legitimate controller remount device changes would block recovery. Reopened task 3.2; progress 11/18. The 63 passing tests remain evidence for the original snapshot, not remount recovery; additional MCP test budget is required before a revised artifact can be validated.
- Legacy evidence: job 551 submission/log metadata, actual training log and saved configuration agree on `experiments/mcpdemo/ltx2/20261210-lora5/run`. Its safetensors checkpoint is 0600, not just a fixture. Exact root attributes, ACL observations and log/config/checkpoint SHA256 baselines are recorded in `docs/artifact-access-rollout.md`; no adoption was run.
- Live evidence: API/MCP still active at 1.0.1, PIDs 6111/6112, effective UID/GID 1004 and no artifact group. All four nodes lack slurm-users and currently have no GID 22000 mapping; availability is not approval/reservation. Empty `squeue` snapshot does not establish manual GPU idleness or a future cutover window.
- Rerun: `id -u hank; id -g hank; stat -c '%u %g %a %d %i %n' /storage/Internal_NAS/logs /storage/Internal_NAS/experiments; awk 'NR == 1 {print; next} {print "device=" $4, "nfs_fsid=" $5}' /proc/fs/nfsfs/volumes`. Exact legacy checksum/config checks are in the runbook. One stale documented `/opt/slurm-21.08.5/bin/squeue` path was absent; resolved and successfully used the actual `/usr/bin/squeue`, without inferring daemon version.
- Pending: Owner risk/scope decision, remount-recovery fix/test authorization, intended reader/member list, NAS ACL restoration/backups, outsider identity and maintenance/canary approvals. Only the reporter/reviewer may mark verified.

## 2026-12-10T00:24Z · GitHub Copilot · Venv discovery and registered-artifact candidate

- Change: `fix-venv-discovery-and-job-artifact-access`, branch `fix/venv-artifact-access`, gpu_training only; source tasks 12/18, production/reviewer tasks blocked. Unrelated worktree changes preserved.
- Candidate: artifact 1.0.2, guide 1.1.0, unchanged service venv 1.0.0. Static venv filtering, optional output_dir, durable exclusive reservations/recovery, descriptor-based non-root publisher and gated service/timer. Shared-hank identity is unchanged; no automatic output adapter or job-ID allocation.
- Validation: MCP job 555 passed 27 focused tests. Job 556 had two failures; after correction, job 558 passed all 63 selected tests, including 100 private-file publication, unsafe inode/ACL refusal, legacy metadata binding, real SDK and reproducible clean packaging. Final source snapshot SHA256: `9fd77fac0e4d8d07db4dd80e0c53503b8ccb36cf2d488d35ddd05a1b0a728215`.
- Exact final log: `/storage/Internal_NAS/logs/hank/3fca0c16b32043ce8ce09b83393bbcd7/slurm_558.out`. Rerun through an explicitly authorized MCP allocation: `PYTHONPATH=.:tests python -m unittest -v test_legacy_http test_mcp_submission test_submission_api test_submission_repository test_submission_artifacts test_artifact_access test_onboarding test_onboarding_protocol test_onboarding_packaging`.
- Static gates: `git diff --check && ./scripts/validate-wave-workflow.sh && openspec validate fix-venv-discovery-and-job-artifact-access --strict && ./scripts/validate-deployment-config.sh` (Node 20 PATH), plus new-file whitespace/shell syntax. Wave: zero errors/warnings. Deployment parser still emits the pre-existing host netplan permission/snapd RestartMode warnings.
- Incident: an accidental `true` job 557 omitted approved node/resource options. Cancellation was requested/accepted; its worker4 log shows the service-venv guard stopped before the command. Disclosed to Owner and counted against the four-job budget, now exhausted.
- Gates: no group/NAS permission/ACL migration, job 551 adoption, production canary, service switch/restart, commit/push or archive. Feature defaults off. Actual ordinary-account/outsider access is not established by fixture mode checks. See `docs/artifact-access-rollout.md`; only the reporter/reviewer may mark verified.

## 2026-10-21T01:42Z · GitHub Copilot · HTTP/onboarding 封裝與文件整理

- Change / scope：`add-mcp-self-service-onboarding` 與既有 HTTP 相容性；target repo `gpu_training`。保留 API/MCP Python source 與其他 worktree 變更，只更新相關文件、tasks 與 read-only smoke。
- Result：修正「尚未部署／training 未跑通／SDK 修正未重跑」的過時目前狀態；保留 job 535 的歷史失敗。重新讀取 jobs 536–538 exact logs，確認後續 protocol／clean-artifact tests 通過；tasks 依證據更新 8/9，獨立 reviewer 3.3 未勾選、非 verified。
- Files：`MCP_GUIDE.md`、HTTP/integration/user guides、`docs/training-user-pack/`、`docs/onboarding-implementation-evidence.md`、1.0.1 部署歷史、onboarding OpenSpec artifacts、`deploy/platform-v1/smoke-mcp.sh`。證據文件保存三組待確認 commit scope。
- Validation：`git diff --check && bash scripts/lint-agent-integrations.sh && bash scripts/validate-wave-workflow.sh && openspec validate add-mcp-self-service-onboarding --strict && bash scripts/validate-deployment-config.sh` 通過（Node 20 PATH）；Wave 0 errors/0 warnings。Shell syntax 通過；systemd parser 僅既存 netplan/snapd warnings。
- Validation：`bash deploy/platform-v1/smoke-mcp.sh` 通過，補強實際 resource read/prompt get，不只 discovery；兩次 temporary artifact `cmp` 相同，三個 packaged Python modules 與 source 相同。14 份文件／38 個 local links／8 個 JSON examples 檢查通過，更新文件未含 private endpoint literal；不是全面 secret audit。
- Notes：本次沒有執行 Python tests、CUDA/model、submit/cancel、部署/restart、帳號/ACL/Slurm config 變更、stage/commit/push。API/MCP active，三個 source 與 installed checksums 一致。Job 545 是已完成的五步 LTX-2.5 training，不取代 curl/default-venv/new-user/模型品質驗收。VS Code Problems tool 無可用實作。

## 2026-10-15 · GitHub Copilot · curl/MCP 1.0.1 test-release preparation

- Owner requested direct implementation/deployment, no new proposal. Target ia-ai-server-5; API/MCP-only interruption, prior 1.0.0 rollback; no Slurm/Munge/venv/firewall/spool changes or GPU canary.
- Restored audited headerless manual HTTP and historical per-node defaults, kept MCP explicit username/venv, fail-closed worker interpreters, exact artifacts/metadata recovery; repaired nested MCP GPU telemetry; prepared onboarding-enabled artifact and automatic rollback script.
- Validation: approved CPU-only MCP jobs 536 (19+10 focused passed), 537 (40 full passed), 538 (42 final full passed); current working tree explicitly used. Static Wave/policy/deployment/whitespace/bash syntax and deterministic artifact checks passed. Rerunnable commands, SHA, exact logs and acceptance limits in `docs/release-1.0.1-test-deployment.md`.
- Deployment: Owner authenticated sudo and approved continuation; 2026-10-15 05:41 CST switched only API/MCP to 1.0.1, backup `/opt/gpu-platform/backups/20261014T214104Z-release101`. Live health 1.0.1, Dashboard HTTP 200, onboarding MCP smoke and legacy OpenAPI schema passed; private listeners unchanged. Slurmctld/slurmd PIDs unchanged, controller UP. Not verified; no real curl submission/GPU demo acceptance or commit/push/archive.

## 2026-10-13 · GitHub Copilot · hank training migration user pack

- Scope: Owner requested a usable documentation package for hank as first existing-training user migrating to MCP/Slurm; not a new model, server deployment or job authorization.
- Target repo / file lane: `gpu_training`, `docs/training-user-pack/**`, entry links in `MCP_GUIDE.md` and `docs/user-guide.md`; unrelated source/config changes preserved.
- Deliverables: client-only settings placeholders, hank migration card (training venv/command unset), staged read-only/prepare/confirm/track/cancel/failure/resume prompts, unexecuted pilot acceptance template.
- Validation: `git diff --check && bash scripts/lint-agent-integrations.sh && bash scripts/validate-wave-workflow.sh` and `openspec validate add-mcp-self-service-onboarding --strict` passed; Wave 0 errors/0 warnings. Node read-only documentation check passed: 5 files, 11 local links/anchors, 2 JSON examples, P0–P6 present; no embedded endpoint/private-key/bearer pattern detected (not a comprehensive secret audit).
- Read-only source review: prompted refinements for per-job output/cancel/resume identity, actual metrics evidence and BLOCKED recovery. Logical device index is not host index; no mandatory local Python compatibility test was adopted. Review did not execute a pilot job or verify runtime behavior.
- Read-only discovery: MCP list_venvs returned comfyui/ltx2/my-project-py310-cu128-v001/yujong; list_jobs empty. This neither selects a training venv nor proves GPU availability or worker compatibility.
- Notes: no Python/model execution, job submit/cancel, endpoint/config change, service restart, commit/push or archive. Platform onboarding remains 4/9 pending runtime/reviewer acceptance; user pilot results start untested.

## 2026-10-12 · GitHub Copilot · onboarding source candidate partial handoff

- Change / task: `add-mcp-self-service-onboarding`, 1.1–1.3、2.1 checked; progress 4/9, remaining runtime/review acceptance pending.
- Result: partial implementation handoff, not verified or archived; candidate artifact 1.0.1, live release unchanged.
- Target repo / files: `gpu_training`; common onboarding guide, MCP tool/resource/prompt, client docs, focused tests and candidate artifact packaging; no backend/schema or live config changes.
- Validation: `bash scripts/lint-agent-integrations.sh && bash scripts/validate-wave-workflow.sh && openspec validate add-mcp-self-service-onboarding --strict && bash scripts/validate-deployment-config.sh && git diff --check` -> passed, Wave 0 errors/0 warnings.
- Runtime: authorized CPU-only Slurm MCP job 535, hank, service venv 1.0.0, ia-ai-server-5, 1 GPU allocation/4G/180s; 11 tests passed, 2 protocol/packaging tests failed because test adapter used `_mcp_server` instead of SDK 2.2.0 `_lowlevel_server`.
- Follow-up: adapter corrected, rerun not authorized; independent source review is not runtime acceptance. `sacct` unavailable because accounting is disabled. Exact log and rerunnable command in `docs/onboarding-implementation-evidence.md`.
- Notes: no additional job, CUDA/model run, deployment, service restart, commit/push or archive. Owner requested newcomer Data Scientist onboarding flow design next.

## 2026-10-05T04:16Z · Explore independent reviewer · v1 acceptance verification

- Change / task: `launch-platform-v1`，tasks 1.1-4.5；GitHub issue 尚未發布
- Result: verified；`PASS WITH NON-BLOCKING LIMITATIONS`；授權進行 main spec sync 與 archive
- Target repo / files: `gpu_training`; OpenSpec artifacts、`docs/platform-v1-acceptance-2026-09-30.md`、live v1 services 與 canary evidence
- Validation: `openspec validate launch-platform-v1 --strict && ./scripts/validate-wave-workflow.sh && ./scripts/validate-deployment-config.sh && ./scripts/validate-rollout-runbook.sh && git diff --check` -> artifacts valid，17/17 tasks，Wave 0 errors/0 warnings，deployment/runbook/whitespace checks 通過
- Validation: `bash deploy/platform-v1/smoke-mcp.sh`、private-IP API health/OpenAPI/listener checks、`systemctl is-active` 與 `scontrol ping` -> MCP smoke 通過，Dashboard HTTP 200，submit/cancel routes 存在，listeners 精確綁 `192.168.51.48:8765/8766`，services active，controller UP 且 `NRestarts=0`
- Validation: submission `69f58c3caf8748a295c57f8e8dc22a23` 的 request payload、run commit 與 exact log -> `venv=yujong`、commit `6046d6869749ac07491100aa60cec0018ac0184b`、RTX A6000 result `2048.0`
- Notes: job `534` 已從 controller memory 清除且 accounting disabled；terminal state 由 contemporaneous record 與 immutable evidence確認。VPN backup 是 root-only `0750`，非特權 reviewer 無法列內容，但目錄、effective drop-ins 與 live behavior 均已確認。全程未 restart service、提交/取消 job 或修改 live state

## 2026-09-30T16:48Z · GitHub Copilot · trusted-VPN Dashboard/API bind

- Change / task: Owner-approved v1 network profile follow-up；GitHub issue 尚未發布
- Result: implementation fixed；完整 Dashboard/API 已綁 `192.168.51.48:8765` 並保留 submit/cancel，MCP 維持 `192.168.51.48:8766`；非實作者 reviewer verification pending
- Target repo / files: `gpu_training`; `deploy/platform-v1/artifact.json`、`deploy/platform-v1/systemd/*vpn*.conf`、`scripts/validate-deployment-config.sh` 與 v1 使用/交付文件
- Rollout: 在 `ia-ai-server-5` 安裝兩個 systemd drop-ins，MCP backend 同步改為 private-IP API；只重啟 `slurm-api.service`、`slurm-mcp.service`
- Validation: `bash deploy/platform-v1/smoke-mcp.sh && curl --fail http://192.168.51.48:8765/ && ss -ltn '( sport = :8765 or sport = :8766 )' && scontrol ping` -> MCP initialize/discovery/read-only cluster query 通過，Dashboard HTTP 200，兩個 listener 精確綁 private IP，controller UP
- Validation: `./scripts/validate-deployment-config.sh && ./scripts/validate-wave-workflow.sh && git diff --check` -> deployment artifact valid，Wave 0 errors/0 warnings，whitespace check 通過
- Notes: backup `/opt/gpu-platform/backups/20261001T003959CST-vpn-api-bind`；rollback 為移除兩個 drop-ins、daemon-reload 並只重啟 API/MCP。`slurmctld` 未重啟，`NRestarts=0`；完整 API 目前沒有 SSO/RBAC 或 per-user ownership enforcement，不得公開到 Internet。實作者未標記 verified

## 2026-09-29T18:16Z · GitHub Copilot · v1 live rollout 與 MCP CUDA canary

- Change / task: `launch-platform-v1`, tasks 4.4、4.5；GitHub issue 尚未發布
- Result: implementation fixed；OpenSpec progress `17/17`；非實作者 reviewer verification pending
- Target repo / files: `gpu_training`; `docs/platform-v1-acceptance-2026-09-30.md`、`docs/platform-v1-rollout.md`、`openspec/changes/launch-platform-v1/tasks.md`
- Rollout: `ia-ai-server-5` 僅切換 `slurm-api/slurm-mcp` 至 `/opt/gpu-platform/releases/1.0.0`；API `127.0.0.1:8765`、MCP `192.168.51.48:8766`，artifact SHA-256 `0a01d671cef4267fa86206f37d338d7994d29183ddb64b0b189df7f130a377e1`
- Validation: `curl http://127.0.0.1:8765/health && bash /opt/gpu-platform/current/deploy/platform-v1/smoke-mcp.sh && systemctl is-active slurm-api.service slurm-mcp.service slurmctld.service && scontrol ping` -> API v1.0.0、MCP initialize/discovery/cluster query 通過，三個 services active，controller UP
- Canary: 僅透過 v1 MCP 使用 `hank`、`yujong`、1 GPU、`ia-ai-server-5` 提交 CUDA smoke；submission `69f58c3caf8748a295c57f8e8dc22a23`、job `534`、commit `6046d6869749ac07491100aa60cec0018ac0184b`
- Validation: `scontrol show job -dd 534` 與 MCP `get_logs(job_id="534")` -> `COMPLETED`、`ExitCode=0:0`、RTX A6000、CUDA result `2048.0`，exact metadata/run/script/log paths 一致
- Notes: rollback backup `/opt/gpu-platform/backups/20260930T015008-CST` 與 immutable previous release `/opt/gpu-platform/releases/legacy-6046d686` 保留；未重啟 Slurm daemon、未刪除 history/run/log/spool，實作者未標記 verified

## 2026-09-28T05:14Z · GitHub Copilot · MCP submission、併發隔離與 v1 離線 rollout

- Change / task: `launch-platform-v1`, tasks 2.1、2.3、3.1-3.5、4.1-4.3；GitHub issue 尚未發布
- Result: offline implementation fixed；reviewer verification pending；OpenSpec progress `15/17`
- Target repo / files: `gpu_training`; `mcp_server.py`、`slurm_server.py`、`tests/**`、`deploy/platform-v1/**`、`scripts/**`、`docs/platform-v1-rollout.md`
- Validation: 透過 Slurm MCP 使用 `username=hank`、`venv=yujong`、`nodelist=ia-ai-server-5` 執行 `cd /storage/SSD2/hank/gpu_training && PYTHON_BIN=python ./scripts/preflight-v1.sh`（job `528`）-> 20 tests passed，OpenSpec strict valid，Wave 0 errors/0 warnings，deployment/runbook/whitespace gates passed
- Validation: 透過 Slurm MCP 在 disposable venv 安裝 `deploy/platform-v1/requirements-service.lock`（job `531`）-> `pip check`、service imports 與 normalized `pip freeze` exact diff passed，temporary directory removed
- Validation: `openspec validate launch-platform-v1 --strict && ./scripts/validate-wave-workflow.sh && ./scripts/validate-deployment-config.sh && ./scripts/validate-rollout-runbook.sh && git diff --check` -> valid
- Notes: 未修改 live `/etc`、service、firewall 或 Slurm spool；tasks 4.4/4.5 仍等待 Owner 另行核准 target node、impact、validation、rollback，以及 canary 的 username/venv/GPU/fixture。實作者未標記 verified。

## 2026-09-24T22:57Z · GitHub Copilot · Wave control plane migration

- Change / task: `launch-platform-v1`, lane 1, GitHub issue not yet published
- Result: completed locally; reviewer verification pending
- Target repo / files: `gpu_training`; `.claude/**`, `.github/**`, `openspec/**`, `scripts/**`, trackers, `config/components.json`
- Validation: `openspec validate launch-platform-v1 --strict && ./scripts/validate-wave-workflow.sh` -> valid, 0 errors and 0 warnings
- Validation: validate both active changes from `/home/hank/Code/slurm` with `--strict` -> `dashboard-gpu-status` and `slurm-upgrade-26` valid in place
- Notes: GitHub publication is blocked until `gh` is authenticated and `WAVE_GH_REPO` names an internal repository; no GitHub or live cluster mutation was performed.

## Entry Format

```markdown
## YYYY-MM-DDTHH:MMZ · <agent> · <mission>

- Change / task: <change>, <task/lane>, <owner/repo>#<issue>
- Result: <completed, blocked, or inconclusive>
- Target repo / files: <paths>
- Validation: `<rerunnable command>` -> <key result>
- Notes: <risk, rollback, or follow-up>
```