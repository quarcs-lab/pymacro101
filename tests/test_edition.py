"""Every notebook and every install line for readers names the same version of the library."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import edition  # noqa: E402

NOTEBOOKS = sorted((ROOT / "notebooks").rglob("*.ipynb"))
ANY = re.compile(r"git\+https://github\.com/quarcs-lab/pymacro101[^\s\"`]*")


def test_the_version_is_a_whole_commit():
    assert re.fullmatch(r"[0-9a-f]{40}", edition.COMMIT)
    assert len(NOTEBOOKS) >= 62


@pytest.mark.parametrize("file", NOTEBOOKS, ids=lambda f: f.stem)
def test_each_notebook_loads_the_fixed_version(file):
    cells = ["".join(c["source"]) for c in json.loads(file.read_text(encoding="utf-8"))["cells"]]
    assert ANY.findall("\n".join(cells)) == [edition.SOURCE]
    first = next(c for c in cells if "%pip" in c)
    assert first.startswith(f"# Version {edition.VERSION} ")


@pytest.mark.parametrize("name", ["README.md", "docs/index.qmd", "docs/teachers.qmd"])
def test_the_guides_name_the_same_version(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    assert set(ANY.findall(text)) == {edition.SOURCE}
    assert f"version {edition.VERSION}" in text
