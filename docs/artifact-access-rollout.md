# Registered artifact access: gated rollout and rollback

## Status and boundaries

Deployed venv-only artifact **1.0.2**, guide **1.1.0**, unchanged service venv **1.0.0**.
Validated candidate SHA256:
`470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0`.
This supersedes the earlier uninstalled 1.0.2 candidates; the limited cutover
replaced running 1.0.1 without overwriting its release directory.
Python runtime modules remain byte-identical to MCP job 561's 68-test snapshot.
The final package also corrects the smoke script's expected guide version:
1.1.0 by default, with explicit EXPECTED_GUIDE_VERSION for checking older releases.
Bash syntax, offline unit parsing, reproducible builds and the legacy 1.0.0-guide
read-only protocol check passed before requesting approval of this new checksum.

### Latest state: artifact access active, independently rechecked2026-12-17

The Owner executed the separately approved registered-resume at
2026-12-15T22:26:27Z. It returned ARTIFACT_ACCESS_READY after97 seconds,
feature1, job551 and adoption_repeated0. Fresh mcpdemo/wolfyt processes
read and hashed all four legacy files; nobody's actual reads were denied.
The one transaction warning was a proven-settled MCP shutdown under its
existing90-second systemd policy. Initial API connection refusal was followed
by successful readiness, not a final failure.

Independent read-only checks on12/15 and again12/17 confirm API/MCP
PIDs1469509/1469525 execute Python3.10 from release1.0.2, have group22000,
and preserve the original sandbox plus the approved experiments write scope.
The publisher timer is enabled/active and the latest oneshot pass succeeded;
an inactive oneshot between timer passes is normal. Job551 is registered and
currently published. All four hashes, legacy identities, Slurm/Munge
PIDs2025483/1938/1208 and protected NAS paths remain unchanged.

The successful protected backup is
`/opt/gpu-platform/backups/issue3-artifact-activation-20261214-retry1`.
Do not rerun deployment/adoption or restore the old database.
Tasks5.2–5.5 are complete,17/18; fresh login and both separately approved
success/nonzero canaries passed actual-account acceptance as recorded in
section5. The fix is deployed and functionally fixed; independent
reporter/reviewer acceptance5.6 remains outstanding, not self-verified.

### Earlier first activation and rollback: 2026-12-15T21:11Z

The Owner executed the separately approved Server5 activation at21:11:13Z.
Job551 adoption and its first publication succeeded. Fresh mcpdemo/wolfyt
processes listed/read/hashed the four exact legacy files; nobody's real read
was denied. The transaction incorrectly matched `head:` rather than the actual
`/usr/bin/head:` diagnostic and unnecessarily rolled back. Its recovery check
then inspected the new processes before HTTP/listener readiness and reported
incomplete. Both problems were in our deployment validation.

Independent read-only checks at21:17Z confirm the recovered API/MCP are healthy
1.0.2, PIDs1365592/1365602, feature0, original configuration/write scope, with
publisher units absent. Legacy attributes are restored to group27/original modes,
including the0600 checkpoint; four content hashes and protected Slurm/Munge
PIDs are unchanged. Phase-one group22000 and the two prepared bases are retained.
Current-conversation MCP discovery/history/queue calls succeed.

**At that point job551 was registered, but access was disabled.** Its ready schema2 manifest
and SQLite output/manifest mapping persist. A stored old published status is not
current readiness. Do not re-adopt, delete metadata, restore an old database or
replay either completed preparation or the failed activation command.
The Owner subsequently approved and successfully executed the registered-resume
recorded above. No new canary or training job was included in that deployment.

### Venv-only deployment evidence: 2026-12-14

The Owner executed the corrected retry at 06:49:15Z. It reported
`DEPLOYMENT_READY` after **94 seconds**, with zero transaction warnings,
history identities preserved and venv discovery validated: **3 available,
1 excluded**. Initial connection-refused messages occurred before listeners
were ready; subsequent health/protocol checks passed.

Independent read-only checks confirm current and actual API/MCP process cwd
are 1.0.2, PIDs 2933149/2933269 execute `/usr/bin/python3.10`, health is
ok/version 1.0.2, and all four runtime module hashes match the approved archive.
Both release overrides are loaded. The API write scope is unchanged and does
not include experiments or venvs. Slurm/Munge PIDs remain 2025483/1938/1208.
Original and retry1 root-only backups are retained; do not rerun either
deployment transaction.

Fresh server-side MCP initialization and onboarding/list_venvs/cluster_info/
job_history calls passed. Available environments are comfyui, ltx2 and yujong;
my-project-py310-cu128-v001 is excluded because bin/activate is missing/broken.
At 06:55Z the editor-session MCP connector still failed initialization while
fresh Server5 requests succeeded. Client logs show retries during the deployment
outage and a failed state at 06:50:37Z, before server readiness. The Owner then
stopped and started the intended Copilot session's MCP connection.
At 07:08Z this same conversation's MCP tools successfully returned onboarding,
list_venvs, cluster_info, job_history and list_jobs. Client connectivity is
restored without an endpoint/configuration change or platform-service restart.
No post-upgrade training job has been submitted; read-only connectivity does not
establish job-submission or worker/package/CUDA acceptance.

No new live service was added. The existing API/MCP were upgraded; publisher
service/timer are **not installed or active**, and the API process explicitly
has `GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED=0`. This is not issue 3 acceptance
or authorization to activate publication. The separately approved and subsequently
executed group/NAS preparation is recorded in section 2.

Rerunnable read-only checks: `readlink -f /opt/gpu-platform/current`;
`systemctl show slurm-api.service slurm-mcp.service -p Id -p ActiveState -p MainPID -p WorkingDirectory -p DropInPaths -p ReadWritePaths`;
then, through the MCP client, `get_onboarding_guide`, `list_venvs`,
`cluster_info`, `job_history(limit=5)` and `list_jobs(username="")`.

### Earlier failure and recovery: 2026-12-14T05:34Z

The Owner manually ran the original approved transaction at 05:34:49Z.
Its 30-second stop wrapper was shorter than the effective 90-second MCP shutdown:
the server was waiting for long-lived connections. The rollback reused the short
wait and reported incomplete. Subsequent read-only checks confirm **running 1.0.1
has recovered**: API PID 6111 never changed; MCP PID 2852802 runs the old release;
health, Dashboard and full read-only MCP protocol checks pass. Slurm/Munge PIDs
are unchanged. No new release overrides are installed and candidate startup was
not reached.

At that point the 1.0.2 directory was installed but inactive, and the original
root-only backup existed. **Do not rerun the original transaction or overwrite either
target.** A corrected session transaction has separately approved Server5-only
scope: maximum 15 minutes from execution, expected MCP interruption 90–120 seconds,
ordered per-unit waits covering systemd's 90-second stop, verified actual service
states, bounded rollback time, full archive-content verification before release
reuse, and a new exclusive backup
`/opt/gpu-platform/backups/issue34-venv-only-1.0.2-retry1`.
It does not change systemd's stop policy or add a new process-killing operation.
It preserves the original backup and never restores an old database over new
submissions.

The corrected transaction's seven offline regression cases and `--check-only`
passed, including all 17 installed archive files and legacy protocol readiness.
Those checks preceded the successful retry recorded above. The artifact checksum
remained unchanged; artifact access stayed off, with no jobs, identity/group/NAS
permissions, Slurm/Munge or venv changes.

### Earlier authorization history

The Owner approved the venv-only scope and final checksum, but secure sudo
authorization was not completed. The administrative transaction did not start:
live health/current remain 1.0.1 and the new release/backup/overrides are absent.
Do not retry automatically; obtain the Owner's next instruction and a new window.
The Owner subsequently renewed that scope and secure prompt, but the second
authorization also returned no password. Read-only confirmation at
2026-12-12T15:31Z again found unchanged live 1.0.1 services and no new deployment
targets. Operator-manual execution or a pause decision is pending; the approved
artifact remains unchanged.
### Remaining artifact-access gate

The deployed venv fix and fixture tests do not establish artifact-access acceptance.
Artifact access is now active after the approved registered-resume succeeded.
Job551 adoption is retained and must not be repeated. Legacy account reads and
both separately approved canaries passed. Any additional jobs still require
their own approvals; independent acceptance is not yet complete.
The limited venv-only deployment is a separate completed scope.
Read-only preflight also found an unresolved cross-node UID collision.
On 2026-12-14 the Owner explicitly accepted the existing shared-hank/numeric-owner
risk for this trusted-team rollout; the UID mismatch itself is not remediated.
The NAS-remount recovery fix passed 68 tests and an actual read-only NAS identity
probe in separately approved MCP job 561. That allocation was not production
authorization; the first activation had its own approval, and the proposed retry
had its own approved window and executed successfully. Fixture tests do not replace
persistent account-access acceptance.
Do not treat this runbook or an implementation request as permission to execute its examples.
AI Python/test execution remains MCP-only; the Operator procedures below are not an
AI local-execution or raw HTTP fallback.

The policy is trusted-team group reading, not identity isolation. Jobs remain shared-hank.
Ordinary slurm-users members can read each other's published files but cannot write them.
Only registered logs/output and necessary ancestors are published. Do not change
slurm-runs, source/cache, dataset/checkpoint inputs, venvs or the NAS root.
Do not restart Slurm/Munge, clear spool state, change firewall rules or kill other workloads.

## 1. Read-only preflight approval

Ask the Owner to approve the exact node list before cross-node SSH:

| Role | Candidate node | Scope |
|---|---|---|
| Controller/publisher | ia-ai-server-5 | Mount, UID/GID/group, ACL, recorded roots, API/MCP units/processes |
| Worker | ia-ai-server-4 | Mount, hank UID and available consistent GID |
| Worker | AI-Server-6 | Same, without touching unrelated GPU processes |
| Worker | ia-ai-server-5090 | Same; inclusion still requires Owner approval |

Read-only evidence must include:

- `hostname`, `findmnt -T` for logs/experiments, physical path components and filesystem IDs.
- `id hank`, existing slurm-users entry, candidate numeric GID availability on every
  approved writer; do not choose a GID from the controller alone.
- Current membership/accessors of the exact paths to be narrowed. Proposed minimum:
  hank and mcpdemo on the controller; hank on approved workers. Other users require an
  explicit Owner decision. Do not create mcpdemo on workers or add sudo/docker membership.
- `stat` owner/group/mode/device/inode and POSIX/default/NAS ACLs for logs, experiments,
  exact approved user/project ancestors, and the actual job 551 log/output.
- A read-only database lookup tying job 551 to its real submission ID, audit user and
  exact log. The Operator must confirm the output from the actual training record/config;
  do not infer it from a wildcard or parse arbitrary shell into a managed-output claim.
- Effective API/MCP unit configuration, process executable/cwd/checksum and supplementary
  groups, separately from Git HEAD, package hashes and installed release.
- `squeue` active jobs and device occupancy. An empty queue is not proof of no manual
  GPU workloads. No version switch while any jobs are active.
- An Owner-approved existing nonprivileged outsider account, neither owner nor a
  slurm-users member, for the denial test. Do not silently create an account.

If ACL inspection tools are missing, or ACL exposure/restoration cannot be established,
stop. The helper rejects ACL-bearing or unsupported filesystems rather than assuming
mode bits cover NAS ACLs. Capture the failure; do not run a root publisher as a workaround.

### Approved observations: 2026-12-11

The Owner approved read-only checks on all four candidate nodes, using existing
trusted SSH only. No sudo, Python execution, job submission, account/group change,
permission change, adoption or service restart was performed.

| Node | Local hank UID/GID | NAS device number | slurm-users / candidate GID 22000 |
|---|---|---|---|
| ia-ai-server-5 | 1004/1004 | 0:91 | Both absent |
| ia-ai-server-4 | 1011/1011 | 0:107 | Both absent |
| AI-Server-6 | 1003/1003 | 0:63 | Both absent |
| ia-ai-server-5090 | 1014/1014 | 0:99 | Both absent |

**Identity gate:** NAS artifacts are owned by numeric UID 1004. On each worker,
UID 1004 resolves to an existing account other than local hank; those account
names are deliberately omitted. The same username does not establish a shared
numeric identity. Adding slurm-users cannot resolve this collision, and local
UID-1004 accounts can retain owner rights regardless of the new group policy.
Actual Slurm worker credentials have not been established by a new probe job.
Do not silently relax the publisher owner check, change UIDs, or recursively
chown the NAS. An Owner decision on the existing trusted-team risk versus a
separate identity-remediation plan is required before advancing.

**Recovery evidence:** all four mounts report NFS volume FSID
`ed6bc2de74d3c96b:0` in `/proc/fs/nfsfs/volumes`, while their local device numbers
differ. `stat -f` reports filesystem ID zero here, so that value is not a usable
durable identity. The initial candidate incorrectly persisted `st_dev` as durable
identity and reused it for traversal. The revised schema 2 compares NFS
server/port/volume FSID (or a nonzero local kernel filesystem ID) plus inode;
the recorded device number is informational for normal reconciliation. Each pass
still checks its current descriptor's device to reject nested filesystems.
Unknown identity and old candidate registrations fail explicitly, without an
automatic migration or device-only fallback. Cross-host device differences are
not evidence of a replaced NAS. Job 561 passed simulated remount/replacement
regressions and real read-only identity discovery; no actual remount/reboot
experiment was performed.

Controller API/MCP remain active in release 1.0.1: PIDs 6111/6112, executable
`/usr/bin/python3.10`, release cwd, effective UID/GID 1004, groups
27/138/999/1004 and UMask 0027, without slurm-users. The installed module hashes
still match the previously recorded 1.0.1 baseline, not the source candidate.
An empty `squeue` snapshot was observed; manual GPU occupancy and the eventual
maintenance-window queue must still be checked separately.

Job 551 is bound to submission `6609fbf437574848950a0bb0a498c875`, audit username
mcpdemo and node ia-ai-server-5. Its stored `submitted` status is not authoritative
terminal-state evidence. The exact log records completed five-step training;
the saved `training_config.yaml` independently confirms the output path below.
This is evidence gathering, not helper adoption or a new training run.

All paths below are relative to `/storage/Internal_NAS/`, owned by UID 1004,
GID 27; controller device is 91:

| Path | Inode | Mode |
|---|---|---|
| logs | 1267597561 | 2777 |
| experiments | 942182471 | 2750 |
| logs/mcpdemo | 1267611719 | 2750 |
| logs/mcpdemo/6609fbf437574848950a0bb0a498c875 | 1267613767 | 2750 |
| logs/mcpdemo/6609fbf437574848950a0bb0a498c875/slurm_551.out | 1267604756 | 0640 |
| experiments/mcpdemo | 942184519 | 2750 |
| experiments/mcpdemo/ltx2 | 942274631 | 2750 |
| experiments/mcpdemo/ltx2/20261210-lora5 | 942305309 | 2750 |
| experiments/mcpdemo/ltx2/20261210-lora5/run | 942911552 | 2750 |
| experiments/mcpdemo/ltx2/20261210-lora5/run/checkpoints | 942911553 | 2750 |

The safetensors checkpoint is 0600; the training-state and saved-config files are
0640. Inspected roots, listed ancestors, log and output files show only base POSIX
ACL entries and no listed ACL xattrs. This does not establish NAS-server ACL
exposure/restoration or audit any other user's tree.

Read-only SHA256 baselines (output entries relative to the confirmed run root):

| File | SHA256 |
|---|---|
| Exact job 551 log above | `1f7808bdb620f1ac8673d68a36eb6305113c2593e6bea8a7958073d4832bcb81` |
| checkpoints/lora_weights_step_00005.safetensors | `7fee9c1b7349cd2a901de170919c9d816200fc6f41537f8ba8298035b189ef72` |
| checkpoints/training_state_step_00005.pt | `3e9ef91d96e9b085cd1c287035fa0ad94671bd20c63aaa286b3377e74c12c7db` |
| training_config.yaml | `554adaf613880a353abfa2a24c3319b6b2930419623cf8a130544fae944300dd` |

Rerunnable read-only checks on the controller:

```bash
stat -c '%u %g %a %d %i %n' \
  /storage/Internal_NAS/logs/mcpdemo/6609fbf437574848950a0bb0a498c875 \
  /storage/Internal_NAS/experiments/mcpdemo/ltx2/20261210-lora5/run
rg -n '^output_dir:' /storage/Internal_NAS/experiments/mcpdemo/ltx2/20261210-lora5/run/training_config.yaml
sha256sum /storage/Internal_NAS/experiments/mcpdemo/ltx2/20261210-lora5/run/checkpoints/lora_weights_step_00005.safetensors
id -u hank
id -g hank
awk 'NR == 1 {print; next} {print "device=" $4, "nfs_fsid=" $5}' /proc/fs/nfsfs/volumes
```

GID availability is an observation, not a reservation. Recheck all roots,
credentials, checksums and group availability immediately before approved changes.
The historical observations above preceded the phase-one approval/execution below.
Outsider/account acceptance, activation window and a new MCP canary budget remain
separately gated.

## 2. Mutation approval record

### Approved phase one: Operator-manual preparation, 2026-12-14

The Owner accepted existing shared-hank/numeric-owner access and supplied the
following approved reader roster:
hank, mcpdemo, jeff, ken, lemono, ryan, wolfy, yptsai, ian.lin, jin, kimbo,
victoria, wolfyt, yujong.
Same-group reading remains shared, not per-user isolation. Existing numeric-owner
accounts retain owner access; no UID changes or owner-check relaxation are allowed.

| Node | Approved existing members | Confirmed after execution |
|---|---|---|
| ia-ai-server-5 | All 14 listed readers | slurm-users/GID 22000, exact roster |
| ia-ai-server-4 | Listed readers except mcpdemo, jeff, victoria | Same GID, exact roster; fresh hank login has group |
| AI-Server-6 | Listed readers except mcpdemo, jeff, victoria | Same GID, exact roster; fresh hank login has group |
| ia-ai-server-5090 | Listed readers except mcpdemo, jeff | Same GID, exact roster; fresh hank login has group |

No missing accounts are created. Only membership in the new slurm-users/GID 22000
changes; sudo/docker and other memberships are preserved.

The Owner confirmed that current manual workloads do not depend on the old
logs/experiments rights. This matters because membership changes do not refresh
already-running processes, and the shared NAS bases affect all clients.
Other users' GPU workloads are neither stopped nor used for acceptance.

Approved first-phase operations:

- Create the new group and exact per-node membership via the Operator's own
  terminal, using existing trusted hank SSH and per-worker sudo prompts.
- Create exclusive root-only backup
  `/opt/gpu-platform/backups/issue3-artifact-access-20261214`, saving original
  base/ancestor/job attributes, identities and the four legacy file checksums.
- Create a private temporary `.issue3-attributes-*` fixture immediately under
  experiments/mcpdemo; change/restore its test-file attributes, compare ACL/hash
  snapshots, then remove only that test file and empty fixture directory.
- Change **only** `/storage/Internal_NAS/logs` and
  `/storage/Internal_NAS/experiments` bases from their recorded original policy to
  unchanged owner 1004, group 22000, mode 2750. The NAS root is untouched.
- As non-root hank with fresh group credentials, run diagnose and the exact
  job 551 **read-only** adoption plan. No historical content or registration changes.

The guarded session helper passed Bash syntax, seven offline failure/guard cases
and its real four-node `--check-only`. It refuses changed release/hash/queue/NSS/
identity or existing group/backup state. On failure it restores only the two base
attributes from protected getfacl data, after checking their pinned owner/device/
inode; it reports incomplete restoration explicitly. Groups are retained rather
than deleted while references are uncertain. A failed/replayed transaction
requires state inspection, not an automatic retry.

**Executed successfully:** the Owner returned `PREPARATION_READY gid=22000 nodes=4
bases=2` and `NAS_ATTRIBUTE_ROUNDTRIP_PASSED=1`. Independent read-only checks at
17:37Z confirm both bases are owner1004/group22000/mode2750, with their original
device91/inodes1267597561 and942182471, and only base POSIX ACL entries. The four
legacy content checksums still match. NAS root, runs/cache/venv attributes and all
protected daemon PIDs are unchanged. The exclusive protected backup exists per the
successful Operator transaction; do not replay the preparation helper.

Server5 NSS lists mcpdemo groups1013/22000 and wolfyt groups10000/22000; neither has
sudo/docker. The current agent process retains its old groups. A fresh Server5
self-SSH was denied without any authentication change; do not represent NSS
lookups as fresh ordinary-account access. Phase two must use the separately
approved Operator-run fresh account processes.

Returned adoption dry-run (no registration or historical-file mutation):

| Root | Filesystem ID | Device | Inode |
|---|---|---|---|
| logs/mcpdemo/6609fbf437574848950a0bb0a498c875 | nfs:v4:c0a833b2:801:ed6bc2de74d3c96b:0 | 91 | 1267613767 |
| experiments/mcpdemo/ltx2/20261210-lora5/run | Same | 91 | 942911552 |

**Not authorized in phase one:** adoption apply, publisher units/flag, application
restart, canary jobs or general permission repair. The returned identities are
inputs to the separately approved next phase, not permission to apply them.

### First phase-two execution and gated registered-resume retry

The Owner approved the exact Server5-only15-minute plan, fresh mcpdemo/wolfyt
reads and nobody denial, then manually executed it. The original protected
activation backup is `/opt/gpu-platform/backups/issue3-artifact-activation-20261214`.
The successful adoption must not be repeated; the historical disabled state and the
two deployment-validation bugs are recorded above.

The replacement session helper is `issue3-activate-access-retry.sh`, SHA256
`6c109c3a6660fc48e942a6571dd6f5e5fe0843e291008805f51a01eee634b72f`.
It pins the corrected shared helper
`6e1892bebfee66e5d13bd48c56cde546be7ac64c3479045ade668d3898a5ce97`.
Do not invoke the shared helper's original activation entry point.

**The Owner separately approved and executed this manual retry**, not inherited
from the consumed first window. The executed scope was:

1. Server5 only, maximum15 minutes from execution including rollback; expected
   API/MCP interruption90–120 seconds. Workers receive only the already approved
   read-only roster checks. Stop before changes on active jobs, a manual Server5
   GPU workload, changed inputs/pins/scope or unexpected registration/configuration.
   No UID/group changes, release replacement or Slurm/Munge restart.
2. Verify only the retained job551 registration exists, its schema2/ready identity,
   owner/group/mode/roots and exact public history mapping. As fresh non-root hank,
   diagnose and dry-run `reconcile --manifest` only. Protected original adoption
   evidence and checksums are checked by the Operator, never bypassed.
3. Create exclusive root-only backup
   `/opt/gpu-platform/backups/issue3-artifact-activation-20261214-retry1`, retaining
   the original backup. Save fresh attributes/identities/checksums and unit inputs;
   stop MCP then API with105-second per-unit bounds and actual state/PID/job checks,
   then copy the stopped SQLite database and exact existing sidecars for evidence.
   No adoption or SQL update is performed; never restore an old database over
   retained/new records.
4. Publish only the already registered job551 roots and four necessary ancestors:
   logs/mcpdemo, experiments/mcpdemo, experiments/mcpdemo/ltx2 and
   experiments/mcpdemo/ltx2/20261210-lora5, relative to the NAS root.
   Preserve existing training bytes/status and registration/status/lock metadata.
   Install `/etc/systemd/system/slurm-api.service.d/30-artifact-access.conf`,
   `/etc/systemd/system/slurm-artifact-publisher.service` and
   `/etc/systemd/system/slurm-artifact-publisher.timer`. Create root-owned
   `/etc/gpu-platform/artifact-access.env` with only the non-secret flag1.
   The API drop-in must explicitly include EnvironmentFile because the retained
   live base unit does not load it, plus SupplementaryGroups=slurm-users and only
   the extra experiments ReadWritePaths.
5. With API/MCP still stopped, publish job551 successfully and establish timer
   readiness before starting API/MCP with flag1. Wait for HTTP/listener readiness
   **before** PID/interpreter checks. Verify actual API credentials,
   environment, sandbox/write scope, health, Dashboard, history, legacy checksums,
   publisher status and read-only MCP protocol.
6. As fresh mcpdemo/wolfyt processes, actually list/read/hash the precise
   legacy files; as existing nobody65534, require the actual `/usr/bin/head`
   permission-denied diagnostic, not any generic failure. Do not attempt
   writes to historical checkpoints; write/create denial belongs to new dedicated
   canary fixtures under a later approval.
7. On failure, stop/disable the publisher, restore only this transaction's proven
   configuration inputs and recover API/MCP on unchanged1.0.2/flag0. Retain all
   metadata/database/content/groups and phase-one base permissions. Restore only
   pinned pre-existing legacy attributes if no active jobs or changed tree/identity
   makes restoration unsafe; otherwise report incomplete restoration explicitly
   for Operator review. Never blindly replay adoption or delete registrations.

This phase validates only the Server5 artifact workflow. The accepted existing
cross-node UID mismatch is not fixed and this is not full-cluster write/identity
isolation acceptance.

The corrected shared helper's twelve offline cases include a real unprivileged
GNU head denial and application-readiness ordering. Four retry cases cover
retained root/history mismatch rejection, publishing without adoption/submission,
and strictly read-only check mode. All16 pass; negative cases deliberately print
errors. Rerun both:

```bash
bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access-tests.sh &&
bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-retry-tests.sh
```

The new retry's public four-node read-only preflight and offline parsing pass:

```bash
bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access-retry.sh 470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0 --check-only
```

The parser adds newlines between unchanged inputs, because the live base unit has
no final newline; unexpected candidate diagnostics are fatal. Only previously
disclosed host netplan permission and snapd RestartMode warnings remain.
Protected-backup contents and fresh-group Python helper checks require the
Operator's root execution and are explicitly deferred, not bypassed.
No service, NAS metadata, registration or account-access mutation occurred during
these retry preflight checks. The subsequent retry succeeded as recorded above.
Both later canaries passed as recorded in section5; independent reporter/reviewer
acceptance remains outstanding. Overall progress is17/18, not verified/archive.

Use `sudo -A` for approved administrative steps. Never ask an AI to handle a password.
Back up exact-path `stat` data and `getfacl -p` output, including necessary ancestors;
use physical/non-following traversal for the approved job roots only. Preserve checkpoint
SHA256 values. Confirm the backup can restore owner/group/mode/ACL before modifying anything.
Do not recursively chmod/chgrp whole user namespaces or include unrelated job roots.

After approval, create the consistent group and approved memberships, then migrate only
the approved logs/experiments parents to hank:slurm-users mode 2750. Preserve original
attributes for rollback. New login is required for account credentials to acquire
membership; restarted application/publisher processes also need effective-group checks.

## 3. Candidate installation and readiness

Build and validate without touching the installed release:

```bash
./scripts/validate-deployment-config.sh
ARTIFACT_OUTPUT_DIR=<new-output-directory> ./scripts/build-platform-v1-artifact.sh
```

Only declared package inputs are shipped. Do not copy unrelated local rollout scripts.
Verify the approved checksum before installing `/opt/gpu-platform/releases/1.0.2`;
do not overwrite 1.0.1 or modify the service/training venvs.

The base API template defaults `GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED=0`.
The optional `slurm-api-artifact-access.conf` grants SupplementaryGroups=slurm-users
and only the additional experiments ReadWritePaths. Keep the existing API/MCP binds,
VPN profile, Group=hank, ProtectSystem and other boundaries.
The controller-only publisher has its own restricted logs/experiments write scope.

### Separate option: controller-only venv deployment

This option requires its own Owner approval. It is an intermediate release step,
not completion of the registered-artifact rollout or acceptance of worker UID risk.
Keep artifact access disabled and do not install the optional group drop-in or
publisher units. No worker, UID/GID, NAS permission/ACL, venv or Slurm/Munge changes
are included.

| Item | Proposed scope |
|---|---|
| Node | ia-ai-server-5 only |
| Window | New Owner-approved window, maximum five minutes; target API/MCP interruption under 60 seconds |
| Admission | Stop MCP/API gracefully and confirm no active Slurm jobs before switching; abort on new work |
| Release | Install the validated 1.0.2 in a new directory; preserve 1.0.1 |
| New overrides | `/etc/systemd/system/slurm-api.service.d/20-release102.conf` and `/etc/systemd/system/slurm-mcp.service.d/20-release102.conf` |
| Override content | New release cwd/ExecStart/version; API artifact flag explicitly 0; preserve current VPN binds, service venv 1.0.0, users/groups and sandbox/write scope |
| Pointer | `/opt/gpu-platform/current` changes from 1.0.1 to 1.0.2 |
| Protected backup | `/opt/gpu-platform/backups/issue34-venv-only-1.0.2`, root-only, exclusive creation |
| Backup inputs | Original units/drop-ins/current target, stopped API database and any exact SQLite sidecars; do not copy credentials |
| Database | Candidate startup adds only output_dir and artifact_manifest_path; preserve existing records |
| Validation | Health 1.0.2, actual process/cwd/module checksums, Dashboard HTTP, read-only MCP protocol and list_venvs; invalid environment excluded; artifact feature disabled |
| No canary | Do not submit a job or execute a discovered venv |
| Rollback | Remove only the two new overrides, restore current to 1.0.1, daemon-reload and restart only API/MCP; retain additive metadata and all jobs/logs/outputs |

Confirm the live units/drop-ins have not changed since preflight before writing.
Stage and parse the two overrides offline first. The protected backup must exist
before changes; do not overwrite a pre-existing backup/release/override.
If health, bind, discovery or disabled-feature checks fail, roll back within the
same window. Do not restore an old database over newly accepted submissions;
retain the additive columns when returning to 1.0.1.

Operator-only read-only helper commands, after the approved group/NAS preparation:

```bash
/opt/gpu-platform/venvs/1.0.0/bin/python /opt/gpu-platform/releases/1.0.2/artifact_access.py diagnose
/opt/gpu-platform/venvs/1.0.0/bin/python /opt/gpu-platform/releases/1.0.2/artifact_access.py reconcile
```

Dry-run never writes publication status or reports files as published.
The publisher service and API share `/etc/gpu-platform/artifact-access.env`; absence
defaults to disabled. After explicit activation approval, its single non-secret setting
is `GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED=1`. Install the approved optional API drop-in,
publisher service and timer; reload systemd only within the approved window.
The timer waits 15 seconds after each completed pass, and a nonblocking publisher lock
prevents overlapping manual/timer passes.

Verify readiness, effective groups, timer scheduling and journal output before admitting
registered submissions. Restart only the approved application services to load the
new release/environment. Recheck health, MCP read-only discovery, exact installed/running
checksums and network boundary. Reload MCP clients to see the optional output_dir field.
Start the candidate API with the feature disabled first to perform its additive SQLite
migration; adoption refuses a database that has not received the two new columns.

## 4. Legacy job 551 adoption

Adoption is Operator-only, never a request flag or a new MCP tool. Keep the service
owner non-root; save/approve original attributes, checksum and root identities first.
The following is a template, not an authorized command:

```bash
/opt/gpu-platform/venvs/1.0.0/bin/python /opt/gpu-platform/releases/1.0.2/artifact_access.py adopt \
  --job-id 551 --submission-id <actual-submission-id> --output-dir <confirmed-output>
```

Review the read-only plan. A separately approved apply must repeat these arguments
with `--apply`, `--expected-log-filesystem-id`, `--expected-log-device`,
`--expected-log-inode`, `--expected-output-filesystem-id`,
`--expected-output-device` and `--expected-output-inode`, using values from that plan.
The helper rechecks them under the registration lock and retains a failed preparation
record instead of reusing an uncertain reservation. A replaced root must stop adoption.
Unlike normal reconciliation, adoption also requires the device numbers to match the
approved dry-run; repeat the plan and approval if a remount occurs between those steps.
Registration alone does not publish: run the approved service/one-shot publisher pass
using the same helper. Do not resend the original training command.
Adoption updates only the matching job/submission/user/log row with output/manifest
metadata, without changing training status. If that finalization fails, the registration
is retained and the command reports an error: stop for an approved metadata repair,
not another adoption/training submission.

## 5. Acceptance and independent verification

New MCP output registration must use a fresh experiments/username child and the same
literal path in command/config. The API reserves it before sbatch, fsyncs a versioned
manifest in the exact submission log root, and retains failed reservations. SQLite
finalization failure must preserve real IDs, output/manifest and the recovery record.
Old requests remain valid with an explicit unregistered-output warning.

After separately approving each canary, include successful and nonzero-exit jobs with
at most 100 regular fixture files, including a 0600 checkpoint. No EXIT marker is needed.
After writes stop, check actual account access within 60 seconds:

1. A fresh ordinary mcpdemo login lists/reads its exact logs/output/checkpoint.
2. Its write/overwrite/create attempts on the dedicated acceptance fixture are denied.
3. The approved nonmember cannot traverse/read it; another approved group member can read.
4. Bytes/checksums are unchanged. Link/hardlink/special-file/owner/filesystem/ACL hazards
   are reported without changing external inputs.
5. Publication survives restart/retry without resubmitting training. A broken registration
   does not prevent other valid registrations from being checked.

### First success canary562: passed actual-account acceptance

Only ia-ai-server-5; audit username mcpdemo; existing service venv
`/opt/gpu-platform/venvs/1.0.0`;1GPU/4CPU/4G. Command timeout45 seconds with
5-second termination grace is **not** Slurm allocation TimeLimit. No model,
CUDA computation, package installation, account/group or service changes.
New output is
`/storage/Internal_NAS/experiments/mcpdemo/issue3-canary-20261217-01-success`;
the API also creates a unique registered submission log.

The Owner approved secure sudo launch of the bounded session-only
issue3-canary-accounts.sh monitor before submission. Its actual file operations
run as fresh nonprivileged mcpdemo/wolfyt/nobody, not root. It verifies fresh
mcpdemo login credentials, measures actual reads conservatively from the
timestamp before fixture writing, requires60-second-or-less latency, and
tests fixture append/create denial and unchanged checksums. The monitor never
submits jobs or changes services/permissions/groups.

Historical exact approved job content, submitted once through the MCP submission
tool. **Do not paste this into a terminal or resubmit against the reserved output.**

```bash
timeout -k 5s 45s bash -c 'set -Eeuo pipefail; umask 077; out=/storage/Internal_NAS/experiments/mcpdemo/issue3-canary-20261217-01-success; created_ns=$(date +%s%N); printf "{\"kind\":\"success\",\"created_ns\":\"%s\",\"expected_exit\":0,\"payload\":\"issue3-private-v1\"}\n" "$created_ns" > "$out/.checkpoint.tmp"; chmod 0600 "$out/.checkpoint.tmp"; stat -c "PRIVATE_MODE=%a" "$out/.checkpoint.tmp"; mv -T -- "$out/.checkpoint.tmp" "$out/checkpoint.txt"; sha256sum "$out/checkpoint.txt"; printf "CANARY_EXPECTED_EXIT=0\n"; exit 0'
```

Submit exactly once. If queued longer than120 seconds or the command exceeds
50 seconds, cancel only the returned new job ID. On failed acceptance, do not
resubmit or delete the evidence; preserve the fixture, manifest and logs, and
leave job551/Slurm/Munge/other workloads untouched. The first approval did not
authorize the second exit7 canary; that approval and result are recorded below.

The secure sudo prompt returned no password; no monitor or job ran through that
attempt. The Owner manually launched the pinned monitor and supplied its ready
banner. A read-only process check confirmed PID1699703 was live before submission.
MCP returned job562/submission65fc587d005f4c5bb5f93cc988f10f5f. Its exact log is
`/storage/Internal_NAS/logs/mcpdemo/65fc587d005f4c5bb5f93cc988f10f5f/slurm_562.out`.
The log records PRIVATE_MODE600 and expected exit0; read-only scontrol confirms
COMPLETED/0:0,1GPU/4CPU/4G on Server5 and no restarts. The actual allocation
TimeLimit stayed08:00:00; no TimeLimit argument was invented.

The Owner returned full actual-account acceptance: first readable12.421s,
mcpdemo log/checkpoint12.493s, wolfyt12.550s and final checks12.626s from the
pre-write timestamp. Both accounts' append/create attempts were actually denied;
nobody could read neither the checkpoint nor log. The fresh login, exact output
scope, unchanged bytes and owner1004/group22000/directory2750/file640 checks passed.
Checkpoint SHA256:
`86850decb66a94d2ad6841747ffffdc2c1892c2d466465cfe161dd2ef2ec83aa`.
An independent read-only recheck at2026-12-18T02:43:28Z confirms the same hash,
current published status and an empty queue/Server5 compute list.

Rerun evidence through MCP get_logs(job_id="562") and the exact file's sha256sum;
use `scontrol show job -o 562` while the controller retains that completed record.
The create-only monitor is not a replay command for this reserved output.
The later exit7 result is recorded below. Independent reviewer acceptance remains
pending; do not replay the creation-only monitor.

### Separately approved exit7 canary563: passed actual-account acceptance

The Owner separately approved this test and manually started its monitor;
the success-canary authorization was not reused. Executed scope:
ia-ai-server-5, audit mcpdemo, shared-hank execution, existing service venv
`/opt/gpu-platform/venvs/1.0.0`,1GPU/4CPU/4G,45-second command timeout with
5-second termination grace; no model/CUDA/packages or service/group changes.
The new output is
`/storage/Internal_NAS/experiments/mcpdemo/issue3-canary-20261217-01-exit7`.
Only the kind, expected exit, output and final exit differ from the success case.
No completion-marker file or EXIT trap was created. Historical approved job
content follows, **not a terminal command to rerun**:

```bash
timeout -k 5s 45s bash -c 'set -Eeuo pipefail; umask 077; out=/storage/Internal_NAS/experiments/mcpdemo/issue3-canary-20261217-01-exit7; created_ns=$(date +%s%N); printf "{\"kind\":\"exit7\",\"created_ns\":\"%s\",\"expected_exit\":7,\"payload\":\"issue3-private-v1\"}\n" "$created_ns" > "$out/.checkpoint.tmp"; chmod 0600 "$out/.checkpoint.tmp"; stat -c "PRIVATE_MODE=%a" "$out/.checkpoint.tmp"; mv -T -- "$out/.checkpoint.tmp" "$out/checkpoint.txt"; sha256sum "$out/checkpoint.txt"; printf "CANARY_EXPECTED_EXIT=7\n"; exit 7'
```

The unchanged pinned monitor's fresh-account/ready banner and live PID2183240
were confirmed before the one MCP submission returned job563, submission
aa9900528c0e497fba3e8a61f0cf569b. The approval allowed cancellation only of that
new job on pending over120 seconds or command over50 seconds; no cancellation
was needed. No service/group/legacy/other-workload mutation was authorized.

Exact log:
`/storage/Internal_NAS/logs/mcpdemo/aa9900528c0e497fba3e8a61f0cf569b/slurm_563.out`.
It records PRIVATE_MODE600, expected exit7 and checkpoint SHA256
`1877d19a786c26dd4ecba50efe26773b80a8bf61e0d09ec4b906f45247669077`.
Read-only scontrol confirms FAILED/NonZeroExitCode/7:0, correct node/resources
and no restart. This intentional failure is not a service outage. Published
metadata remains separate from the real nonzero job result.

The Owner returned full account acceptance: first readable12.295s, mcpdemo
log/checkpoint12.372s, wolfyt12.428s and final checks12.503s. Actual append/create
and outsider read denials passed, with unchanged bytes/attributes/scope.
The transcript's earlier manual invocation of job content failed at its first
redirection before the API reserved the output; set-e stopped it, no fixture was
created, and it is not MCP evidence. Do not retry that terminal command.

Final read-only checks at2026-12-18T05:21:32Z confirm jobs551/562/563 all currently
published, both canary hashes plus original legacy/module hashes unchanged,
original API/MCP and Slurm/Munge PIDs unchanged, timer active/latest pass success,
no remaining monitors/jobs and the broken venv still excluded by the real client.
Both approved job budgets are consumed. Do not resubmit or create new fixtures.

### Independent reviewer handoff: task5.6, not yet verified

The reporter/reviewer can use the existing chat/terminal; a new chat is not an
acceptance requirement. They must independently run the real client's read-only
list_venvs/list_jobs/job_history and get_logs for551/562/563, then inspect current
versions/publication and the retained original timing outputs above. Historical
12-second measurements cannot be reproduced by reading old fixtures or by
rerunning the creation-only monitors.

For legacy551, an authorized Operator/reviewer can run the existing read-only
mode in their terminal; it does not deploy/adopt or submit a job:

```bash
sudo bash /home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-activate-access-retry.sh 470ff708a8234e0795717050a9f25e7433cb20f80c3104a02df7be15767e1cd0 --verify-legacy
```

For the retained canaries, the following reviewer recipe reuses only the pinned
nonprivileged account-check functions. It does not enter the creation/timing
monitor, modify permissions, restart services or submit jobs. File writes are
attempted only on the dedicated canary fixture and must be denied; stop on any
unexpected success/error and preserve evidence.

```bash
sudo bash <<'BASH'
set -Eeuo pipefail
probe=/home/hank/.copilot/session-state/1420cdde-63b3-4721-8065-a1fbc719bf91/files/issue3-canary-accounts.sh
printf '%s  %s\n' 45554f26eb81ddce707dda20fb97bd7eb969285d0577c85d3581baa22ed585cb "$probe" | sha256sum --check --status
source "$probe"
for case_name in success exit7; do
    select_case "$case_name"
    case $case_name in
        success)
            expected=86850decb66a94d2ad6841747ffffdc2c1892c2d466465cfe161dd2ef2ec83aa
            log_path=/storage/Internal_NAS/logs/mcpdemo/65fc587d005f4c5bb5f93cc988f10f5f/slurm_562.out ;;
        exit7)
            expected=1877d19a786c26dd4ecba50efe26773b80a8bf61e0d09ec4b906f45247669077
            log_path=/storage/Internal_NAS/logs/mcpdemo/aa9900528c0e497fba3e8a61f0cf569b/slurm_563.out ;;
    esac
    for account in mcpdemo wolfyt; do
        printf '%s  %s\n' "$expected" "$checkpoint" | run_as "$account" /usr/bin/sha256sum --check
        run_as "$account" /usr/bin/cat -- "$log_path" > /dev/null
        require_denied "$account" "$checkpoint" /bin/bash --noprofile --norc -c \
            'printf "%s\n" should-be-denied >> "$1"' reviewer-probe "$checkpoint"
        target=$output/denied-review-create-$account.txt
        run_as hank /usr/bin/test ! -e "$target"
        run_as hank /usr/bin/test ! -L "$target"
        require_denied "$account" "$target" /bin/bash --noprofile --norc -c \
            'set -C; printf "%s\n" should-be-denied > "$1"' reviewer-probe "$target"
    done
    require_denied nobody "$checkpoint" /usr/bin/head -c 1 -- "$checkpoint"
    require_denied nobody "$log_path" /usr/bin/head -c 1 -- "$log_path"
    printf '%s  %s\n' "$expected" "$checkpoint" | run_as hank /usr/bin/sha256sum --check
done
BASH
```

Record reviewer identity/role, commands, actual results and explicit acceptance
in the tracker/team log. The implementer may mark fixed only; the reporter or
reviewer marks verified after this handoff. No new job or service restart is
implicitly authorized by these instructions.

Submit/history expose output_registered and pending/published/error/stale/disabled,
with UTC Unix-second last-check/success timestamps and explicit errors.
Published means the last permission scan only; new private files can wait until the
next pass. Checks older than 60 seconds become stale. Training state remains independent.
Keep durable manifests/status/logs; do not run legacy cleanup against registered log
roots until a retention policy is explicitly reviewed.

The implementer may report fixed, not verified. The reporter or independent reviewer
must rerun acceptance, save node/version/job/exact-log evidence and approve verification.

## 6. Rollback

Stop new registrations/disable the feature and stop the publisher timer under the
approved plan. Preserve all submissions, manifests, recovery records, SQLite and outputs.
Within the approved no-active-job window, restore previous API/MCP units/drop-ins/release
and environment, reload/restart only those application services, and run read-only health
and MCP checks. Do not restart Slurm/Munge or delete spool state.

Recheck device/inode/active references before restoring approved per-path attributes
from the protected stat/ACL backups (for example `sudo -A setfacl --restore <approved-backup>`).
Do not blindly restore an old backup over replaced roots/new data. Keep additive SQLite
columns. Do not remove the group/GID or memberships while files/jobs/processes still
reference them; schedule that cleanup separately. Recheck original checksums.
