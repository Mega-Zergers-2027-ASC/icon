import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import unittest.mock

from scripts.check_repository import prohibited

ROOT = Path(__file__).resolve().parents[1]


class ProjectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "scripts", self.root / "scripts")

    def invoke(self, *args, success=True):
        result = subprocess.run(args, cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout.strip()

    def test_artifacts(self):
        for name in ["pool/value", "data.NC", ".env.local", "build/a", "x.o", "a.pdf"]:
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.touch()
            self.assertTrue(prohibited(path))
        path = self.root / "notes.md"
        path.touch()
        self.assertFalse(prohibited(path))
        with path.open("wb") as file:
            file.truncate(5 * 1024 * 1024 + 1)
        self.assertTrue(prohibited(path))

    def test_comparison(self):
        a, b = self.root / "a", self.root / "b"
        for value in (None, b"", b"same", b"different"):
            a.write_bytes(b"same")
            if value is not None:
                b.write_bytes(value)
            self.invoke("scripts/validate.sh", a, b, success=value == b"same")
        self.invoke("scripts/validate.sh", a, a, success=False)

    def test_patch_series(self):
        src = self.root / ".work/ASC26-icon"
        src.mkdir(parents=True)
        git = ["git", "-C", src]
        self.invoke(*git, "init")
        self.invoke(*git, "remote", "add", "origin", "https://github.com/ASC-Competition/ASC26-icon.git")
        (src / "icon-model").mkdir()
        file = src / "icon-model/input"
        file.write_text("original\n")
        self.invoke(*git, "add", "icon-model/input")
        self.invoke(*git, "-c", "user.name=test", "-c", "user.email=test@example.org",
                    "commit", "-m", "fixture")
        (self.root / "upstream").mkdir()
        pin = self.root / "upstream/icon.lock"
        pin.write_text(self.invoke(*git, "rev-parse", "HEAD"))
        patches = self.root / "patches"
        patches.mkdir()
        for i, (old, new) in enumerate([("original", "middle"), ("middle", "final")]):
            (patches / f"{i:04}-test.patch").write_text(
                f"--- a/icon-model/input\n+++ b/icon-model/input\n@@ -1 +1 @@\n-{old}\n+{new}\n")
        file.write_text("local work\n")
        self.invoke("scripts/bootstrap.sh", "--check")
        self.assertEqual(file.read_text(), "local work\n")
        outside = patches / "0002-input-change.patch"
        outside.write_text("--- /dev/null\n+++ b/testcase/input\n@@ -0,0 +1 @@\n+changed\n")
        self.invoke("scripts/bootstrap.sh", "--check", success=False)
        outside.unlink()
        (patches / "0000-test.patch").unlink()
        self.invoke("scripts/bootstrap.sh", "--check", success=False)
        pin.write_text("bad")
        self.invoke("scripts/bootstrap.sh", "--check", success=False)

    def test_restart_preparation(self):
        src = self.root / ".work/ASC26-icon/icon-model"
        case = self.root / ".work/ASC26-icon/testcase"
        name = "ape_from_spinup"
        for path in (src / "bin", src / "run", src / "utils/mkexp", case / "pool/data",
                     case / f"{name}_restart_atm_19790701T000000Z.nc"):
            path.mkdir(parents=True)
        (case / f"{name}.date").write_text("1979-07-01")
        (case / f"{name}.config").write_text("INPUT_ROOT = old\nINTERVAL = P2M\n")
        for path in [src / "bin/icon", src / "utils/mkexp/mkexp"]:
            path.write_text(f"#!/bin/sh\nmkdir -p experiments/{name}/scripts\n")
            path.chmod(0o755)
        with unittest.mock.patch.dict(os.environ, TESTCASE_DIR=str(case)):
            self.invoke("scripts/run.sh", "prepare")
            self.invoke("scripts/run.sh", "prepare", success=False)
        self.assertEqual((src / f"run/{name}.config").read_text(),
                         f"INPUT_ROOT = {case}/pool/data\nINTERVAL = P2M\n")
        self.assertTrue((src / f"experiments/{name}/scripts/{name}.date").exists())
