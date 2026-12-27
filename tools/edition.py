"""The version of the library that every notebook installs.

The notebooks do not follow the newest version, so that a graph shows the same numbers next year. README.md tells how to
move them to another version.
"""

import subprocess
from pathlib import Path

VERSION = "0.24.0"
COMMIT = "e2e29b58f002ceda820690929f2d6f55cb8f2bc4"  # the full name of the commit with this version: it cannot change, but a tag can

SOURCE = f"git+https://github.com/quarcs-lab/pymacro101@{COMMIT}"


def check() -> None:
    """Stops when COMMIT does not hold VERSION, because the notebooks would then promise something wrong."""
    root = Path(__file__).resolve().parents[1]
    told = subprocess.run(["git", "show", f"{COMMIT}:pyproject.toml"], cwd=root, capture_output=True, text=True)
    if told.returncode:
        raise SystemExit(f"This folder does not know the commit {COMMIT}. Run git fetch, and write its full name.")
    if f'\nversion = "{VERSION}"\n' not in told.stdout:
        raise SystemExit(f"The commit {COMMIT} does not have version {VERSION}. Correct tools/edition.py.")
