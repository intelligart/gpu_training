"""Durable, controller-side publication of explicitly registered artifacts."""

import argparse
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass, field, replace
import fcntl
import grp
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import stat
import time
from typing import Iterator
from urllib.parse import quote
import uuid


WORKSPACE = Path("/storage/Internal_NAS/slurm_workspace")
LOGS_ROOT = Path("/storage/Internal_NAS/logs")
EXPERIMENTS_ROOT = Path("/storage/Internal_NAS/experiments")
MANIFEST = ".artifact-access.json"
STATUS = ".artifact-access-status.json"
SCHEMA_VERSION = 2
STALE_SECONDS = 60
DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK


class ArtifactAccessError(ValueError):
    pass


def user_workspace(username: str) -> Path:
    if username in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]+", username):
        raise ArtifactAccessError("Invalid workspace username")
    return WORKSPACE / "users" / username


def enabled() -> bool:
    value = os.environ.get("GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED", "0")
    if value not in {"0", "1"}:
        raise ArtifactAccessError("GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED must be 0 or 1")
    return value == "1"


@dataclass(frozen=True)
class RootIdentity:
    path: str
    device: int = field(compare=False)
    inode: int
    filesystem_id: str


@dataclass(frozen=True)
class Registration:
    submission_id: str
    username: str
    output_dir: str
    uid: int
    gid: int
    roots: tuple[RootIdentity, ...]
    phase: str = "preparing"
    error: str = ""
    schema_version: int = SCHEMA_VERSION
    created_at: float = field(default_factory=time.time)


class ArtifactAccess:
    def __init__(
        self,
        logs_root: Path = LOGS_ROOT,
        experiments_root: Path = EXPERIMENTS_ROOT,
        gid: int | None = None,
        *,
        workspace_user: str | None = None,
    ):
        self.workspace_user = workspace_user
        if workspace_user is not None:
            home = user_workspace(workspace_user)
            logs_root, experiments_root = home / "logs", home / "experiments"
        self.logs_root = logs_root
        self.experiments_root = experiments_root
        self.uid = os.geteuid()
        if gid is None:
            try:
                gid = grp.getgrnam("slurm-users").gr_gid
            except KeyError as exc:
                raise ArtifactAccessError("The slurm-users group is not configured") from exc
        self.gid = gid
        self.discovery_errors: list[dict] = []
        if gid not in {os.getegid(), *os.getgroups()}:
            raise ArtifactAccessError("This process has not acquired the artifact group")

    def _check(self, fd: int, device: int | None = None) -> os.stat_result:
        info = os.fstat(fd)
        if info.st_uid != self.uid:
            raise ArtifactAccessError("Unexpected owner")
        if device is not None and info.st_dev != device:
            raise ArtifactAccessError("Cross-filesystem artifact")
        if not stat.S_ISDIR(info.st_mode):
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ArtifactAccessError("Only directories and non-hardlinked regular files are supported")
        if any("acl" in name.lower() for name in os.listxattr(fd)):
            raise ArtifactAccessError("ACL present; Operator review and backup are required")
        return info

    def _filesystem_id(self, fd: int) -> str:
        info = os.fstat(fd)
        device = f"{os.major(info.st_dev)}:{os.minor(info.st_dev)}"
        filesystem_types = set()
        for line in Path("/proc/self/mountinfo").read_text().splitlines():
            mount, separator, filesystem = line.partition(" - ")
            fields = mount.split()
            if len(fields) >= 3 and fields[2] == device and separator and filesystem.split():
                filesystem_types.add(filesystem.split()[0])
        if len(filesystem_types) != 1:
            raise ArtifactAccessError(f"Cannot determine filesystem type for device {device}")
        filesystem_type = filesystem_types.pop()
        if filesystem_type in {"nfs", "nfs4"}:
            volumes = [
                fields for line in Path("/proc/fs/nfsfs/volumes").read_text().splitlines()
                if len(fields := line.split()) >= 5 and fields[3] == device
            ]
            if len(volumes) != 1:
                raise ArtifactAccessError(f"Cannot determine stable NFS identity for device {device}")
            version, server, port, _, fsid = volumes[0][:5]
            if not (re.fullmatch(r"v[234]", version)
                    and re.fullmatch(r"[a-fA-F0-9]+", server)
                    and re.fullmatch(r"[a-fA-F0-9]+", port)
                    and re.fullmatch(r"[a-fA-F0-9]+:[a-fA-F0-9]+", fsid)
                    and any(int(part, 16) for part in fsid.split(":"))):
                raise ArtifactAccessError("Invalid stable NFS identity")
            return f"nfs:{version}:{server.lower()}:{port.lower()}:{fsid.lower()}"
        fsid = os.fstatvfs(fd).f_fsid
        if not fsid:
            raise ArtifactAccessError(f"Stable filesystem identity is unavailable for {filesystem_type}")
        return f"{filesystem_type}:{fsid:x}"

    @contextmanager
    def _directory(self, path: Path) -> Iterator[int]:
        if not path.is_absolute() or any(part in {".", ".."} for part in str(path).split("/")):
            raise ArtifactAccessError("An absolute path without traversal is required")
        fd = os.open("/", DIRECTORY_FLAGS)
        try:
            for component in path.parts[1:]:
                child = os.open(component, DIRECTORY_FLAGS, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd
        finally:
            os.close(fd)

    @contextmanager
    def _relative(
        self, base: Path, parts: tuple[str, ...], *, create: bool = False,
        exclusive: bool = False, publish_parents: bool = False,
        expected: RootIdentity | None = None, pin_device: bool = False,
    ) -> Iterator[int]:
        with self._directory(base) as base_fd:
            base_info = self._check(base_fd)
            if base_info.st_gid != self.gid or stat.S_IMODE(base_info.st_mode) != 0o2750:
                raise ArtifactAccessError(f"Base requires owner:artifact-group mode 2750: {base}")
            fd = os.dup(base_fd)
            parents = []
            try:
                for index, component in enumerate(parts):
                    if component in {"", ".", ".."} or "/" in component:
                        raise ArtifactAccessError("Unsafe path component")
                    last = index == len(parts) - 1
                    created = False
                    if exclusive and last:
                        os.mkdir(component, 0o750, dir_fd=fd)
                        created = True
                    elif create:
                        try:
                            os.mkdir(component, 0o750, dir_fd=fd)
                            created = True
                        except FileExistsError:
                            pass
                    child = os.open(component, DIRECTORY_FLAGS, dir_fd=fd)
                    parents.append(fd)
                    fd = child
                    self._check(fd, base_info.st_dev)
                    if created:
                        self._permissions(fd, directory=True)
                        os.fsync(fd)
                        os.fsync(parents[-1])
                if expected is not None:
                    current = self._identity(base.joinpath(*parts), fd)
                    if current != expected or (pin_device and current.device != expected.device):
                        raise ArtifactAccessError(f"Registered root identity changed: {expected.path}")
                if publish_parents:
                    for parent_fd in parents[1:]:
                        self._permissions(parent_fd, directory=True)
                yield fd
            finally:
                os.close(fd)
                for parent_fd in parents:
                    os.close(parent_fd)

    def _permissions(self, fd: int, *, directory: bool) -> None:
        info = self._check(fd)
        mode = 0o2750 if directory else (stat.S_IMODE(info.st_mode) & 0o700) | 0o40 | (info.st_mode & 0o10)
        if info.st_gid != self.gid:
            os.fchown(fd, -1, self.gid)
        if stat.S_IMODE(os.fstat(fd).st_mode) != mode:
            os.fchmod(fd, mode)

    @contextmanager
    def _lock(self, name: str, *, nonblocking: bool = False) -> Iterator[None]:
        with self._relative(self.logs_root, ()) as fd:
            lock_fd = os.open(name, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600, dir_fd=fd)
            try:
                self._check(lock_fd)
                try:
                    fcntl.flock(lock_fd, fcntl.LOCK_EX | (fcntl.LOCK_NB if nonblocking else 0))
                except BlockingIOError as exc:
                    raise ArtifactAccessError("Artifact publisher is already running") from exc
                yield
            finally:
                os.close(lock_fd)

    def _write(self, directory_fd: int, name: str, data: dict) -> None:
        temporary = f".{name}.{uuid.uuid4().hex}.tmp"
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory_fd)
        try:
            with os.fdopen(fd, "w") as stream:
                json.dump(data, stream, sort_keys=True)
                stream.write("\n")
                stream.flush()
                os.fchown(stream.fileno(), -1, self.gid)
                os.fchmod(stream.fileno(), 0o640)
                os.fsync(stream.fileno())
            os.replace(temporary, name, src_dir_fd=directory_fd, dst_dir_fd=directory_fd)
            os.fsync(directory_fd)
        finally:
            try:
                os.unlink(temporary, dir_fd=directory_fd)
            except FileNotFoundError:
                pass

    def _read(self, directory_fd: int, name: str) -> dict:
        fd = os.open(name, FILE_FLAGS, dir_fd=directory_fd)
        with os.fdopen(fd, "r") as stream:
            self._check(stream.fileno())
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ArtifactAccessError("Artifact record exceeds 64 KiB")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ArtifactAccessError("Artifact record must be a JSON object")
        return data

    def _namespace(self, submission_id: str, username: str) -> tuple[str, ...]:
        if not re.fullmatch(r"[a-f0-9]{32}", submission_id):
            raise ArtifactAccessError("Invalid submission ID")
        if username in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9_.-]+", username):
            raise ArtifactAccessError("Invalid artifact username")
        if self.workspace_user is not None:
            if username != self.workspace_user:
                raise ArtifactAccessError("Workspace username mismatch")
            return (submission_id,)
        return username, submission_id

    def _output_parts(self, output_dir: str, username: str) -> tuple[str, ...]:
        if any(part in {".", ".."} for part in output_dir.split("/")):
            raise ArtifactAccessError("Output path contains traversal")
        path = Path(output_dir)
        if self.workspace_user is not None:
            if (username != self.workspace_user or str(path) != output_dir
                    or not path.is_relative_to(self.experiments_root)
                    or len(path.relative_to(self.experiments_root).parts) != 2):
                raise ArtifactAccessError(
                    f"Update output_dir and command/config to the same new path: "
                    f"{self.experiments_root}/<project>/<run-id>"
                )
            return path.relative_to(self.experiments_root).parts
        namespace = self.experiments_root / username
        if str(path) != output_dir or not path.is_absolute() or not path.is_relative_to(namespace) or path == namespace:
            raise ArtifactAccessError(f"output_dir must be a dedicated child of {namespace}")
        return path.relative_to(self.experiments_root).parts

    def _identity(self, path: Path, fd: int) -> RootIdentity:
        info = self._check(fd)
        return RootIdentity(str(path), info.st_dev, info.st_ino, self._filesystem_id(fd))

    def _load(self, manifest: Path) -> Registration:
        try:
            relative = manifest.relative_to(self.logs_root).parts
            if self.workspace_user is not None:
                username = self.workspace_user
                submission_id, filename = relative
            else:
                username, submission_id, filename = relative
        except ValueError as exc:
            raise ArtifactAccessError("Manifest is not in a submission log root") from exc
        parts = self._namespace(submission_id, username)
        if filename != MANIFEST:
            raise ArtifactAccessError("Unexpected registration filename")
        with self._relative(self.logs_root, parts) as fd:
            data = self._read(fd, MANIFEST)
            if data.get("schema_version") != SCHEMA_VERSION or data.get("uid") != self.uid or data.get("gid") != self.gid:
                raise ArtifactAccessError("Registration schema/identity mismatch")
            if data.get("username") != username or data.get("submission_id") != submission_id:
                raise ArtifactAccessError("Registration namespace mismatch")
            output_dir = data.get("output_dir")
            roots_data = data.get("roots")
            phase, error = data.get("phase"), data.get("error")
            created_at = data.get("created_at")
            if not isinstance(output_dir, str) or not isinstance(roots_data, list) or not isinstance(phase, str) or phase not in {"preparing", "ready", "failed"} or not isinstance(error, str) or type(created_at) not in {int, float}:
                raise ArtifactAccessError("Malformed registration")
            if not math.isfinite(created_at):
                raise ArtifactAccessError("Invalid registration timestamp")
            if output_dir:
                self._output_parts(output_dir, username)
            roots = []
            allowed = {str(manifest.parent), output_dir} - {""}
            for item in roots_data:
                if not isinstance(item, dict) or not isinstance(item.get("path"), str) or item["path"] not in allowed:
                    raise ArtifactAccessError("Unapproved registered root")
                if type(item.get("device")) is not int or type(item.get("inode")) is not int:
                    raise ArtifactAccessError("Invalid root identity")
                if not isinstance(item.get("filesystem_id"), str) or not item["filesystem_id"]:
                    raise ArtifactAccessError("Missing stable filesystem identity; Operator review is required")
                roots.append(RootIdentity(item["path"], item["device"], item["inode"], item["filesystem_id"]))
            if not roots or roots[0] != self._identity(manifest.parent, fd):
                raise ArtifactAccessError("Log root identity changed")
            expected = 2 if output_dir else 1
            if phase == "ready" and (len(roots) != expected or len({root.path for root in roots}) != expected):
                raise ArtifactAccessError("Registration is incomplete")
            return Registration(submission_id, username, output_dir, self.uid, self.gid, tuple(roots), phase, error, created_at=created_at)

    def manifests(self) -> list[Path]:
        paths = []
        self.discovery_errors = []
        with self._relative(self.logs_root, ()) as base_fd:
            namespaces = [""] if self.workspace_user is not None else sorted(os.listdir(base_fd))
            for username in namespaces:
                if username.startswith("."):
                    continue
                try:
                    if username and stat.S_ISREG(os.stat(username, dir_fd=base_fd, follow_symlinks=False).st_mode):
                        continue
                    with self._directory(self.logs_root / username) as user_fd:
                        self._check(user_fd, os.fstat(base_fd).st_dev)
                        for submission_id in sorted(os.listdir(user_fd)):
                            if not re.fullmatch(r"[a-f0-9]{32}", submission_id):
                                continue
                            try:
                                fd = os.open(submission_id, DIRECTORY_FLAGS, dir_fd=user_fd)
                            except OSError:
                                paths.append(self.logs_root / username / submission_id / MANIFEST)
                                continue
                            try:
                                try:
                                    os.stat(MANIFEST, dir_fd=fd, follow_symlinks=False)
                                except FileNotFoundError:
                                    continue
                                paths.append(self.logs_root / username / submission_id / MANIFEST)
                            finally:
                                os.close(fd)
                except (OSError, ValueError) as exc:
                    self.discovery_errors.append({"manifest": str(self.logs_root / username), "state": "error", "error": str(exc)})
        return paths

    def _check_overlap(self, output_dir: str) -> None:
        if not output_dir:
            return
        candidate = Path(output_dir)
        manifests = self.manifests()
        if self.discovery_errors:
            raise ArtifactAccessError(f"Cannot check existing reservations: {self.discovery_errors}")
        for manifest in manifests:
            existing = self._load(manifest).output_dir
            if existing and (candidate.is_relative_to(existing) or Path(existing).is_relative_to(candidate)):
                raise ArtifactAccessError(f"Output overlaps an existing reservation: {manifest}")

    def register(
        self, submission_id: str, username: str, output_dir: str = "", *,
        adopt: bool = False, expected_roots: tuple[RootIdentity, ...] = (),
    ) -> Path:
        parts = self._namespace(submission_id, username)
        output_parts = self._output_parts(output_dir, username) if output_dir else ()
        if adopt and len(expected_roots) != (2 if output_dir else 1):
            raise ArtifactAccessError("Legacy adoption requires approved root identities")
        manifest = self.logs_root.joinpath(*parts, MANIFEST)
        with self._lock(".artifact-registration.lock"):
            self._check_overlap(output_dir)
            with self._relative(self.logs_root, parts, create=not adopt, exclusive=not adopt, expected=expected_roots[0] if adopt else None, pin_device=adopt) as log_fd:
                try:
                    os.stat(MANIFEST, dir_fd=log_fd, follow_symlinks=False)
                except FileNotFoundError:
                    pass
                else:
                    raise ArtifactAccessError("Submission already has a registration")
                record = Registration(submission_id, username, output_dir, self.uid, self.gid, (self._identity(manifest.parent, log_fd),))
                self._write(log_fd, MANIFEST, asdict(record))
                try:
                    if output_dir:
                        with self._relative(self.experiments_root, output_parts, create=not adopt, exclusive=not adopt, expected=expected_roots[1] if adopt else None, pin_device=adopt) as output_fd:
                            record = replace(record, roots=(*record.roots, self._identity(Path(output_dir), output_fd)))
                    self._write(log_fd, MANIFEST, asdict(replace(record, phase="ready")))
                except (OSError, ValueError) as exc:
                    self._write(log_fd, MANIFEST, asdict(replace(record, phase="failed", error=str(exc))))
                    raise ArtifactAccessError(f"Preparation failed; reservation retained at {manifest}: {exc}") from exc
        return manifest

    def mark_failed(self, manifest: Path, error: str) -> None:
        record = self._load(manifest)
        with self._relative(self.logs_root, self._namespace(record.submission_id, record.username)) as fd:
            self._write(fd, MANIFEST, asdict(replace(record, phase="failed", error=error)))

    def _walk(self, fd: int, device: int, *, apply: bool, path: Path) -> int:
        info = self._check(fd, device)
        directory = stat.S_ISDIR(info.st_mode)
        if apply:
            self._permissions(fd, directory=directory)
        count = 0 if directory else 1
        if directory:
            for name in os.listdir(fd):
                child_info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if not (stat.S_ISDIR(child_info.st_mode) or stat.S_ISREG(child_info.st_mode)):
                    raise ArtifactAccessError(f"Unsupported artifact (links/special files are refused): {path / name}")
                flags = DIRECTORY_FLAGS if stat.S_ISDIR(child_info.st_mode) else FILE_FLAGS
                child = os.open(name, flags, dir_fd=fd)
                try:
                    count += self._walk(child, device, apply=apply, path=path / name)
                except (OSError, ValueError) as exc:
                    raise ArtifactAccessError(f"{path / name}: {exc}") from exc
                finally:
                    os.close(child)
        return count

    def status(self, manifest: Path, *, now: float | None = None) -> dict:
        try:
            record = self._load(manifest)
            if record.phase != "ready":
                return {"state": "error", "last_checked_at": None, "last_success_at": None, "error": f"Preparation {record.phase}: {record.error}"}
            with self._relative(self.logs_root, self._namespace(record.submission_id, record.username)) as fd:
                try:
                    data = self._read(fd, STATUS)
                except FileNotFoundError:
                    if (time.time() if now is None else now) - record.created_at > STALE_SECONDS:
                        return {"state": "stale", "last_checked_at": None, "last_success_at": None, "error": "No successful artifact check within 60 seconds"}
                    return {"state": "pending", "last_checked_at": None, "last_success_at": None, "error": record.error or None}
            if not isinstance(data.get("state"), str) or data["state"] not in {"published", "error"} or type(data.get("last_checked_at")) not in {int, float}:
                raise ArtifactAccessError("Malformed publication status")
            if not math.isfinite(data["last_checked_at"]):
                raise ArtifactAccessError("Invalid publication timestamp")
            last_success = data.get("last_success_at")
            if last_success is not None and (type(last_success) not in {int, float} or not math.isfinite(last_success)):
                raise ArtifactAccessError("Invalid success timestamp")
            if data["state"] == "published" and last_success is None:
                raise ArtifactAccessError("Published status requires a successful check")
            if data["state"] == "published" and (time.time() if now is None else now) - last_success > STALE_SECONDS:
                data = {**data, "state": "stale", "error": "No successful artifact check within 60 seconds"}
            return data
        except (OSError, ValueError) as exc:
            return {"state": "error", "last_checked_at": None, "last_success_at": None, "error": str(exc)}

    def _reconcile(self, manifest: Path, *, apply: bool) -> dict:
        started = time.time()
        result = {"manifest": str(manifest), "state": "published", "last_checked_at": started, "last_success_at": None, "error": None, "files_checked": 0}
        record = None
        try:
            record = self._load(manifest)
            result["roots"] = [asdict(root) for root in record.roots]
            if record.phase != "ready":
                raise ArtifactAccessError(f"Preparation {record.phase}: {record.error}")
            for root in record.roots:
                base = self.logs_root if root.path == str(manifest.parent) else self.experiments_root
                parts = Path(root.path).relative_to(base).parts
                with self._relative(base, parts, expected=root, publish_parents=apply) as fd:
                    result["files_checked"] += self._walk(fd, os.fstat(fd).st_dev, apply=apply, path=Path(root.path))
            if apply:
                result["last_success_at"] = time.time()
            else:
                result.update(state="pending", dry_run=True)
        except (OSError, ValueError) as exc:
            result.update(state="error", error=str(exc))
        result["last_checked_at"] = time.time()
        if apply and record is not None:
            try:
                self._load(manifest)
                with self._relative(self.logs_root, self._namespace(record.submission_id, record.username)) as fd:
                    previous = self.status(manifest)
                    if result["state"] == "error":
                        result["last_success_at"] = previous.get("last_success_at")
                    self._write(fd, STATUS, result)
            except (OSError, ValueError) as exc:
                result.update(state="error", error=f"{result['error'] or ''}; Cannot persist publication status: {exc}")
        return result

    def reconcile(self, manifest: Path | None = None, *, apply: bool = False) -> list[dict]:
        if not apply:
            paths = [manifest] if manifest else self.manifests()
            return [self._reconcile(path, apply=False) for path in paths] + ([] if manifest else self.discovery_errors)
        with self._lock(".artifact-publisher.lock", nonblocking=True):
            paths = [manifest] if manifest else self.manifests()
            return [self._reconcile(path, apply=True) for path in paths] + ([] if manifest else self.discovery_errors)

    def diagnose(self) -> dict:
        roots = []
        for base in (self.logs_root, self.experiments_root):
            with self._relative(base, ()) as fd:
                roots.append(asdict(self._identity(base, fd)))
                if not os.access(base, os.R_OK | os.W_OK | os.X_OK, effective_ids=True):
                    raise ArtifactAccessError(f"Artifact base is not writable: {base}")
        return {"ready": True, "uid": self.uid, "gid": self.gid, "roots": roots, "enabled": enabled()}


def store_for_manifest(manifest: Path) -> ArtifactAccess:
    if manifest.is_relative_to(LOGS_ROOT):
        return ArtifactAccess()
    username, category, _, filename = manifest.relative_to(WORKSPACE / "users").parts
    if category != "logs" or filename != MANIFEST:
        raise ArtifactAccessError("Unexpected workspace manifest")
    return ArtifactAccess(workspace_user=username)


def reconcile_all(legacy: ArtifactAccess, apply: bool) -> list[dict]:
    results = legacy.reconcile(apply=apply)
    for home in sorted((WORKSPACE / "users").iterdir()):
        try:
            if home.is_symlink() or not home.is_dir():
                raise ArtifactAccessError("Expected a provisioned workspace directory")
            store = ArtifactAccess(workspace_user=home.name, gid=legacy.gid)
            results.extend(store.reconcile(apply=apply))
        except (OSError, ValueError) as exc:
            results.append({"manifest": str(home), "state": "error", "error": str(exc)})
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="action", required=True)
    subparsers.add_parser("diagnose")
    reconcile_parser = subparsers.add_parser("reconcile")
    reconcile_parser.add_argument("--manifest", type=Path)
    reconcile_parser.add_argument("--apply", action="store_true", help="Modify metadata; default is read-only dry-run")
    adopt_parser = subparsers.add_parser("adopt")
    adopt_parser.add_argument("--database", type=Path, default=Path("/storage/SSD2/hank/gpu_training/slurm_history.db"))
    adopt_parser.add_argument("--job-id", required=True)
    adopt_parser.add_argument("--submission-id", required=True)
    adopt_parser.add_argument("--output-dir", required=True)
    adopt_parser.add_argument("--apply", action="store_true")
    for root in ("log", "output"):
        adopt_parser.add_argument(f"--expected-{root}-filesystem-id")
        for attribute in ("device", "inode"):
            adopt_parser.add_argument(f"--expected-{root}-{attribute}", type=int)
    args = parser.parse_args()
    try:
        if args.action == "reconcile" and args.apply and not enabled():
            print(json.dumps({"state": "disabled", "reason": "Artifact access is disabled"}))
            return 0
        if os.geteuid() == 0:
            raise ArtifactAccessError("Run as the non-root artifact owner, not root")
        store = ArtifactAccess()
        if args.action == "diagnose":
            result = store.diagnose()
        elif args.action == "reconcile":
            if args.manifest:
                result = store_for_manifest(args.manifest).reconcile(args.manifest, apply=args.apply)
            else:
                result = reconcile_all(store, args.apply)
        else:
            if not re.fullmatch(r"[0-9]+", args.job_id):
                raise ArtifactAccessError("Legacy job ID must be numeric")
            approved = (
                (args.expected_log_device, args.expected_log_inode, args.expected_log_filesystem_id),
                (args.expected_output_device, args.expected_output_inode, args.expected_output_filesystem_id),
            )
            if args.apply and any(value is None or value == "" for pair in approved for value in pair):
                raise ArtifactAccessError("Apply requires the log/output filesystem ID, device and inode values from the approved dry-run")
            with closing(sqlite3.connect(f"file:{quote(str(args.database))}?mode=ro", uri=True)) as conn:
                rows = conn.execute("SELECT submission_id, username, log_path FROM jobs WHERE job_id = ? AND submission_id = ?", (args.job_id, args.submission_id)).fetchall()
                if args.apply:
                    columns = {row[1] for row in conn.execute("PRAGMA table_info(jobs)")}
                    if not {"output_dir", "artifact_manifest_path"}.issubset(columns):
                        raise ArtifactAccessError("Candidate additive database migration is required before adoption")
            if len(rows) != 1:
                raise ArtifactAccessError("Legacy job/submission mapping must resolve to exactly one row")
            submission_id, username, log_path = rows[0]
            if not all(isinstance(value, str) and value for value in (submission_id, username, log_path)):
                raise ArtifactAccessError("Legacy row lacks submission/user/log metadata")
            expected_log = store.logs_root / username / submission_id / f"slurm_{args.job_id}.out"
            if Path(log_path) != expected_log:
                raise ArtifactAccessError("Legacy log path does not match the recorded submission")
            parts = store._namespace(submission_id, username)
            output_parts = store._output_parts(args.output_dir, username)
            store._check_overlap(args.output_dir)
            roots = []
            for base, components in ((store.logs_root, parts), (store.experiments_root, output_parts)):
                with store._relative(base, components) as fd:
                    store._walk(fd, os.fstat(fd).st_dev, apply=False, path=base.joinpath(*components))
                    roots.append(asdict(store._identity(base.joinpath(*components), fd)))
            if args.apply:
                expected = (
                    RootIdentity(str(expected_log.parent), args.expected_log_device, args.expected_log_inode, args.expected_log_filesystem_id),
                    RootIdentity(args.output_dir, args.expected_output_device, args.expected_output_inode, args.expected_output_filesystem_id),
                )
                manifest = store.register(submission_id, username, args.output_dir, adopt=True, expected_roots=expected)
                try:
                    with closing(sqlite3.connect(f"file:{quote(str(args.database))}?mode=rw", uri=True)) as conn, conn:
                        updated = conn.execute(
                            "UPDATE jobs SET output_dir = ?, artifact_manifest_path = ? "
                            "WHERE job_id = ? AND submission_id = ? AND username = ? AND log_path = ? "
                            "AND COALESCE(output_dir, '') = '' AND COALESCE(artifact_manifest_path, '') = ''",
                            (args.output_dir, str(manifest), args.job_id, submission_id, username, log_path),
                        )
                        if updated.rowcount != 1:
                            raise ArtifactAccessError(f"Legacy metadata changed; registration retained at {manifest}")
                except sqlite3.Error as exc:
                    raise ArtifactAccessError(f"Legacy metadata finalization failed; registration retained at {manifest}: {exc}") from exc
                result = {"manifest": str(manifest), "roots": roots, "state": "pending", "job_id": args.job_id, "submission_id": submission_id}
            else:
                result = {"dry_run": True, "job_id": args.job_id, "submission_id": submission_id, "username": username, "roots": roots}
        print(json.dumps(result, sort_keys=True))
        return 1 if isinstance(result, list) and any(item["state"] == "error" for item in result) else 0
    except (OSError, ValueError, sqlite3.Error) as exc:
        print(json.dumps({"state": "error", "error": str(exc)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
