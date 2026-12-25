"""Commands that stand in print. Paper cannot change, so these commands and their results have to stay the same.

When a test of this file fails, repair the library and not the test.
"""

import json
from pathlib import Path

import pytest

import pymacro101 as pm

ISLANDIA = """
    A = 2              # productivity
    k = 8              # tools per person
    y = A k^(1/3)      # income per person
"""


def test_the_typed_model():
    islandia = pm.learn.production(ISLANDIA)
    assert repr(islandia.steps()) == "y = A k^(1/3) = 2 × 8^(1/3) = 4   # income per person"
    assert repr(islandia.change("A = 6").steps()) == "y = A k^(1/3) = 6 × 8^(1/3) = 12   # income per person"
    assert islandia.plot().title == "Income per person in Islandia"


def test_the_two_graphs():
    crew, person = pm.production(A=2, K=8, L=8), pm.production(A=2, k=8)
    question = "Which slider moves the point along the curve, and which one moves the whole curve?"
    assert (crew.plot("output").title, crew.plot("output").text) == ("Output in Islandia", question)
    assert (person.plot().title, person.plot().text) == ("Income per person in Islandia", question)
    assert [s["letter"] for s in crew.plot("output")._picture.sliders] == ["A", "K", "L"]
    assert [s["letter"] for s in person.plot()._picture.sliders] == ["A", "k"]
    assert "1.26 times the output" in crew.change(K=16).plot("output").text
    assert "1.59 times the output" in crew.change(L=16).plot("output").text
    assert "twice the output" in crew.change(K=16, L=16).plot("output").text


def test_the_comparison_of_countries():
    usa = pm.production(country="United States")
    assert repr(usa.compare("Poland", "Brazil", "India")).splitlines() == [
        "United States compared with",
        "       income gap from productivity from tools",
        "Poland       1.86               1.4       1.33",
        "Brazil        3.9              2.74       1.43",
        "India        8.15              4.36       1.87",
        "In each row, the income gap is the part from productivity times the part from tools.",
    ]
    assert "5.57 = 3.29 × 1.69" in repr(usa.compare("Viet Nam"))
    assert round(pm.production(country="Viet Nam").A, 3) == 0.304
    assert usa.plot("world").title == "142 of 148 countries are poorer than the model predicts"


def test_the_whole_island():
    island = pm.production(A=2, K=800, L=100)
    more = island.change(L=200)
    assert (island.Y, island.y) == pytest.approx((400, 4))
    assert (more.Y, more.y) == pytest.approx((634.96, 3.1748), rel=1e-4)


STORM = """
    A = 2
    s = 0.2
    d = 0.1
    k = 1
    y = A k^(1/3)
    Δk = s y - d k
"""


def test_the_typed_model_of_saving():
    island = pm.learn.saving(STORM)
    assert repr(island.simulate(years=5)).splitlines() == [
        "Islandia, 5 years",
        "      k     y     Δk",
        "0     1     2    0.3",
        "1   1.3  2.18  0.307",
        "2  1.61  2.34  0.308",
        "3  1.91  2.48  0.305",
        "4  2.22  2.61    0.3",
        "5  2.52  2.72  0.292",
    ]


def test_the_graphs_of_saving():
    rest = pm.saving(A=2, s=0.2, d=0.1, k=8)
    assert rest.plot().title == "Saving, wear, and rest in Islandia"
    assert [s["letter"] for s in rest.plot()._picture.sliders] == ["A", "s", "d", "k"]
    assert "so the island rests" in rest.plot().text
    storm = rest.change(k=1).plot().text
    assert "gets 0.4 new tools and loses 0.1" in storm and "at rest stays at 4" in storm
    path = pm.saving(k=8).plot("path")
    assert path.title == "Income per person in Islandia"
    assert [s["letter"] for s in path._picture.sliders] == ["A", "s", "d", "k"]
    assert "1.22 times the income per person after 60 years" in pm.saving(k=8).change(s=0.3).plot("path").text
    assert pm.saving().plot("rest").title == "Saving and income at rest in Islandia"
    assert [s["letter"] for s in pm.saving().plot("rest")._picture.sliders] == ["A", "s", "d"]
    world = pm.saving().plot("world")
    assert world.title == "Do poor countries catch up? 142 countries"
    assert "From 1950 to 2022, Japan grew by 3.6 percent a year" in world.text


def test_the_numbers_of_saving():
    """The numbers that a notebook or a printed page says about these graphs."""

    def path(**numbers):
        return pm.saving(**numbers).simulate(years=60).table["y"]

    storm, more = path(k=1), path(k=8, s=0.3)
    assert [round(storm[t], 1) for t in (0, 20, 60)] == [2, 3.6, 4]
    assert (more[0], round(more[60], 1), round(pm.saving(s=0.3)["y*"], 1)) == (4, 4.9, 4.9)
    near, far = path(k=4), path(k=1, d=0.05)
    assert [round(100 * (y[1] / y[0] - 1), 1) for y in (near, far)] == [1.9, 10.5]
    assert [far[t] > near[t] for t in (12, 13)] == [False, True]
    assert [round(pm.saving(d=d)["y*"], 1) for d in (0.1, 0.05)] == [4, 5.7]
    assert set(path(k=1, s=0.05).round(9)) == {2}
    use = {s: pm.saving(s=s)["c*"] for s in (0.2, 0.32, 1 / 3, 0.35, 0.6)}
    assert max(use, key=use.get) == 1 / 3
    fast = path(k=1, s=0.4)
    assert fast[8] < 4 < fast[9]


def test_the_program_of_saving():
    code = pm.saving(k=1).python(years=50)
    names: dict = {}
    exec(str(code), names)  # the program that a student copies
    assert "for year in range(50):" in str(code)
    assert names["k"] == pytest.approx(pm.saving(k=1).simulate(years=50).table["k"].iloc[-1])


PRINTED = {
    "try-the-production-model": [
        'pm.production(A=2, K=8, L=8).plot("output")',
        "pm.production(A=2, k=8).plot()",
        "islandia.steps()",
        'islandia.change("A = 6").steps()',
        'usa.compare("Poland", "Brazil", "India"',
    ],
    "try-the-model-of-saving": [
        "pm.saving(A=2, s=0.2, d=0.1, k=8).plot()",
        "pm.learn.saving(",
        "islandia.simulate(years=5)",
        'pm.saving(k=8).plot("path")',
        'pm.saving(k=4).plot("path")',
        'pm.saving(k=1, d=0.05).plot("path")',
        'pm.saving().plot("rest")',
        'pm.saving().plot("world")',
        "pm.saving(k=1).python(years=50)",
    ],
}


@pytest.mark.parametrize("name", PRINTED)
def test_the_notebooks_keep_their_names(name):
    """Their addresses stand in print too."""
    file = Path(__file__).parents[1] / "notebooks" / f"{name}.ipynb"
    code = "\n".join("".join(c["source"]) for c in json.loads(file.read_text(encoding="utf-8"))["cells"])
    for command in PRINTED[name]:
        assert command in code
