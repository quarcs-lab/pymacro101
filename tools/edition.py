"""The version of the library that every notebook installs.

The notebooks do not follow the newest version, so that a graph shows the same numbers next year. README.md tells how to
move them to another version.

For now there are two versions. The reference notebooks and the lesson "Which gift lasts" load the new one. The older
lessons, in KEPT, still load the one before. README.md, "Two versions for now", says how to end this.
"""

import subprocess
from pathlib import Path

VERSION = "0.25.0"
COMMIT = "937e85b4fb4bc487aab3302684615af1aca708c4"  # the full name of the commit with this version: it cannot change, but a tag can

BEFORE = "0.24.0"
BEFORE_COMMIT = "e2e29b58f002ceda820690929f2d6f55cb8f2bc4"
KEPT = [
    "start-here",
    "count-an-economy",
    "try-the-production-model",
    "try-the-model-of-saving",
    "try-the-model-of-ideas",
    "try-the-model-of-jobs",
    "try-the-model-of-money",
    "good-and-bad-years",
    "interest-rates-and-spending",
    "run-the-central-bank",
    "when-prices-speed-up",
    "when-a-shock-hits",
    "can-a-government-borrow-forever",
    "what-can-an-island-sell",
    "what-is-a-coin-worth",
    "run-the-whole-economy",
    "move-an-economy",
    "money-trade-and-the-world",
    "models-and-real-countries",
]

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
