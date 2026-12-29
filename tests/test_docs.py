"""The guide to graphs and tables: every argument and every graph of the code stands in it, and every example runs."""

from __future__ import annotations

import inspect
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

import pymacro101 as pm
from pymacro101._live import Graph
from pymacro101._model import Model, Result
from pymacro101._table import Data, Table

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import graph_list  # noqa: E402

GUIDE = (ROOT / "docs" / "graphs-and-tables.qmd").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
PLOT, TABLE = GUIDE.split("## .table() {#table}")[0], GUIDE.split("## .table() {#table}")[1].split("## The other commands")[0]
LIST = GUIDE.split("## The names of all graphs")[1]


def arguments(function) -> list[str]:
    return [i for i in inspect.signature(function).parameters if i != "self"]


def section(text: str, title: str) -> str:
    return text.split(f"## {title}\n")[1].split("\n## ")[0]


def blocks(text: str) -> list[str]:
    return re.findall(r"```python\n(.*?)```", text, re.S)


def kinds(cls: type) -> list[type]:
    return [k for s in cls.__subclasses__() for k in (s, *kinds(s))]


@pytest.mark.parametrize("function, words", [(Model.plot, PLOT), (Model.table, TABLE), (Result.table, TABLE), (pm.table, TABLE)])
def test_every_argument_has_a_row(function, words):
    for name in arguments(function):
        told = {"columns": "letters"}.get(name, name)  # the letters of a result
        assert re.search(rf"^\| `{told}`", words, re.M), f"{name} has no row in docs/graphs-and-tables.qmd"


@pytest.mark.parametrize("function", [Model.plot, Model.table, pm.table, pm.save, *(getattr(pm, m) for m in graph_list.FORMS)])
def test_every_argument_stands_in_the_help(function):
    told = inspect.getdoc(function)
    missing = [i for i in arguments(function) if not re.search(rf"\b{i}\b", told)]
    assert not [i for i in missing if i not in ("graph", "file", "name")], f"{function.__qualname__}: {missing}"


def test_the_guide_names_no_argument_that_does_not_exist():
    real = {*arguments(Model.plot), *arguments(Model.table), *arguments(pm.table), "months"}
    rows = [r for words in (PLOT, TABLE) for r in re.findall(r"^\| `(\w+)`", words, re.M)]
    assert set(rows) <= real


@pytest.mark.parametrize("name", pm.__all__)
def test_every_model_is_in_the_list(name):
    if name not in ("data", "table", "save", "learn", "facts"):
        assert f"`pm.{name}()`" in LIST


def test_every_graph_of_the_code_is_in_the_list():
    listed = set(re.findall(r'^\| `"(\w+)"`', LIST, re.M))
    known = {g for k in kinds(Model) for g in k.graphs}
    assert known - listed == {"worker"} and '`"worker"`' in GUIDE
    assert listed <= known


def test_the_list_agrees_with_the_code():
    now = GUIDE.split(graph_list.START)[1].split(graph_list.END)[0]
    assert now == graph_list.written(), "run tools/graph_list.py"


def test_the_help_of_a_model_names_all_its_graphs():
    for name, calls in graph_list.FORMS.items():
        told = inspect.getdoc(getattr(pm, name))
        for call in calls:
            names = [g[0] for g in graph_list.graphs_of(call)]
            assert not [g for g in names[1:] if f'"{g}"' not in told], (call, names)


def shown(value: object) -> None:
    """What a notebook does with the last line of a cell."""
    assert value is not None
    if isinstance(value, Graph):
        assert "<script>" in value.page()
    elif hasattr(value, "_repr_html_"):
        assert value._repr_html_()


def lines(block: str) -> list[str]:
    """Each statement of an example, as a student runs it."""
    found, part = [], ""
    for row in block.splitlines():
        part += row + "\n"
        try:
            compile(part, "example", "exec")
        except SyntaxError:
            continue
        if part.strip():
            found.append(part.strip())
        part = ""
    assert not part.strip(), part
    return found


def run_all(text: str, names: dict) -> int:
    done = 0
    for block in blocks(text):
        for line in lines(block):
            try:
                code = compile(line, "example", "eval")
            except SyntaxError:
                exec(line, names)  # noqa: S102
            else:
                shown(eval(code, names))  # noqa: S307
            done += 1
    return done


def test_every_example_of_the_guide_runs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    names: dict = {}
    assert run_all(GUIDE, names) > 40
    for call in re.findall(r"^\| `\.\w+\(\)` \|.*\| `([^|]+)` \|$", GUIDE, re.M):  # the other commands
        shown(eval(call, names))  # noqa: S307
    assert isinstance(names["table"], Table) and isinstance(names["table"].data, pd.DataFrame)


def test_the_examples_of_the_readme_run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert run_all(section(README, "Plot or table?"), {"pm": pm}) > 5


def test_what_the_guide_calls_refused_is_refused():
    names = {"pm": pm, "island": pm.saving(k=1)}
    rows = [r for part in GUIDE.split("| Refused | Why |")[1:] for r in re.findall(r"^\| `(.+?)` \|", part.split("\n\n")[0], re.M)]
    assert len(rows) == 14
    for call in rows:
        with pytest.raises(ValueError):
            eval(call, names)  # noqa: S307


def test_a_name_and_own_axes_do_not_go_together():
    with pytest.raises(ValueError, match="not both"):
        pm.saving().plot("rest", x="k", y="y")


def test_a_result_says_what_its_graph_takes():
    island = pm.saving(k=1)
    with pytest.raises(ValueError, match="one letter"):
        island.simulate(years=9).plot("k", steps=True)
    with pytest.raises(ValueError, match="nothing"):
        island.compare(pm.saving(s=0.3, name="Mainland")).plot("y")
    with pytest.raises(ValueError, match="'years'"):
        island.table(yeers=5)


def test_two_economies_have_no_button_for_steps():
    both = pm.saving(k=1).compare(pm.saving(s=0.3, name="Mainland")).plot()
    assert not both.has_steps and '"steps": false' in both.page()


def test_every_shows_every_row_that_it_says():
    jobs = pm.data("jobs")
    assert isinstance(jobs, Data)
    assert len(jobs.table()._rows) == 12 and len(jobs.table(every=1)._rows) == len(jobs)
    assert list(jobs.table(every=10)._rows["country"]) == list(jobs["country"][::10])
    with pytest.raises(ValueError, match="every="):
        jobs.table(every=0)


def test_the_files_for_assistants_know_every_argument():
    import build_llms

    short, full = build_llms.short(), build_llms.full()
    for name in (*arguments(Model.plot), "years", "every"):
        assert re.search(rf"\b{name}\b", short) and f"`{name}`" in full, name
    assert "graphs-and-tables.html" in short and ".qmd" not in full
    assert f"version {pm.__version__}" in short


@pytest.mark.parametrize("page", ["index", "equations", "data", "teachers", "use-with-llms", "_quarto"])
def test_every_page_leads_to_the_guide(page):
    found = next(f for f in (ROOT / "docs").glob(f"{page}.*") if f.suffix in (".qmd", ".yml"))
    assert "graphs-and-tables.qmd" in found.read_text(encoding="utf-8")


def test_nothing_waits_for_a_next_version():
    """The lessons load the version of these pages. So no page may say that something comes later."""
    for file in (ROOT / "README.md", *(ROOT / "docs").glob("*.qmd")):
        text = file.read_text(encoding="utf-8")
        assert file.name == "changelog.qmd" or not re.search(r"[Nn]ext version|\(\*?\*?new\*?\*?\)", text), file.name
