"""Check tracked files, including forced additions of ignored files."""
from pathlib import Path
import os
import subprocess
import sys

BLOCKED_DIRS = {".work", ".tools", "build", "bin", "results", "experiments",
                "pool", "testcase", "icon-model", "__pycache__", ".venv"}
BLOCKED_EXTENSIONS = {".nc", ".nc4", ".grb", ".grb2", ".h5", ".log", ".out",
                      ".o", ".mod", ".a", ".so", ".pyc", ".pdf", ".pem", ".key",
                      ".local", ".tgz", ".gz", ".zip"}


def prohibited(path):
    return (path.is_symlink() or not path.is_file()
            or bool(BLOCKED_DIRS.intersection(p.lower() for p in path.parts))
            or path.suffix.lower() in BLOCKED_EXTENSIONS
            or path.name.lower().startswith(".env")
            or path.stat().st_size > 5 * 1024 * 1024)


if __name__ == "__main__":
    failed = False
    for name in subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0"):
        if name and prohibited(Path(os.fsdecode(name))):
            print(f"Prohibited artifact or file over 5 MiB: {name!r}", file=sys.stderr)
            failed = True
    sys.exit(failed)
