import base64
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import time
from types import SimpleNamespace
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import uuid
from zipfile import ZipFile

from fastapi.testclient import TestClient

from artifact_access import ArtifactAccess, ArtifactAccessError, RootIdentity, MANIFEST, STATUS, main, reconcile_all
import slurm_server


class ArtifactFixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.logs = self.root / "logs"
        self.outputs = self.root / "experiments"
        for path in (self.logs, self.outputs):
            path.mkdir(mode=0o750)
            path.chmod(0o2750)
        self.store = ArtifactAccess(self.logs, self.outputs, gid=os.getegid())
        with self.store._directory(self.logs) as fd:
            self.filesystem_id = self.store._filesystem_id(fd)

    def register(self, output="alice/run"):
        path = self.outputs / output if output else None
        manifest = self.store.register(uuid.uuid4().hex, "alice", str(path) if path else "")
        return manifest, path

    def private_file(self, path, content=b"checkpoint bytes"):
        path.write_bytes(content)
        path.chmod(0o600)
        return path


class ArtifactRegistrationTests(ArtifactFixture):
    def test_operator_adoption_requires_pinned_roots_and_preserves_existing_bytes(self):
        for changed in ("inode", "device", "filesystem", None):
            submission = uuid.uuid4().hex
            log = self.logs / "alice" / submission
            log.mkdir(parents=True)
            output = self.outputs / "alice" / submission
            output.mkdir(parents=True)
            checkpoint = self.private_file(output / "checkpoint")
            log_info, output_info = log.stat(), output.stat()
            roots = (
                RootIdentity(str(log), log_info.st_dev, log_info.st_ino, self.filesystem_id),
                RootIdentity(
                    str(output), output_info.st_dev + int(changed == "device"),
                    output_info.st_ino + int(changed == "inode"),
                    "replacement" if changed == "filesystem" else self.filesystem_id,
                ),
            )
            with self.assertRaisesRegex(ArtifactAccessError, "approved root"):
                self.store.register(submission, "alice", str(output), adopt=True)
            if changed:
                with self.assertRaisesRegex(ArtifactAccessError, "identity changed"):
                    self.store.register(submission, "alice", str(output), adopt=True, expected_roots=roots)
                self.assertEqual(stat.S_IMODE(checkpoint.stat().st_mode), 0o600)
            else:
                manifest = self.store.register(submission, "alice", str(output), adopt=True, expected_roots=roots)
                self.assertEqual(self.store.reconcile(manifest, apply=True)[0]["state"], "published")
                self.assertEqual(stat.S_IMODE(checkpoint.stat().st_mode), 0o640)
            self.assertEqual(checkpoint.read_bytes(), b"checkpoint bytes")

    def test_namespace_existing_and_overlapping_paths_are_rejected(self):
        existing = self.outputs / "alice" / "existing"
        existing.mkdir(parents=True)
        for path in (self.outputs / "bob" / "run", self.outputs / "alice",
                     self.outputs / "alice" / ".." / "escape", existing):
            with self.subTest(path=path):
                with self.assertRaises((OSError, ValueError)):
                    self.store.register(uuid.uuid4().hex, "alice", str(path))
        manifest, output = self.register("alice/project/run")
        for path in (output, output / "child", output.parent):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ArtifactAccessError, "overlaps"):
                    self.store.register(uuid.uuid4().hex, "alice", str(path))
        self.assertEqual(self.store._load(manifest).phase, "ready")

    def test_symlink_parent_is_not_followed(self):
        external = self.root / "external"
        external.mkdir()
        (self.outputs / "alice").symlink_to(external, target_is_directory=True)
        with self.assertRaisesRegex(ArtifactAccessError, "reservation retained"):
            self.store.register(uuid.uuid4().hex, "alice", str(self.outputs / "alice" / "run"))
        self.assertFalse((external / "run").exists())

    def test_concurrent_same_output_has_one_winner_and_separate_outputs_work(self):
        output = str(self.outputs / "alice" / "same")

        def reserve(_):
            try:
                return self.store.register(uuid.uuid4().hex, "alice", output)
            except ArtifactAccessError:
                return None

        with ThreadPoolExecutor(max_workers=4) as executor:
            results = list(executor.map(reserve, range(4)))
        self.assertEqual(sum(result is not None for result in results), 1)
        first, _ = self.register("alice/other")
        self.assertTrue(first.exists())

    def test_failed_preparation_is_durable_and_not_reused(self):
        manifest, output = self.register()
        self.store.mark_failed(manifest, "source unavailable")
        restarted = ArtifactAccess(self.logs, self.outputs, gid=os.getegid())
        self.assertEqual(restarted.status(manifest)["state"], "error")
        self.assertIn("source unavailable", restarted.status(manifest)["error"])
        with self.assertRaisesRegex(ArtifactAccessError, "overlaps"):
            restarted.register(uuid.uuid4().hex, "alice", str(output / "another-job"))
        self.assertTrue(output.exists())


class ArtifactPublicationTests(ArtifactFixture):
    def test_remount_recovers_with_new_device_number_and_same_filesystem(self):
        with patch.object(ArtifactAccess, "_filesystem_id", return_value="nfs:original"):
            manifest, output = self.register()
            checkpoint = self.private_file(output / "checkpoint")
            original_fstat = os.fstat

            def remounted_stat(fd):
                values = list(original_fstat(fd))
                values[2] += 1000
                return os.stat_result(values)

            with patch("artifact_access.os.fstat", side_effect=remounted_stat):
                restarted = ArtifactAccess(self.logs, self.outputs, gid=os.getegid())
                result = restarted.reconcile(manifest, apply=True)[0]
            self.assertEqual(result["state"], "published", result)
            self.assertEqual(stat.S_IMODE(checkpoint.stat().st_mode), 0o640)
            self.assertEqual(checkpoint.read_bytes(), b"checkpoint bytes")

    def test_replaced_filesystem_with_reused_device_and_inode_is_rejected(self):
        with patch.object(ArtifactAccess, "_filesystem_id", return_value="nfs:original"):
            manifest, output = self.register()
            checkpoint = self.private_file(output / "checkpoint")
        with patch.object(ArtifactAccess, "_filesystem_id", return_value="nfs:replacement"):
            restarted = ArtifactAccess(self.logs, self.outputs, gid=os.getegid())
            result = restarted.reconcile(manifest, apply=True)[0]
        self.assertEqual(result["state"], "error", result)
        self.assertEqual(stat.S_IMODE(checkpoint.stat().st_mode), 0o600)
        self.assertEqual(checkpoint.read_bytes(), b"checkpoint bytes")

    def test_records_without_stable_identity_require_operator_review(self):
        manifest, output = self.register()
        checkpoint = self.private_file(output / "checkpoint")
        data = json.loads(manifest.read_text())
        for root in data["roots"]:
            root.pop("filesystem_id")
        for version in (1, 2):
            with self.subTest(version=version):
                data["schema_version"] = version
                manifest.write_text(json.dumps(data))
                result = self.store.reconcile(manifest, apply=True)[0]
                self.assertEqual(result["state"], "error", result)
                self.assertEqual(stat.S_IMODE(checkpoint.stat().st_mode), 0o600)

    def test_dry_run_then_publish_100_private_files_without_markers_or_byte_changes(self):
        manifest, output = self.register()
        nested = output / "nested"
        nested.mkdir(mode=0o700)
        files = [self.private_file(nested / f"{index}.bin", str(index).encode()) for index in range(100)]
        checksum = hashlib.sha256(b"".join(path.read_bytes() for path in files)).hexdigest()
        dry_run = self.store.reconcile(manifest)[0]
        self.assertEqual(dry_run["state"], "pending")
        self.assertTrue(dry_run["dry_run"])
        self.assertFalse((manifest.parent / STATUS).exists())
        self.assertEqual(stat.S_IMODE(files[0].stat().st_mode), 0o600)
        started = time.monotonic()
        result = self.store.reconcile(manifest, apply=True)[0]
        self.assertEqual(result["state"], "published", result)
        self.assertLess(time.monotonic() - started, 60)
        self.assertTrue(all(stat.S_IMODE(path.stat().st_mode) == 0o640 for path in files))
        self.assertEqual(stat.S_IMODE(nested.stat().st_mode), 0o2750)
        self.assertEqual(hashlib.sha256(b"".join(path.read_bytes() for path in files)).hexdigest(), checksum)
        restarted = ArtifactAccess(self.logs, self.outputs, gid=os.getegid())
        self.assertEqual(restarted.status(manifest)["state"], "published")
        self.assertEqual(restarted.status(manifest, now=result["last_checked_at"] + 61)["state"], "stale")
        self.assertEqual(restarted.reconcile(manifest, apply=True)[0]["state"], "published")

    def test_links_and_special_files_fail_without_mutating_external_input(self):
        external = self.private_file(self.root / "dataset.bin")
        original = external.stat()
        for kind in ("symlink", "hardlink", "fifo"):
            with self.subTest(kind=kind):
                manifest, output = self.register(f"alice/{kind}")
                unsafe = output / "unsafe"
                if kind == "symlink":
                    unsafe.symlink_to(external)
                elif kind == "hardlink":
                    os.link(external, unsafe)
                else:
                    os.mkfifo(unsafe)
                result = self.store.reconcile(manifest, apply=True)[0]
                self.assertEqual(result["state"], "error", result)
                self.assertEqual(external.stat().st_mode, original.st_mode)
                self.assertEqual(external.stat().st_gid, original.st_gid)
                self.assertEqual(external.read_bytes(), b"checkpoint bytes")

    def test_replaced_root_is_not_modified(self):
        manifest, output = self.register()
        output.rename(output.with_name("original"))
        output.mkdir(mode=0o700)
        output.chmod(0o700)
        replacement = self.private_file(output / "unregistered")
        result = self.store.reconcile(manifest, apply=True)[0]
        self.assertEqual(result["state"], "error", result)
        self.assertIn("identity changed", result["error"])
        self.assertEqual(stat.S_IMODE(replacement.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o700)

    def test_owner_filesystem_and_acl_errors_are_explicit_and_do_not_change_file(self):
        manifest, output = self.register()
        target = self.private_file(output / "private")
        original_fstat = os.fstat
        target_inode = target.stat().st_ino
        for index in (4, 2):
            def changed_stat(fd):
                info = original_fstat(fd)
                if info.st_ino == target_inode:
                    values = list(info)
                    values[index] += 1
                    return os.stat_result(values)
                return info

            with self.subTest(index=index), patch("artifact_access.os.fstat", side_effect=changed_stat):
                result = self.store.reconcile(manifest, apply=True)[0]
                self.assertEqual(result["state"], "error", result)
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
        original_listxattr = os.listxattr

        def acl(fd):
            return ["system.posix_acl_access"] if os.fstat(fd).st_ino == target_inode else original_listxattr(fd)

        with patch("artifact_access.os.listxattr", side_effect=acl):
            result = self.store.reconcile(manifest, apply=True)[0]
        self.assertEqual(result["state"], "error", result)
        self.assertIn("ACL present", result["error"])
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)

    def test_one_failed_record_does_not_block_others_and_retry_recovers(self):
        bad, bad_output = self.register("alice/bad")
        good, good_output = self.register("alice/good")
        unsafe = bad_output / "unsafe"
        unsafe.symlink_to(self.root)
        checkpoint = self.private_file(good_output / "checkpoint")
        results = self.store.reconcile(apply=True)
        self.assertEqual({result["state"] for result in results}, {"error", "published"})
        self.assertEqual(stat.S_IMODE(checkpoint.stat().st_mode), 0o640)
        self.assertEqual(self.store.status(bad)["state"], "error")
        unsafe.unlink()
        self.assertTrue(all(result["state"] == "published" for result in self.store.reconcile(apply=True)))
        self.assertEqual(self.store.status(good)["state"], "published")

    def test_no_registration_does_not_scan_outputs_and_passes_cannot_overlap(self):
        untouched = self.private_file(self.outputs / "not-registered")
        self.assertEqual(self.store.reconcile(apply=True), [])
        self.assertEqual(stat.S_IMODE(untouched.stat().st_mode), 0o600)
        with self.store._lock(".artifact-publisher.lock", nonblocking=True):
            with self.assertRaisesRegex(ArtifactAccessError, "already running"):
                self.store.reconcile(apply=True)
        self.assertTrue(self.store.diagnose()["ready"])

    def test_missing_check_becomes_stale_and_malformed_registration_is_not_success(self):
        manifest, _ = self.register()
        record = self.store._load(manifest)
        self.assertEqual(self.store.status(manifest)["state"], "pending")
        self.assertEqual(self.store.status(manifest, now=record.created_at + 61)["state"], "stale")
        manifest.write_text('{"schema_version": 999}')
        result = self.store.reconcile(manifest, apply=True)[0]
        self.assertEqual(result["state"], "error", result)
        self.assertIn("mismatch", result["error"])


class ArtifactFilesystemIdentityTests(ArtifactFixture):
    def test_nfs_identity_survives_device_change_but_distinguishes_servers(self):
        identities = []
        with self.store._directory(self.logs) as fd:
            original = os.fstat(fd)
            for change, server in ((0, "c0000201"), (1000, "c0000201"), (0, "c0000202")):
                values = list(original)
                values[2] += change
                device = f"{os.major(values[2])}:{os.minor(values[2])}"
                metadata = [
                    f"1 0 {device} / /fixtures rw - nfs4 example:/volume rw\n",
                    f"NV SERVER PORT DEV FSID FSC\nv4 {server} 801 {device} abcdef:0 no\n",
                ]
                with patch("artifact_access.os.fstat", return_value=os.stat_result(values)), \
                        patch("artifact_access.Path.read_text", side_effect=metadata):
                    identities.append(self.store._filesystem_id(fd))
        self.assertEqual(identities[0], identities[1])
        self.assertNotEqual(identities[0], identities[2])

    def test_unavailable_or_invalid_stable_identity_is_not_accepted(self):
        with self.store._directory(self.logs) as fd:
            info = os.fstat(fd)
            device = f"{os.major(info.st_dev)}:{os.minor(info.st_dev)}"
            mount = f"1 0 {device} / /fixtures rw - nfs4 example:/volume rw\n"
            for volume in ("", f"v4 c0000201 801 {device} 0:0 no\n",
                           f"v4 c0000201 801 {device} invalid no\n"):
                with self.subTest(volume=volume), \
                        patch("artifact_access.Path.read_text", side_effect=[mount, volume]):
                    with self.assertRaisesRegex(ArtifactAccessError, "NFS identity"):
                        self.store._filesystem_id(fd)
            with patch("artifact_access.Path.read_text", return_value=mount.replace("nfs4", "ext4")), \
                    patch("artifact_access.os.fstatvfs", return_value=SimpleNamespace(f_fsid=0)):
                with self.assertRaisesRegex(ArtifactAccessError, "identity is unavailable"):
                    self.store._filesystem_id(fd)
            with patch("artifact_access.Path.read_text", side_effect=PermissionError("mount metadata denied")):
                with self.assertRaisesRegex(PermissionError, "mount metadata denied"):
                    self.store._filesystem_id(fd)


class ArtifactApiTests(ArtifactFixture):
    def setUp(self):
        super().setUp()
        for patcher in (
            patch.dict(os.environ, GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED="1"),
            patch("artifact_access.WORKSPACE", self.root),
            patch.object(slurm_server, "GENERATED_SCRIPTS_DIR", self.root / "scripts"),
            patch.object(slurm_server, "DB_PATH", self.root / "history.db"),
            patch("artifact_access.grp.getgrnam", return_value=SimpleNamespace(gr_gid=os.getegid())),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        slurm_server.init_db()
        self.client = TestClient(slurm_server.create_http_app())
        self.current = ArtifactAccess(workspace_user="alice")
        for base in (self.current.logs_root, self.current.experiments_root):
            base.mkdir(parents=True)
            base.chmod(0o2750)
        self.payload = {"command": "python train.py", "username": "alice", "venv": "test", "output_dir": str(self.current.experiments_root / "project/run")}

    def delivery_fixture(self, job_id="602", publish=True):
        sid = uuid.uuid4().hex
        output = self.current.experiments_root / "project" / job_id
        manifest = self.current.register(sid, "alice", str(output))
        slurm_server.record_submission(
            submission_id=sid, job_id=job_id, username="alice", job_name="demo",
            command="fixture", gpu=1, output_dir=str(output), artifact_manifest_path=str(manifest),
        )
        (output / "samples").mkdir()
        self.private_file(output / "samples/test.mp4", b"abcdef")
        self.private_file(output / "config.yaml", b"lora:\n  rank: 16\noptimization:\n  learning_rate: 5.0e-05\n")
        self.private_file(manifest.parent / f"slurm_{job_id}.out",
                          b"Step 20/1000 - Loss: 0.2180, LR: 0.1\nPeak GPU memory: 29.42 GB")
        if publish:
            self.assertEqual(self.current.reconcile(manifest, apply=True)[0]["state"], "published")
        return output, manifest

    @patch.dict(os.environ, GPU_PLATFORM_ARTIFACT_DELIVERY_ENABLED="1")
    def test_delivery_chunk_version_compare_and_zip(self):
        output, manifest = self.delivery_fixture()
        self.delivery_fixture("603")
        files = self.client.get("/artifacts/602").json()["files"]
        self.assertEqual([f["path"] for f in files], ["config.yaml", "samples/test.mp4"])
        request = {"path": files[1]["path"], "version": files[1]["version"], "length": 3}
        url = "/artifacts/602/download"
        first = self.client.post(url, json=request).json()
        self.assertFalse(first["eof"])
        self.assertEqual(first["chunk_sha256"], hashlib.sha256(b"abc").hexdigest())
        request["offset"] = first["next_offset"]
        last = self.client.post(url, json=request).json()
        self.assertTrue(last["eof"])
        self.assertEqual(base64.b64decode(last["data_base64"]), b"def")
        results = self.client.post("/experiments/compare", json=["603", "602"]).json()["experiments"]
        self.assertEqual([r["job_id"] for r in results], ["603", "602"])
        self.assertEqual(results[0]["learning_rate"], 5e-5)
        self.assertEqual(results[0]["rank"], 16)
        self.assertEqual(results[0]["last_logged_loss"], 0.218)
        self.assertEqual(results[0]["sampled_peak_gb"], 29.42)
        exports = self.root / "exports"
        exports.mkdir()
        exports.chmod(0o2750)
        with patch("artifact_delivery.EXPORT_ROOT", exports):
            result = self.client.post("/artifacts/602/export").json()
            archive = exports / (manifest.parent.name + ".zip")
            self.assertEqual(result["archive"], str(archive))
            self.assertEqual(stat.S_IMODE(archive.stat().st_mode), 0o640)
            with ZipFile(archive) as bundle:
                self.assertEqual(bundle.namelist(), ["config.yaml", "samples/test.mp4"])
                self.assertEqual(bundle.read("samples/test.mp4"), b"abcdef")
        (output / "samples/test.mp4").write_bytes(b"changed")
        self.assertEqual(self.client.post(url, json=request).status_code, 409)

    @patch.dict(os.environ, GPU_PLATFORM_ARTIFACT_DELIVERY_ENABLED="1")
    def test_delivery_rejects_unpublished_changed_and_unsafe_files(self):
        output, manifest = self.delivery_fixture(publish=False)
        url = "/artifacts/602"
        self.assertEqual(self.client.get(url).status_code, 409)
        self.current.reconcile(manifest, apply=True)
        item = self.client.get(url).json()["files"][1]
        with patch.dict(os.environ, GPU_PLATFORM_ARTIFACT_DELIVERY_ENABLED="0"):
            self.assertEqual(self.client.get(url).status_code, 403)
        with patch("artifact_access.time.time", return_value=time.time() + 120):
            self.assertEqual(self.client.get(url).status_code, 409)
        for path in ("../config.yaml", "/etc/passwd", "samples/../config.yaml", ".private"):
            response = self.client.post(url + "/download", json={"path": path, "version": item["version"]})
            self.assertEqual(response.status_code, 409)
        self.private_file(output / "new")
        self.assertEqual(self.client.get(url).status_code, 409)
        (output / "new").unlink()
        (output / "samples").rename(output / "original")
        (output / "samples").symlink_to(output / "original")
        self.assertEqual(self.client.post(url + "/download", json={
            "path": item["path"], "version": item["version"],
        }).status_code, 409)
        self.assertEqual(self.client.post(url + "/export").status_code, 409)
        self.assertEqual(self.client.post("/experiments/compare", json=["602", "602"]).status_code, 400)

    @patch("slurm_server.run_cmd")
    @patch("slurm_server.prepare_submission_source")
    def test_manifest_precedes_sbatch_and_history_preserves_independent_status(self, prepare, run):
        prepare.return_value = {"run_path": "/tmp/repo", "source_commit": "abc", "source_identity": "fixture"}

        def sbatch(_):
            manifest, = self.current.manifests()
            self.assertEqual(self.current._load(manifest).phase, "ready")
            return "Submitted batch job 123", "", 0

        run.side_effect = sbatch
        response = self.client.post("/submit", json=self.payload)
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()
        self.assertTrue(result["output_registered"])
        self.assertEqual(result["artifact_access"]["state"], "pending")
        self.assertEqual(Path(result["artifact_manifest_path"]).parent, Path(result["log_path"]).parent)
        legacy, _ = self.register()
        published = reconcile_all(self.store, apply=True)
        self.assertEqual({r["manifest"] for r in published}, {str(legacy), result["artifact_manifest_path"]})
        self.assertTrue(all(r["state"] == "published" for r in published), published)
        history = self.client.get("/history").json()["jobs"][0]
        self.assertEqual(history["status"], "submitted")
        self.assertEqual(history["artifact_access"]["state"], "published")
        self.assertEqual(history["output_dir"], self.payload["output_dir"])

    @patch("slurm_server.run_cmd")
    @patch("slurm_server.prepare_submission_source")
    def test_disabled_and_invalid_output_never_submit(self, prepare, run):
        with patch.dict(os.environ, GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED="0"):
            response = self.client.post("/submit", json=self.payload)
            self.assertEqual(response.status_code, 400)
            self.assertIn("disabled", response.text)
        for output in (str(self.outputs / "alice/project/run"), str(self.current.experiments_root / "run"),
                       str(self.root / "users/bob/experiments/project/run"), str(self.outputs / "alice"),
                       str(self.outputs / "alice" / ".." / "outside")):
            response = self.client.post("/submit", json={**self.payload, "output_dir": output})
            self.assertEqual(response.status_code, 400, response.text)
        self.assertEqual(self.current.manifests(), [])
        (self.current.experiments_root / "project").symlink_to(self.outputs)
        response = self.client.post("/submit", json=self.payload)
        self.assertEqual(response.status_code, 400, response.text)
        self.assertFalse((self.outputs / "run").exists())
        run.assert_not_called()
        prepare.assert_not_called()

    @patch("slurm_server.run_cmd")
    @patch("slurm_server.prepare_submission_source", side_effect=slurm_server.SourcePreparationError("missing source"))
    def test_source_failure_keeps_failed_registration_without_sbatch(self, prepare, run):
        response = self.client.post("/submit", json=self.payload)
        self.assertEqual(response.status_code, 400)
        manifest, = self.current.manifests()
        self.assertEqual(self.current._load(manifest).phase, "failed")
        self.assertIn("Submission preparation or sbatch failed", self.current.status(manifest)["error"])
        self.assertNotIn("missing source", manifest.read_text())
        self.assertIn("missing source", response.text)
        self.assertTrue(Path(self.payload["output_dir"]).exists())
        run.assert_not_called()

    def test_operator_legacy_adoption_updates_only_matching_job_metadata(self):
        submission = uuid.uuid4().hex
        log_root = self.logs / "alice" / submission
        log_root.mkdir(parents=True)
        output = self.outputs / "alice" / "legacy"
        output.mkdir(parents=True)
        slurm_server.record_submission(
            submission_id=submission, job_id="551", username="alice", job_name="legacy",
            command="private command", gpu=1, log_path=str(log_root / "slurm_551.out"),
        )
        log_info, output_info = log_root.stat(), output.stat()
        argv = [
            "artifact_access.py", "adopt", "--database", str(self.root / "history.db"),
            "--job-id", "551", "--submission-id", submission, "--output-dir", str(output),
            "--expected-log-device", str(log_info.st_dev), "--expected-log-inode", str(log_info.st_ino),
            "--expected-output-device", str(output_info.st_dev), "--expected-output-inode", str(output_info.st_ino),
            "--expected-log-filesystem-id", self.filesystem_id,
            "--expected-output-filesystem-id", self.filesystem_id,
            "--apply",
        ]
        with patch("sys.argv", argv), patch("artifact_access.ArtifactAccess", return_value=self.store), \
                patch("artifact_access.os.geteuid", return_value=self.store.uid or 1), \
                patch("sys.stdout", new_callable=io.StringIO) as stdout:
            self.assertEqual(main(), 0, stdout.getvalue())
        row = slurm_server.get_submission(submission)
        self.assertEqual(row["output_dir"], str(output))
        self.assertEqual(row["artifact_manifest_path"], str(log_root / MANIFEST))
        self.assertEqual(row["status"], "submitted")
        self.assertNotIn("private command", (log_root / MANIFEST).read_text())


if __name__ == "__main__":
    unittest.main()
