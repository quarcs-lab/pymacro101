"""The central bank: expected inflation, strict banks, late help, the limit at zero, and real central banks."""

import urllib.error

import pandas as pd
import pytest

import pymacro101 as pm
from pymacro101 import _data

BANK = """
    i = 4, expected π = 2, a = 0, b = 2, r = 2
    R = i - expected π
    x = a - b (R - r)
"""


def near(value: float, gap: float = 1e-9):
    return pytest.approx(value, abs=gap)


def move(graph, **values):
    """The same graph after a student moves its sliders."""
    year = values.pop("year", graph._state.year)
    values = {i.replace("_", " "): v for i, v in values.items()}
    state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | values, "year": year})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def shown(graph) -> list:
    """What each trace shows, without the hidden ones."""
    return [t for t in graph.figure.data if t.visible in (None, True)]


def test_the_real_rate_uses_expected_inflation():
    assert "expected π" in repr(pm.policy()) and "R = i − expected π" in "".join(pm.policy().plot()._picture.equations)
    slider = next(s for s in pm.policy().plot()._picture.sliders if s["letter"] == "expected π")
    assert slider["words"] == "expected inflation"


def test_the_older_names_still_work():
    for changed in (
        pm.policy(inflation=5),
        pm.policy().change(inflation=5),
        pm.policy().change(π=5),
        pm.policy().change("π = 5"),
        pm.policy().change(pi=5),
        pm.policy().change("expected π = 5"),
        pm.learn.policy("i = 4, π = 5, a = 0, b = 2, r = 2 \n R = i - π \n x = a - b (R - r)"),
    ):
        assert changed["R"] == -1 and changed["π"] == 5
    typed = pm.learn.policy("i = 4, π = 5, a = 0, b = 2, r = 2 \n R = i - π \n x = a - b (R - r)")
    assert "✓ x" in str(typed.check()) and "✗" not in str(typed.check())


def test_the_shock_comes_first_and_the_answer_second():
    graph = move(pm.policy(a=-2).plot(), i=3)
    arrows = [t for t in shown(graph) if t.mode == "lines+markers"]
    assert [(list(t.x), list(t.y)) for t in arrows] == [([0, -2], [2, 2]), ([-2, 0], [2, 1])]
    # with one change there is one arrow
    assert len([t for t in shown(pm.policy(a=-2).plot()) if t.mode == "lines+markers"]) == 1
    assert len([t for t in shown(pm.policy().change(i=5).plot()) if t.mode == "lines+markers"]) == 1


def test_words_of_the_main_graph():
    assert pm.policy(a=-2).plot().text.endswith("Which interest rate i closes the gap?")
    assert "Which interest rate" not in pm.policy(i=5).plot().text
    careful = pm.learn.policy(BANK).change(a=-2)
    assert "You closed the gap." in careful.change(i=3).plot().text  # the graph starts with a gap
    assert "a little below zero" in move(pm.policy(a=-10).plot(), i=0).text
    assert "whole line" in pm.spending().plot().text and "curve" not in pm.spending(a=-2).plot().text


@pytest.mark.parametrize("order", ["R = i - expected π \n x = a - b (R - r) \n x = 0", "x = 0 \n R = i - expected π \n x = a - b (R - r)"])  # fmt: skip
@pytest.mark.parametrize(("a", "rate"), [(-2, 3), (2, 5), (-10, -1)])
def test_the_computer_finds_the_rate(order, a, rate):
    bank = pm.learn.policy(f"i = ? \n expected π = 2, a = 0, b = 2, r = 2 \n {order}").change(a=a)
    assert bank["i"] == near(rate) and bank["R"] == near(rate - 2)
    text = bank.plot().text
    assert f"a rate of {str(rate).replace('-', '−')} percent" in text and ("cannot set" in text) == (rate < 0)


def test_two_lines_for_one_letter_need_a_question_mark():
    with pytest.raises(ValueError, match="already has a line"):
        pm.learn.policy(BANK + "\n x = 0")
    with pytest.raises(ValueError, match="already has a line"):
        pm.learn.model("w = ? \n a = 2 \n a = 3 \n w = a")


def test_a_high_rate_is_not_always_a_strict_bank():
    text = {
        (9, 7): "just the normal rate",
        (5, 2): "this bank is strict",
        (3, 2): "it helps spending",
        (0, 3): "0 − 3 = −3 percent",
    }
    for (i, inflation), words in text.items():
        assert words in pm.policy(i=i, inflation=inflation).plot("strict").text
    four = pm.policy(i=[4, 3, 5, 9], inflation=[2, 2, 2, 7]).plot()
    expected, real = [t for t in four.figure.data if t.type == "bar" and t.hoverinfo != "skip"]
    assert list(real.y) == [2, 1, 3, 2] and list(expected.base) == [2, 1, 3, 2] and list(expected.y) == [2, 2, 2, 7]
    assert four.text.endswith("?") and "this bank is strict" in move(four, i=12).text
    two = [t for t in pm.policy(i=[8, 2], inflation=[6, -1]).plot().figure.data if t.type == "bar" and t.hoverinfo != "skip"]
    assert list(two[1].y) == [2, 3]
    for wrong in ({"i": [4]}, {"i": [4, 3], "inflation": [2]}, {"i": [4, -1]}, {"i": [4, 3], "a": -2}):
        with pytest.raises(ValueError):
            pm.policy(**wrong)


def test_new_tools_fill_the_hole():
    waits, acts = pm.policy(a=-2, i=3).plot("parts").figure.data
    assert list(waits.y) == [-2, 0, -2] and list(acts.y) == [-1, 1, 0]
    text = pm.policy(a=-2, i=3).plot("parts").text
    assert "Families buy 59 percent" in text and "new tools for 21 percent" in text and "The gap is closed" in text
    # the same parts as in the model of spending
    same = pm.spending(a=-2, R=1).plot("parts").text
    assert "Families buy 59 percent" in same and "new tools for 21 percent" in same


@pytest.mark.parametrize(("delay", "gaps", "total"), [(0, [0, 0, 0, 0, 0, 0, 0, 0], "0"), (1, [0, -2, 2, 0, 0, 0, 0, 0], "4"), (2, [0, -2, 0, 2, 0, 0, 0, 0], "4")])  # fmt: skip
def test_late_help(delay, gaps, total):
    graph = move(pm.policy(a=-2).plot("late"), delay=delay)
    alone, helped, rate = (t for t in graph.figure.data if t.line.dash != "dash")  # dashed: without the change
    assert list(helped.y) == near(gaps) and list(alone.y) == [0, -2, 0, 0, 0, 0, 0, 0]
    assert [round(v, 9) for v in rate.y] == [3 if t == 1 + delay else 4 for t in range(8)]
    assert f"Without their signs, all gaps together are {total} percent, and 2 percent without any help." in graph.text


@pytest.mark.parametrize(("a", "expected", "best", "room"), [(-10, 2, -2, 8), (-8, 2, 0, 8), (-2, 2, 0, 8), (3, 2, 0, 8), (-10, 0, -6, 4), (-10, 3, 0, 10)])  # fmt: skip
def test_the_room_of_the_bank(a, expected, best, room):
    graph = pm.policy(a=a, inflation=expected).plot("room")
    assert graph.figure.data[-1].y[0] == near(best) and f"= {room} percent to output" in graph.text
    # no rate from 0 to 20 brings the island closer to its path
    gaps = [pm.policy(a=a, inflation=expected, i=i / 10)["x"] for i in range(201)]
    assert min(gaps, key=abs) == near(best, 0.21)
    with pytest.raises(ValueError, match="b = 0"):
        pm.policy(b=0).plot("room")


def test_the_graphs_need_all_numbers():
    with pytest.raises(ValueError, match="needs a number for i"):
        pm.learn.policy("i = ? \n expected π = 2, a = 0, b = 2, r = 2 \n R = i - expected π \n x = a - b (R - r) \n x = 0").plot("room")  # fmt: skip
    with pytest.raises(ValueError, match="without a premium"):
        pm.policy(premium=2).plot("parts")


def test_a_real_central_bank():
    bank = pm.policy(country="BRA", other="Japan")
    assert bank.name == "Brazil" and list(bank.data) == ["rate", "inflation", "rough real rate", "rate of Japan"]
    graph = bank.plot()
    row = bank.data.loc["2024"]
    assert f"minus inflation was {round(row['rough real rate'], 1):g} percent. This is only a rough real rate" in graph.text and "banks of Brazil and Japan" in graph.title  # fmt: skip
    assert "has no rate" in move(pm.policy(country="Japan").plot(), year=14).text
    with pytest.raises(ValueError, match="Euro area"):
        pm.policy(country="Spain")
    with pytest.raises(ValueError, match="own numbers"):
        pm.policy(country="Brazil", i=3)
    with pytest.raises(ValueError, match="nothing can change"):
        bank.change(i=3)


def test_the_bad_year_of_2020():
    graph = pm.policy().plot("world", country="Peru")
    assert "Until June 2021, 7 of 10 banks had lowered their rates." in graph.text
    assert "Until February 2020, 0 of 10" in move(graph, year=0).text and "no proof" in graph._picture.source
    stays = pm.policy().plot("world", country="Euro area")
    assert stays.text.startswith("The central bank of the euro area stayed at 0 percent.")


def test_the_rates_are_not_in_the_library(monkeypatch):
    from importlib.resources import files

    names = [f.name for f in (files("pymacro101") / "datasets").iterdir()]
    assert not [n for n in names if "rate" in n and n != "deposit_rates.csv"]
    assert "own terms" in pm.data("central banks").attrs["source"]

    asked, waits = [], []

    def busy(address):
        asked.append(address)
        if len(asked) < 4:
            raise urllib.error.URLError("busy")
        return pd.DataFrame({"a": [1]})

    monkeypatch.setattr(_data, "_download", busy)
    monkeypatch.setattr(_data.time, "sleep", waits.append)
    assert len(_data._from_the_internet(_data.RATES_AT)) == 1 and waits == [0, 1]
    assert asked == [*_data.RATES_AT] * 2 and all("54d0999" in a for a in asked)

    def broken(_address):
        raise urllib.error.HTTPError("", 503, "too many people", {}, None)

    monkeypatch.setattr(_data, "_download", broken)
    with pytest.raises(ConnectionError, match="run this cell again"):
        _data._monthly_rates.__wrapped__()


def test_the_question_fits_the_numbers():
    """Each question can be answered with the sliders of its graph."""
    ends = {"Who fills the hole?": {"a": -2}, "How much of the hole is left?": {"a": -12}, "which bars change?": {"a": -2, "b": 0}, "Who buys less then?": {"a": 2}}  # fmt: skip
    for question, numbers in ends.items():
        assert pm.policy(**numbers).plot("parts").text.endswith(question)
    assert "no rate closes the gap" in move(pm.policy(a=-2).plot(), b=0.0).text
    assert "people pay 5 percent" in pm.policy(premium=3).plot().text
    late = pm.policy(a=-2).plot("late")
    for a, i, wrong in ((4, 3, True), (4, 6, False), (-2, 6, True), (-2, 3, False)):
        assert ("wrong way" in move(late, a=float(a), i=float(i), delay=0.0).text) == wrong
    assert "no help comes" in move(late, i=4.0).text


@pytest.mark.parametrize("r", [0.0, 2.0, 5.0])
def test_a_calm_year_has_the_normal_rate(r):
    graph = move(pm.policy().plot("strict"), r=r)
    real = [t for t in graph.figure.data if t.type == "bar" and t.hoverinfo != "skip"][-1]
    assert real.y[0] == near(r)


def test_the_steps_tell_the_shock_before_the_answer():
    steps = move(pm.policy().plot(), a=-2.0, i=3.0).steps
    names = [s["name"] for s in steps]
    assert names.index("Shift of the spending line") < names.index("Shift of the central bank line")
    ends = [s["text"] for s in steps if s["name"] == "New equilibrium"]
    assert "would be" in ends[0] and "arrives" not in ends[0] and "arrives" in ends[1] and "output gap of 0 percent" in ends[1]  # fmt: skip
