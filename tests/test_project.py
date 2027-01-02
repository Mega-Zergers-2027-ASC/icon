import os
from datetime import datetime, timedelta
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import unittest.mock

from scripts.ape_progress import measure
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
        (patches / "0000-test.patch").unlink()
        self.invoke("scripts/bootstrap.sh", "--check", success=False)
        pin.write_text("bad")
        self.invoke("scripts/bootstrap.sh", "--check", success=False)

    def test_ape_timing(self):
        start = datetime(1979, 7, 1)
        lines = [
            f"{(start + timedelta(seconds=i * 2)).isoformat()}:  Time step:    {65160 + i}"
            f" model time {start + timedelta(minutes=i)}.000\n"
            for i in range(1, 42)
        ]
        self.assertEqual(measure(lines, 20), (21, [40.0], False))
        self.assertEqual(measure(lines), (41, [40.0, 40.0], False))
        for bad in (lines[:20], lines[1:], lines[:30] + lines[31:],
                    lines + ["Script run successfully: OK"]):
            with self.assertRaises(ValueError):
                measure(bad)

    def restart_fixture(self):
        src = self.root / ".work/ASC26-icon/icon-model"
        case = self.root / ".work/ASC26-icon/testcase"
        name = "ape_from_spinup"
        for path in (src / "bin", src / "run", src / "utils/mkexp", case / "pool/data",
                     case / f"{name}_restart_atm_19790701T000000Z.nc"):
            path.mkdir(parents=True)
        (case / f"{name}.date").write_text("1979-07-01")
        (case / f"{name}.config").write_text("INPUT_ROOT = old\nINTERVAL = P2M\n")
        for path in [src / "bin/icon", src / "utils/mkexp/mkexp"]:
            path.write_text(f"#!/bin/sh\nmkdir -p experiments/{name}/scripts\nprintf '%s\\n' \"$@\" > args\n")
            path.chmod(0o755)
        return src, case, name

    def test_restart_preparation(self):
        src, case, name = self.restart_fixture()
        with unittest.mock.patch.dict(os.environ, TESTCASE_DIR=str(case)):
            self.invoke("scripts/run.sh", "prepare")
            self.invoke("scripts/run.sh", "prepare", success=False)
        self.assertEqual((src / f"run/{name}.config").read_text(),
                         f"INPUT_ROOT = {case}/pool/data\nINTERVAL = P2M\n")
        self.assertTrue((src / f"experiments/{name}/scripts/{name}.date").exists())
        self.assertEqual((src / "args").read_text().splitlines(), [f"run/{name}.config"])

    def test_local_openmpi(self):
        src, case, name = self.restart_fixture()
        with unittest.mock.patch.dict(os.environ, TESTCASE_DIR=str(case), OMP_NUM_THREADS="2"):
            for ranks in ("", "0", "2+2", "08"):
                os.environ["MPI_RANKS"] = ranks
                self.invoke("scripts/run.sh", "prepare", "--openmpi", success=False)
            os.environ["MPI_RANKS"] = "4"
            self.invoke("scripts/run.sh", "prepare", "--openmpi")
        self.assertEqual((src / "args").read_text().splitlines(), [
            f"run/{name}.config", "jobs.ksh=/bin/bash", "jobs.run.cpus_per_node=8",
            "jobs.run.threads_per_task=2",
            "MPI.command=mpirun --bind-to core --map-by slot:PE=2 --report-bindings",
        ])
