"""Bounded delivery of published experiment outputs for the trusted team."""

import base64
from contextlib import ExitStack, contextmanager
import hashlib
import math
import os
from pathlib import Path
import re
import stat
import uuid
from zipfile import ZipFile

from artifact_access import (
    ArtifactAccessError, DIRECTORY_FLAGS, FILE_FLAGS, WORKSPACE, store_for_manifest,
)


EXPORT_ROOT = WORKSPACE / "_system" / "exports"
MAX_CHUNK = 256 * 1024
MAX_EXPORT = 2 * 1024**3


def _parts(path: str) -> list[str]:
    parts = path.split("/")
    if (len(parts) > 16 or len(path) > 1024 or "\\" in path or ":" in path
            or not path.isprintable() or any(not p or p.startswith(".") for p in parts)):
        raise ArtifactAccessError("Expected a visible relative artifact path")
    return parts


def _version(info: os.stat_result) -> str:
    fields = (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
    return hashlib.sha256(str(fields).encode()).hexdigest()


class PublishedOutput:
    def __init__(self, row: dict):
        if not row.get("output_dir") or not row.get("artifact_manifest_path"):
            raise ArtifactAccessError("No registered output")
        self.manifest = Path(row["artifact_manifest_path"])
        self.store = store_for_manifest(self.manifest)
        self.record = self.store._load(self.manifest)
        if (self.record.phase != "ready" or self.record.username != row["username"]
                or self.record.submission_id != row["submission_id"]
                or self.record.output_dir != row["output_dir"]
                or self.store.status(self.manifest)["state"] != "published"):
            raise ArtifactAccessError("Registration mismatch or output not freshly published")
        self.job_id = row["job_id"]
        self.commit = row["source_commit"]

    def _published(self, fd: int, device: int) -> os.stat_result:
        info = self.store._check(fd, device)
        modes = {0o050} if stat.S_ISDIR(info.st_mode) else {0o040, 0o050}
        if info.st_gid != self.store.gid or (info.st_mode & 0o070) not in modes:
            raise ArtifactAccessError("Artifact is not published for team reading")
        return info

    @contextmanager
    def _root(self):
        parts = self.store._output_parts(self.record.output_dir, self.record.username)
        with self.store._relative(self.store.experiments_root, parts, expected=self.record.roots[1]) as fd:
            self._published(fd, os.fstat(fd).st_dev)
            yield fd

    @contextmanager
    def _child(self, parent: int, name: str, directory: bool):
        before = os.stat(name, dir_fd=parent, follow_symlinks=False)
        if not (stat.S_ISDIR(before.st_mode) if directory else stat.S_ISREG(before.st_mode)):
            raise ArtifactAccessError("Unexpected artifact type")
        fd = os.open(name, DIRECTORY_FLAGS if directory else FILE_FLAGS, dir_fd=parent)
        try:
            info = self._published(fd, os.fstat(parent).st_dev)
            if not os.path.samestat(before, info):
                raise ArtifactAccessError("Artifact replaced during access")
            yield fd, info
        finally:
            os.close(fd)

    def inventory(self) -> dict:
        files = []
        count = 0

        def walk(parent, prefix):
            nonlocal count
            with os.scandir(parent) as entries:
                for entry in entries:
                    count += 1
                    if count > 1000:
                        raise ArtifactAccessError("Output exceeds 1000 entries")
                    if entry.name.startswith("."):
                        continue
                    path = prefix + entry.name
                    _parts(path)
                    directory = entry.is_dir(follow_symlinks=False)
                    with self._child(parent, entry.name, directory) as (fd, info):
                        if directory:
                            walk(fd, path + "/")
                        else:
                            files.append({"path": path, "size": info.st_size, "version": _version(info)})

        with self._root() as root:
            walk(root, "")
        files.sort(key=lambda f: f["path"])
        return {"job_id": self.job_id, "submission_id": self.record.submission_id,
                "source_commit": self.commit, "files": files,
                "total_bytes": sum(f["size"] for f in files)}

    @contextmanager
    def _file(self, path: str, version: str):
        parts = _parts(path)

        with self._root() as parent, ExitStack() as stack:
            for name in parts[:-1]:
                parent, _ = stack.enter_context(self._child(parent, name, True))
            fd, info = stack.enter_context(self._child(parent, parts[-1], False))
            if version != _version(info):
                raise ArtifactAccessError("Version changed; list again")
            yield fd, info.st_size
            if version != _version(os.fstat(fd)):
                raise ArtifactAccessError("Artifact changed during transfer")

    def download(self, path: str, version: str, offset: int, length: int) -> dict:
        if offset < 0 or not 1 <= length <= MAX_CHUNK:
            raise ArtifactAccessError("Invalid offset or chunk length")
        with self._file(path, version) as (fd, size):
            if offset > size:
                raise ArtifactAccessError("Offset exceeds file size")
            data = os.pread(fd, min(length, size - offset), offset)
            if not data and offset < size:
                raise ArtifactAccessError("Unexpected end of file")
        end = offset + len(data)
        return {"path": path, "version": version, "size": size, "offset": offset,
                "next_offset": end, "eof": end == size,
                "data_base64": base64.b64encode(data).decode("ascii"),
                "chunk_sha256": hashlib.sha256(data).hexdigest()}

    def summary(self) -> dict:
        result = self.inventory()
        files = result.pop("files")
        result.update(file_count=len(files), videos=sum(f["path"].endswith(".mp4") for f in files),
                      weights_bytes=sum(f["size"] for f in files if f["path"].endswith(".safetensors")))
        config = next((f for f in files if f["path"] == "config.yaml"), None)
        if config and config["size"] <= MAX_CHUNK:
            with self._file(config["path"], config["version"]) as (fd, size):
                text = os.read(fd, size).decode("utf-8")
            for section, key in (("lora", "rank"), ("lora", "alpha"), ("optimization", "learning_rate")):
                block = re.search(rf"^{section}:\n((?:  .*(?:\n|$))*)", text, re.M)
                match = block and re.search(rf"^  {key}: (\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)$", block[1], re.M)
                if match:
                    value = float(match[1])
                    if not math.isfinite(value):
                        raise ArtifactAccessError(f"Invalid {key}")
                    result[key] = value
        parts = self.store._namespace(self.record.submission_id, self.record.username)
        with self.store._relative(self.store.logs_root, parts, expected=self.record.roots[0]) as root:
            self._published(root, os.fstat(root).st_dev)
            name = f"slurm_{self.job_id}.out"
            try:
                with self._child(root, name, False) as (fd, info):
                    tail = os.pread(fd, MAX_CHUNK, max(0, info.st_size - MAX_CHUNK))
            except FileNotFoundError:
                result["log_status"] = "missing"
                return result
        losses = re.findall(rb"Step (\d{1,12})/\d+ - Loss: (\d{1,12}\.\d+),", tail)
        peaks = re.findall(rb"Peak GPU memory: (\d{1,12}\.\d+) GB", tail)
        if losses:
            result.update(last_logged_step=int(losses[-1][0]), last_logged_loss=float(losses[-1][1]))
        if peaks:
            result["sampled_peak_gb"] = float(peaks[-1])
        return result

    def export(self) -> dict:
        listing = self.inventory()
        if not listing["files"] or listing["total_bytes"] > MAX_EXPORT:
            raise ArtifactAccessError("Export requires nonempty output up to 2 GiB")
        filename = self.record.submission_id + ".zip"
        temporary = "." + uuid.uuid4().hex
        with self.store._relative(EXPORT_ROOT, ()) as directory:
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
            try:
                with os.fdopen(fd, "wb") as stream:
                    with ZipFile(stream, "w") as archive:
                        for item in listing["files"]:
                            with self._file(item["path"], item["version"]) as (source, remaining):
                                with archive.open(item["path"], "w", force_zip64=True) as target:
                                    while remaining:
                                        data = os.read(source, min(remaining, MAX_CHUNK))
                                        if not data:
                                            raise ArtifactAccessError("Truncated export source")
                                        target.write(data)
                                        remaining -= len(data)
                    stream.flush()
                    self.store._permissions(fd, directory=False)
                    os.fsync(fd)
                os.replace(temporary, filename, src_dir_fd=directory, dst_dir_fd=directory)
            finally:
                try:
                    os.unlink(temporary, dir_fd=directory)
                except FileNotFoundError:
                    pass
        return {"job_id": self.job_id, "archive": str(EXPORT_ROOT / filename),
                "file_count": len(listing["files"]), "source_bytes": listing["total_bytes"]}
