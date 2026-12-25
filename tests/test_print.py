"""Commands that stand in print. Paper cannot change, so these commands and their results have to stay the same.

When a test of this file fails, repair the library and not the test.
"""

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


def test_the_notebook_keeps_its_name():
    """Its address stands in print too."""
    file = Path(__file__).parents[1] / "notebooks" / "try-the-production-model.ipynb"
    text = file.read_text(encoding="utf-8")
    for command in ('pm.production(A=2, K=8, L=8).plot(\\"output\\")', "pm.production(A=2, k=8).plot()", "islandia.steps()", 'change(\\"A = 6\\").steps()', 'usa.compare(\\"Poland\\", \\"Brazil\\", \\"India\\"'):  # fmt: skip
        assert command in text
