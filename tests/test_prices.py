"""Inflation: firms, memory and trust, busy years, the way down, and real countries."""

import re

import numpy as np
import pytest

import pymacro101 as pm
from pymacro101._look import ALONG, BLUE
from pymacro101.models.realprices import _line_points, _wave

ISLAND = """
    past π = 2           # inflation of last year
    v = 1/2
    x = 0                # output gap
    e = 0
    expected π = past π  # inflation that people expect
    π = expected π + v x + e
"""


def move(graph, **values):
    """The same graph after a student moves its sliders."""
    year = values.pop("year", graph._state.year)
    values = {i.replace("_", " "): v for i, v in values.items()}
    state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | values, "year": year})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def now_of(graph) -> list:
    """What the graph shows of now: without the dashed lines and the gray frames of before."""
    return [t for t in graph.figure.data if not (t.type == "bar" and t.hoverinfo == "skip") and not (t.type == "scatter" and t.line.dash == "dash")]  # fmt: skip


def lines(graph) -> list[list[float]]:
    return [list(t.y) for t in now_of(graph) if t.visible in (None, True)]


# The typed model ------------------------------------------------------------------------------------


def test_a_student_can_leave_out_how_long_the_gap_lasts():
    island = pm.learn.inflation(ISLAND)
    assert island["years of x"] == 1 and "years of x = 1" in str(island.equations())
    graph = island.change(x=2).plot()
    assert "inflation ends at 3 percent" in graph.text and "years of x" in graph.page()
    assert "inflation ends at 6 percent" in move(graph, years_of_x=4).text
    help_text = pm.learn.inflation.__doc__
    example = re.search(r"'''(.*?)'''", help_text, re.S)[1]
    assert "ends at 3 percent" in pm.learn.inflation(example).change(x=2).plot().text
    assert pm.learn.inflation("past π = 2, v = 1/2, e = 0 \n π = past π + e").change(e=1).plot().page()


def test_other_models_with_a_missing_line():
    shocks = pm.learn.shocks("past π = 2, a = 0, e = 0, m = 1/2, v = 1/2, target = 2, b = 2 \n x = a - b m (π - target) \n π = past π + v x + e")  # fmt: skip
    assert "percent" in shocks.change(a=2).plot().text


@pytest.mark.parametrize("both", [{"x": 2}, {"e": 2}])
def test_two_changes_in_one_line(both):
    island = pm.learn.inflation(ISLAND)
    once, twice = island.change("expected π = 2", **both), island.change("expected π = 2").change(**both)
    assert once.plot().text == twice.plot().text
    assert "ends at 2 percent" in once.plot().text and "People expect 2 percent in every year" in once.plot().text
    assert island["expected π"] == 2 and isinstance(once.name, str)


def test_the_equation_with_expected_inflation_is_right():
    assert pm.learn.inflation(ISLAND).check().good
    assert not pm.learn.inflation(ISLAND.replace("v x", "x")).change(x=2).check().good
    assert not pm.learn.inflation(ISLAND.replace("= past π  #", "= 2  #")).check().good


def test_the_computer_finds_the_rate():
    down = pm.learn.model("""expected π = 6, v = 1/2, b = 2, r = 2
        R = i − expected π
        x = −b (R − r)
        π = expected π + v x
        π = 5
        i = ?""")
    assert (down["i"], down["x"]) == (pytest.approx(9), pytest.approx(-2))
    assert "i falls from 9 to 7" in down.change(expected_π=5).plot().text


# The main graph ----------------------------------------------------------------------------------------


def test_words_of_the_main_graph():
    calm = pm.inflation().plot()
    assert "move x to 2" in calm.text and "uel" not in calm.text
    assert "ends at 3 percent" in move(calm, x=2).text and "ends at 1 percent" in move(calm, x=-2).text
    assert "along the line" in pm.inflation(x=-2).plot("curve").text
    assert {calm.figure.layout[i].dtick for i in ("xaxis", "xaxis2")} == {2}


def test_a_number_for_each_year():
    slump = pm.inflation(start=6, x=[-2, -4, -2])
    assert slump.simulate(years=4).data["π"].tolist() == [6, 5, 3, 2, 2]
    assert "from 6 to 2 percent in 3 years" in slump.plot().text and "shortfall is 8 percentage-point years" in slump.plot().text
    assert pm.inflation(e=[2, 2]).simulate(years=4).data["π"].tolist() == [2, 4, 6, 6, 6]
    assert pm.inflation(e=[2, 2], x=-4, years=2).simulate(years=3).data["π"].tolist() == [2, 2, 2, 2]
    assert slump.change(x2=0).simulate(years=4).data["π"].tolist() == [6, 5, 5, 4, 4]


@pytest.mark.parametrize(
    ("wrong", "said"),
    [
        (lambda: pm.inflation(x=[1]), "between two and eight"),
        (lambda: pm.inflation(x=[1, 2], years=2), "leave out years"),
        (lambda: pm.inflation(x=[1, 2]).change(x=2), "x2=1"),
        (lambda: pm.inflation(v=2).plot("firms"), "from 0 to 1"),
        (lambda: pm.inflation(v=0).plot("plans"), "0.1 or more"),
        (lambda: pm.inflation().plot("world", country="Brazil"), "above 30 percent"),
        (lambda: pm.inflation(country="Peru").plot("wave", country="Japan"), "names a country"),
    ],
)
def test_wrong_numbers_get_an_answer(wrong, said):
    with pytest.raises(ValueError, match=said):
        wrong()


# The other graphs -----------------------------------------------------------------------------------------


@pytest.mark.parametrize(("x", "watchful", "mean"), [(2, 4, 3), (-2, 0, 1), (-6, -4, -1)])
def test_two_kinds_of_firms(x, watchful, mean):
    graph = move(pm.inflation().plot("firms"), x=x)
    assert lines(graph) == [[watchful], [2], [mean, mean]]
    one, others = now_of(graph)[:2]
    assert (one.width[0] * watchful + others.width[0] * 2) / 100 == mean  # the areas are the average


def test_memory_and_trust():
    graph = pm.inflation(e=2).plot("trust")
    _, trust, memory = lines(graph)
    assert memory == [2] + [4] * 9 and trust == [2, 4] + [2] * 8
    _, trust, memory = lines(pm.inflation(start=6).plot("trust"))  # the bank announces its goal, and people believe it
    assert memory == [6] * 10 and trust == [6] + [2] * 9


def test_a_busy_year_every_year():
    graph = pm.inflation().plot("busy")
    assert lines(graph) == [list(range(2, 13)), [4, *range(3, 13)]]
    asleep = move(graph, forgets=1)
    assert lines(asleep) == [[2, 3, 5, 9, 17], [4, 3, 3, 3, 3]] and "from 2 to 4, 8, and 16 percent" in asleep.text


@pytest.mark.parametrize(("fall", "rates"), [(1, [8, 9, 8, 7, 6, 4]), (4, [8, 12, 4]), (3, [8, 11, 6, 4])])
def test_the_rate_on_the_way_down(fall, rates):
    graph = move(pm.inflation(start=6).plot("rate"), fall=fall)
    real, waits, whole = lines(graph)
    assert whole == rates == [a + b for a, b in zip(real, waits, strict=True)]
    assert "shortfall is 8 percentage-point years" in graph.text
    assert waits[0] == 6 and real[0] == real[-1] == 2


def test_three_plans_cost_the_same():
    for v, cost in ((0.5, 8), (1, 4)):
        graph = move(pm.inflation(start=6).plot("plans"), v=v)
        paths, bars = lines(graph)[:3], lines(graph)[3:]
        assert [sum(year[i] for year in bars) for i in range(3)] == [cost] * 3
        assert paths == [[6, 2, 2, 2, 2, 2], [6, 5, 4, 3, 2, 2], [6, 5, 3, 2, 2, 2]]
        assert f"Each plan has a cumulative shortfall of {cost} percentage-point years" in graph.text
    assert "unemployment is 9 percent for one year" in pm.inflation(start=6).plot("plans").text


def test_the_line_moves_one_year_later():
    graph = pm.inflation(x=-2).plot("lines")
    assert "people expect 2 percent, and the gap is −2. Inflation is 1 percent" in graph.text
    later = move(graph, year=2)
    assert "people expect 1 percent, and the gap is 0. Inflation is 1 percent" in later.text
    shock = pm.inflation(e=2).plot("lines")
    assert "the price shock is 2" in shock.text and "people expect 4 percent" in move(shock, year=2).text
    assert "Year 3: people expect 3" in move(pm.inflation(start=6, x=[-2, -4, -2]).plot("lines"), year=3).text


# Real countries -----------------------------------------------------------------------------------------------


def test_the_wave_of_2022():
    rates = _wave(2015)
    assert rates.shape == (10, 117) and (rates.loc[2022] > rates.loc[2021]).sum() == 108
    assert rates.median(axis=1).loc[[2019, 2022, 2024]].round(1).tolist() == [2.2, 7.9, 3.2]
    text = pm.inflation(country="Peru").plot("wave").text
    assert "8.3 percent in Peru and by 7.9" in text and "108 of 117" in text
    assert pm.inflation().plot("wave", country="Peru").text == text
    assert "of 117 countries" not in move(pm.inflation(country="Peru").plot("wave"), year=0).text
    assert "in Ghana, by 33.9 percent in Egypt" in move(pm.inflation(country="Ghana", other="Egypt").plot("wave"), year=8).text  # fmt: skip


def test_the_line_of_prices_in_the_data():
    slopes = {c: np.polyfit(p.x, p.change, 1)[0] for c, p in _line_points().items()}
    assert (len(slopes), sum(v > 0 for v in slopes.values()), round(float(np.median(list(slopes.values()))), 2)) == (48, 33, 0.15)  # fmt: skip
    six = {"United States": 0.34, "South Africa": 0.32, "Germany": 0.25, "Japan": 0.19, "Morocco": -0.01, "India": -0.16}  # fmt: skip
    assert {c: round(float(slopes[c]), 2) for c in six} == six
    graph = pm.inflation(country="Japan").plot("world")
    assert "rises more" not in graph.text and "rises less" in move(graph, rise=0.4).text
    assert "You found it" in move(graph, rise=0.19).text and "33 of 48" in move(graph, rise=0.19).text


def test_every_graph_keeps_the_equation_of_the_student():
    island = pm.learn.inflation(ISLAND)
    for name in ("firms", "trust", "busy", "rate", "plans"):
        assert island.plot(name).text == pm.inflation().plot(name).text
        with pytest.raises(ValueError, match="another equation for π"):
            island.change("π = past π / 2 + v x + e").plot(name)
    trust = island.change("expected π = 3")  # here, everybody expects the same in every year
    assert "by 3 + 2 = 5 percent" in trust.plot("firms").text and trust.plot("trust").text
    for name in ("busy", "rate", "plans"):
        with pytest.raises(ValueError, match="another equation for π"):
            trust.plot(name)


def test_the_bank_lowers_its_rate_first():
    for start, x, v in ((2, 2, 0.5), (0, 4, 1.5), (6, 1, 0.1)):
        graph = pm.inflation(start=start, x=x, v=v).plot("busy")
        rates = [y["rate"] for y in graph._engine.path(graph._state.now, 10)]
        assert 0 <= rates[1] < rates[0] and all(b > a for a, b in zip(rates[1:], rates[2:]))
        assert "lowers its rate from" in graph.text and "From year 2 on" in graph.text
    for wrong in ({"start": 0, "x": 8}, {"start": -3}):
        with pytest.raises(ValueError, match="below zero"):
            pm.inflation(**wrong).plot("busy")


@pytest.mark.parametrize("numbers", [{"x": -2}, {"x": 2, "years": 3}, {"e": 2}, {"x": 2, "e": 1}, {"x": [0, 2, -1]}])
def test_orange_is_a_movement_along_the_line_of_the_year(numbers):
    graph = pm.inflation(**numbers).plot("lines")
    seen = 0
    for year in range(1, 6):
        figure = move(graph, year=year).figure
        line = next(t for t in figure.data if t.line.color == BLUE and t.line.dash is None)
        slope = (line.y[-1] - line.y[0]) / (line.x[-1] - line.x[0])
        for t in figure.data:
            if t.mode == "lines" and t.line.color == ALONG and t.visible is not False:
                seen += 1
                for x, y in zip(t.x, t.y, strict=True):
                    assert y == pytest.approx(line.y[0] + slope * (x - line.x[0]))
    assert seen == {"-2": 1, "2": 1, "[0, 2, -1]": 1}.get(str(numbers.get("x")), 0) * ("e" not in numbers)
