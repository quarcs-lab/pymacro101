"""Every notebook loads a fixed version of the library, and the guides say which one."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import edition  # noqa: E402
from build_notebook import INSTALL, NOTEBOOKS  # noqa: E402

FILES = sorted((ROOT / "notebooks").rglob("*.ipynb"))
ANY = re.compile(r"git\+https://github\.com/quarcs-lab/pymacro101[^\s\"`]*")


def test_each_version_is_a_whole_commit():
    for commit in (edition.COMMIT, edition.BEFORE_COMMIT):
        assert re.fullmatch(r"[0-9a-f]{40}", commit)
    assert len(FILES) >= 73


def test_only_lessons_can_stay_at_the_version_before():
    """The reference and the story of the two gifts need the new version. All other lessons stay together."""
    assert edition.KEPT == [] or set(edition.KEPT) == set(NOTEBOOKS) - {"boats-or-ideas"}
    assert f"@{edition.COMMIT}" in INSTALL and f"Version {edition.VERSION} " in INSTALL


@pytest.mark.parametrize("file", FILES, ids=lambda f: f.stem)
def test_each_notebook_loads_its_fixed_version(file):
    name = file.stem if file.parent.name == "notebooks" else f"reference/{file.stem}"
    version, source = edition.told(name)
    cells = ["".join(c["source"]) for c in json.loads(file.read_text(encoding="utf-8"))["cells"]]
    assert ANY.findall("\n".join(cells)) == [source]
    first = next(c for c in cells if "%pip" in c)
    assert first.startswith(f"# Version {version} ")


@pytest.mark.parametrize("name", [n for n in NOTEBOOKS if n not in edition.KEPT])
def test_the_other_lessons_have_the_words_of_the_script(name):
    cells = json.loads((ROOT / "notebooks" / f"{name}.ipynb").read_text(encoding="utf-8"))["cells"]
    assert ["".join(c["source"]) for c in cells] == [c if isinstance(c, str) else c[1] for c in NOTEBOOKS[name]]


def test_a_lesson_that_stays_uses_nothing_new():
    """Version 0.24.0 has no steps, no guide, and no story of the gifts."""
    for name in edition.KEPT:
        text = (ROOT / "notebooks" / f"{name}.ipynb").read_text(encoding="utf-8")
        assert not re.search(r'steps=True|guide=True|plot\(\\"gifts', text), name


@pytest.mark.parametrize("name", ["README.md", "docs/index.qmd", "docs/teachers.qmd"])
def test_the_guides_name_the_versions(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    assert set(ANY.findall(text)) == {edition.SOURCE}
    assert f"version {edition.VERSION}" in text
    assert (edition.BEFORE in text) == bool(edition.KEPT)
