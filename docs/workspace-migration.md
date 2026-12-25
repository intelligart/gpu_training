# Workspace migration: 1.0.2 to 1.0.3

Confirm the active API version with the Operator first. After cutover, new
registrations under `/storage/Internal_NAS/experiments` are rejected immediately.
Historical jobs keep their recorded paths. Do not move old files or retarget aliases.

Under `/storage/Internal_NAS/slurm_workspace`, put private inputs in
`users/<username>/datasets`, shared inputs in `shared/datasets` or `shared/models`.
The API prepares each `users/<username>/runs/<submission_id>` and records logs in
`users/<username>/logs/<submission_id>`. The label is not a login or isolation boundary.

For both MCP `submit_job` and HTTP `POST /submit`, choose a **new** run ID and
use the same absolute path for registration and training. Do not pre-create it.
Example request (replace placeholders and obtain approval before submitting):

```json
{
  "username": "alice",
  "repo_url": "<approved-repository>",
  "branch": "<pushed-commit>",
  "venv": "<approved-name>",
  "command": "python train.py --output /storage/Internal_NAS/slurm_workspace/users/alice/experiments/video/run-001",
  "output_dir": "/storage/Internal_NAS/slurm_workspace/users/alice/experiments/video/run-001"
}
```

Registration requires Operator enablement. Omitting the field keeps the job
unregistered for output access; the platform cannot rewrite application paths.
Use `get_logs` with the original job ID to find logs. Do not resubmit on timeout.

New environments are built under `_system/venv-builds` and published under
`shared/venvs`. Use `list_venvs`; existing v001 names and explicit paths remain
valid. Do not treat discovery as GPU acceptance or upgrade a shared venv in place.
