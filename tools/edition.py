"""The version of the library that every notebook installs.

The notebooks do not follow the newest version, so that a graph shows the same numbers next year. README.md tells how to
move them to another version.

A lesson in KEPT still loads the version before this one. Today, the list is empty.
"""

import subprocess
from pathlib import Path

VERSION = "0.25.1"
COMMIT = "b86158a282b7779b86a6d68193a1cadbc3b75bee"  # the full name of the commit with this version: it cannot change, but a tag can

BEFORE = "0.24.0"
BEFORE_COMMIT = "e2e29b58f002ceda820690929f2d6f55cb8f2bc4"
KEPT = []

HOME = "git+https://github.com/quarcs-lab/pymacro101@"
SOURCE = HOME + COMMIT


def told(name: str) -> tuple[str, str]:
    """The version that a notebook names, and the address from which it loads it."""
    return (BEFORE, HOME + BEFORE_COMMIT) if name in KEPT else (VERSION, SOURCE)


def check() -> None:
    """Stops when a commit does not hold its version, because the notebooks would then promise something wrong."""
    root = Path(__file__).resolve().parents[1]
    for version, commit in ((VERSION, COMMIT), (BEFORE, BEFORE_COMMIT)):
        found = subprocess.run(["git", "show", f"{commit}:pyproject.toml"], cwd=root, capture_output=True, text=True)
        if found.returncode:
            raise SystemExit(f"This folder does not know the commit {commit}. Run git fetch, and write its full name.")
        if f'\nversion = "{version}"\n' not in found.stdout:
            raise SystemExit(f"The commit {commit} does not have version {version}. Correct tools/edition.py.")
