import hashlib
from pathlib import Path
import subprocess
import tarfile
import tempfile
import os
import json
import sys
import shutil
import unittest

from tests.test_onboarding_protocol import run_probe


class OnboardingPackagingTests(unittest.TestCase):
    def test_clean_artifact_imports_protocol_and_reproducibility(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            inputs = base / "inputs"
            inputs.mkdir()
            manifest = json.loads((root / "deploy/platform-v1/artifact.json").read_text())
            for name in manifest["source_files"]:
                shutil.copyfile(root / name, inputs / name)
            shutil.copytree(root / "scripts", inputs / "scripts")
            shutil.copytree(root / "deploy/platform-v1", inputs / "deploy/platform-v1")
            (inputs / "deploy/platform-v1/not-a-release-input.txt").write_text("private fixture")
            digests = []
            for name in ("first", "second"):
                output = base / name
                subprocess.run(
                    ["bash", str(inputs / "scripts/build-platform-v1-artifact.sh")],
                    cwd=inputs, env=dict(os.environ, ARTIFACT_OUTPUT_DIR=str(output)),
                    check=True, capture_output=True, text=True,
                )
                artifact, = output.glob("gpu-platform-v*.tar.gz")
                digests.append(hashlib.sha256(artifact.read_bytes()).hexdigest())
                with tarfile.open(artifact) as archive:
                    names = archive.getnames()
                    self.assertTrue(any(path.endswith("/onboarding.py") for path in names))
                    self.assertFalse(any(path.endswith("/not-a-release-input.txt") for path in names))
                    destination = (output / "clean").resolve()
                    # Python 3.10.12 predates tarfile's extraction filters.
                    for member in archive.getmembers():
                        target = (destination / member.name).resolve()
                        self.assertTrue(target.is_relative_to(destination))
                        self.assertTrue(member.isfile() or member.isdir())
                    archive.extractall(destination)
                release, = (output / "clean").iterdir()
                self.assertIn("BACKEND_CALLS=0", run_probe(release))
                imported = subprocess.run(
                    [sys.executable, "-c", "import slurm_server; import artifact_access"],
                    cwd=release, env=dict(os.environ, PYTHONPATH=str(release)),
                    capture_output=True, text=True, check=True,
                )
                self.assertEqual(imported.stderr, "")
                disabled = subprocess.run(
                    [sys.executable, "artifact_access.py", "reconcile", "--apply"],
                    cwd=release,
                    env=dict(os.environ, GPU_PLATFORM_ARTIFACT_ACCESS_ENABLED="0"),
                    capture_output=True, text=True, check=True,
                )
                self.assertEqual(json.loads(disabled.stdout)["state"], "disabled")
            self.assertEqual(digests[0], digests[1])