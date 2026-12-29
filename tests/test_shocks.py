"""Shocks and recoveries: the main graph, the graphs behind it, and real countries."""

import math

import pandas as pd
import pytest

import pymacro101 as pm

ISLAND = """
    m = 1/2, target = 2, b = 2, v = 1/2, past π = 2, a = 0, e = 0
    x = a - b m (π - target)
    π = past π + v x + e
"""
TRUST = "π = target + v x + e"


def near(value: float, gap: float = 1e-9):
    return pytest.approx(value, abs=gap)


def move(graph, **values):
    """The same graph after a student moves its sliders."""
    year = values.pop("year", graph._state.year)
    values = {i.replace("_", " "): v for i, v in values.items()}
    state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | values, "year": year})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def path(graph, letter: str, years: int = 10) -> list[float]:
    return [v[letter] for v in graph._engine.path(graph._state.now, years)]


def island(years=6, m=0.5, b=2.0, v=0.5, target=2.0, start=2.0, a=(), e=(), floor=False, trust=False):
    """The model in plain Python, one year after the other."""
    x, prices, rates = [0.0], [start], [2 + start]
    for t in range(years):
        waits = target if trust else prices[-1]
        demand, shock = (a[t] if t < len(a) else 0.0), (e[t] if t < len(e) else 0.0)
        gap = (demand - b * m * (waits + shock - target)) / (1 + b * m * v)
        rate = 2 + waits + (demand - gap) / b
        if floor and rate < 0:
            rate, gap = 0.0, demand + b * (2 + waits)
        x.append(gap)
        prices.append(waits + v * gap + shock)
        rates.append(rate)
    return x, prices, rates


# The main graph --------------------------------------------------------------------------------------


@pytest.mark.parametrize(("target", "start"), [(1, 2), (2, 8), (3, 1)])
def test_year_0_is_always_calm(target, start):
    """A target that differs from past inflation is a new target, and it comes in year 1."""
    table = pm.shocks(target=target, start=start).simulate(years=6).data
    x, prices, _ = island(target=target, start=start)
    assert list(table["π"]) == near(prices) and list(table["x"]) == near(x)
    graph = pm.shocks(target=target, start=start).plot()
    assert f"Inflation was {start} percent, and the new target is {target} percent" in graph.text
    same = pm.shocks(target=start, start=start).change(target=target)
    assert list(same.simulate(years=6).data["π"]) == near(prices)
    code = {}
    exec(str(pm.shocks(target=target, start=start).python(years=3)), code)
    assert code["pi"] == near(prices[3])


def test_a_bank_that_never_answers():
    graph = pm.shocks(m=0, e=3).plot()
    assert "After 20 years, inflation is still 5 percent, and the target is 2 percent" in graph.text
    assert "still" not in pm.shocks(e=3).plot().text
    away = pm.shocks(m=-0.2).change(e=1)  # this one makes loans cheaper when prices run fast
    for name in ("diagram", "path", "loop"):
        assert "runs away from the target" in away.plot(name).text and "still" not in away.plot(name).text
        assert "find no balance" in pm.shocks().change(m=-1.5, e=3).plot(name).text
    for wrong in ({"m": -1}, {"m": -1.5}, {"m": -0.5, "v": 1}):
        with pytest.raises(ValueError, match="find no balance"):
            pm.shocks(**wrong)
    assert "runs away" not in pm.shocks(m=-0.2).plot().text  # without a shock, inflation is on its target
    for name in ("banks", "rate"):
        with pytest.raises(ValueError, match="runs away"):
            away.plot(name)


def test_every_graph_keeps_the_equations_of_the_student():
    trust = pm.learn.shocks(ISLAND).change(TRUST).change(e=3)
    banks = trust.plot("banks")
    for m, gap, price in ((0.5, "gap", "π"), (2, "second gap", "other")):
        x, prices, _ = island(10, m=m, e=[3], trust=True)
        assert path(banks, gap) == near(x) and path(banks, price) == near(prices)
    assert "island 1 has a cumulative shortfall of 2 percentage-point years" in banks.text and "island 2 has a cumulative shortfall of 4 percentage-point years" in banks.text  # fmt: skip
    for own in ("π = 2 past π + v x + e", "x = a - (π - target)"):
        for name in ("banks", "rate", "trust"):
            with pytest.raises(ValueError, match="other equations"):
                pm.learn.shocks(ISLAND).change(own).change(e=3).plot(name)
        assert pm.learn.shocks(ISLAND).change(own).change(e=3).plot().text


@pytest.mark.parametrize("v", [0.1, 0.5, 1.5])
@pytest.mark.parametrize("m", [0.05, 0.5, 3])
def test_the_bill_has_no_end_of_its_own(v, m):
    """After thousands of years, all gaps together are e / v, whatever the bank does."""
    lost = -sum(island(20000, m=m, v=v, e=[3])[0])
    assert lost == near(3 / v, 1e-6)
    said = move(pm.shocks(e=3).plot("banks"), v=v, m1=m, m2=m).text
    assert f"each island has a cumulative shortfall of {round(3 / v, 1):g} percentage-point years" in said


def test_the_border_of_the_trap():
    """With the rate at zero, prices fall without end when inflation is once below −2 percent."""
    graph = pm.shocks(a=-5, years=3).plot("rate")
    for a in range(-10, 0):
        for years in (1, 2, 3, 5):
            for v in (0.1, 0.3, 0.5, 1.0):
                far = island(400, a=[a] * years, v=v, floor=True)[1][-1]
                said = move(graph, a=float(a), years_of_a=float(years), v=v, zero_limit=1.0).text
                assert ("does not come back by itself" in said) == (far < -3), (a, years, v, far)
                assert ("still comes back" in said) <= (abs(far - 2) < 0.01), (a, years, v, far)


def test_the_words_tell_when_the_rate_would_be_below_zero():
    one, two = (pm.shocks(a=-10, years=n).plot().text for n in (1, 2))
    assert "below zero in 1 year, down to −0.4 percent" in one and "below zero in 3 years, down to −3.4 percent" in two
    for calm in (pm.shocks(e=3), pm.shocks(a=-3, years=3), pm.shocks(target=5, start=5).change(target=2)):
        assert "below zero" not in calm.plot().text
    typed = pm.learn.shocks(ISLAND)
    assert "down to −0.4 percent" in typed.change(a=-10).plot().text
    assert "below zero" not in typed.change("x = a - (π - 2)").change(a=-10).plot().text  # another rule


def test_the_words_follow_the_year():
    graph = pm.shocks(e=3).plot()
    assert "Year 1: inflation is 4 percent" in graph.text and "Year 2: inflation is 3.33 percent" in move(graph, year=2).text  # fmt: skip


@pytest.mark.parametrize("m", [0, 0.5, 2])
def test_the_names_of_the_lines_stand_inside_the_picture(m):
    figure = pm.shocks(m=m).change(a=-3).plot().figure
    (left, right), (low, high) = figure.layout.xaxis.range, figure.layout.yaxis.range
    for name in ("demand now", "supply", "year 1"):
        note = next(n for n in figure.layout.annotations if n.text == name)
        assert left <= note.x <= right and low <= note.y <= high


# The graphs behind it -----------------------------------------------------------------------------------


def test_the_rule():
    graph = pm.shocks().plot("rule")
    assert "real rate of 3 percent" in graph.text and "the bank announces 5 percent" in graph.text
    assert "real rate of 6 percent" in pm.shocks(m=2).plot("rule").text
    assert "raises its rate by 1.5 points" in move(graph, π=3).text and "Taylor principle" in move(graph, π=3).text
    assert "breaks the Taylor principle" in move(graph, m=-0.25).text and "by 1 point. The real" in move(graph, m=0.0).text  # fmt: skip
    assert "on target" in move(graph, π=2.0).text and "1 below the target" in move(graph, π=1.0).text


@pytest.mark.parametrize("shock", [{"e": 3}, {"a": -3, "years": 3}, {"e": -1, "a": 2}])
def test_two_banks(shock):
    graph = pm.shocks(**shock).plot("banks")
    a, e = [shock.get("a", 0)] * shock.get("years", 1), [shock.get("e", 0)]
    for m, gap, price in ((0.5, "gap", "π"), (2, "second gap", "other")):
        x, prices, _ = island(10, m=m, a=a, e=e)
        assert path(graph, gap) == near(x) and path(graph, price) == near(prices)


def test_the_bill_of_two_banks():
    graph = pm.shocks(e=3).plot("banks")
    assert "4 percent with bank 1 and 3 percent with bank 2" in graph.text and "each island has a cumulative shortfall of 6 percentage-point years" in graph.text  # fmt: skip
    assert "each island has a cumulative shortfall of 3 percentage-point years" in move(graph, v=1.0).text
    assert "does nothing against inflation" in move(graph, m1=0.0).text and "5 percent with bank 1" in move(graph, m1=0.0).text
    assert "neither island loses anything" in pm.shocks(a=-3).plot("banks").text
    fall = pm.shocks(target=5, start=5).change(target=2).plot("banks")
    assert "each island has a cumulative shortfall of 6 percentage-point years" in fall.text and "target" in {s["letter"] for s in fall._picture.sliders}
    assert pm.shocks(m=3).plot("banks")._state.now["m2"] == 3 and pm.shocks(m=1).plot("banks")._state.now["m1"] == 1


@pytest.mark.parametrize("m", [0.5, 2])
def test_the_bill_with_trust(m):
    graph = pm.shocks(e=3, m=m).plot("trust")
    with_trust = -sum(island(60, m=m, e=[3], trust=True)[0])
    assert f"shortfall is 6 percentage-point years when people have memory, and {with_trust:g} when they trust the bank" in graph.text
    assert "3 points lower, it is 6 with memory, and 0 with trust" in graph.text
    tall = [sum(t.y[k] for t in graph.figure.data if t.hoverinfo != "skip") for k in range(4)]
    assert tall == near([6, with_trust, 6, 0], 1e-3)
    later = move(graph, fall=2.0).text
    first = island(1, m=m, start=4)[2][1]
    assert "announces 6 percent under the old target" in later and f"{first:.3g} percent with memory, and only 4 percent" in later  # fmt: skip
    with pytest.raises(ValueError, match="m = 0"):
        pm.shocks(m=0, e=3).plot("trust")


@pytest.mark.parametrize("years", [1, 2, 3])
@pytest.mark.parametrize("floor", [False, True])
def test_the_rate_of_the_bank(years, floor):
    graph = move(pm.shocks(a=-10, years=years).plot("rate"), zero_limit=float(floor))
    x, prices, rates = island(6, a=[-10] * years, floor=floor)
    assert path(graph, "gap", 6) == near(x) and path(graph, "π", 6) == near(prices)
    assert path(graph, "i", 6) == near(rates)
    runs = floor and years > 1
    assert ("faster and faster" in graph.text) == runs and ("still comes back" in graph.text) == (floor and not runs)


def test_the_rate_after_a_price_shock():
    graph = pm.shocks(e=3).plot("rate")
    assert "5, 6.67, and 5.78 percent" in graph.text
    assert "never asks for less than zero" in move(graph, zero_limit=1.0).text
    trust = pm.learn.shocks(ISLAND).change(TRUST).change(e=3).plot("rate")
    assert path(trust, "i", 4) == near(island(4, e=[3], trust=True)[2]) and "i = 2 + target" in trust._picture.subtitle


def test_the_path_of_the_island():
    graph = pm.shocks(a=-3, years=3).plot("loop")
    x, prices, _ = island(14, a=[-3] * 3)
    points = next(t for t in graph.figure.data if t.mode == "lines+markers+text")
    assert list(points.x) == near(x) and list(points.y) == near(prices)
    assert "All bad years together: −4.2 percent. All good years together: 4.2 percent." in graph.text
    assert len(next(t for t in move(graph, year=3).figure.data if t.mode == "lines+markers+text").x) == 4 and "Year 3: the gap is −0.9" in move(graph, year=3).text
    assert "one straight line" in pm.shocks(e=3).plot("loop").text
    assert pm.shocks().plot("loop").text == graph.text  # without a shock, the graph brings its own


@pytest.mark.parametrize("name", ["rule", "banks", "trust", "rate", "loop"])
def test_a_typed_model_has_the_same_graphs(name):
    short, typed = pm.shocks(e=3), pm.learn.shocks(ISLAND).change(e=3)
    assert typed.plot(name).text == short.plot(name).text


def test_a_picture_with_four_panels_is_higher(monkeypatch, tmp_path):
    seen = []
    monkeypatch.setattr("plotly.graph_objects.Figure.write_image", lambda self, file, scale=1: seen.append(self.layout.height))  # fmt: skip
    for graph, more in ((pm.saving().plot("gifts"), {}), (pm.shocks(e=3).plot(), {}), (pm.saving().plot("gifts"), {"height": 4})):  # fmt: skip
        pm.save(graph, tmp_path / "picture.png", **more)
    assert seen == [near(5.6 * 96), near(3.6 * 96), near(4 * 96)]


def test_a_graph_says_which_line_is_missing():
    with pytest.raises(ValueError, match="needs one more line"):
        pm.learn.shocks("past π = 2, v = 1/2, x = 0, e = 0 \n π = past π + v x + e").plot("banks")


# Real countries --------------------------------------------------------------------------------------------


def test_two_shocks_in_real_countries():
    graph = pm.shocks().plot("world", country="Peru")
    assert "In 2008, inflation rose in 110 of 118 countries" in graph.text and "In Peru, the gap changed by 3.2" in graph.text  # fmt: skip
    later = move(graph, year=9)
    assert "came together in 88 of them" in later.text and "of 120 countries" in later.text
    points = next(t for t in later.figure.data if t.text is not None and len(t.text) > 100)
    seen = [(a, b) for a, b in zip(points.x, points.y, strict=True) if a is not None and b is not None]
    assert len(seen) == 120 and sum(a < 0 and b < 0 for a, b in seen) == 88
    prices = pm.data("prices").pivot(index="year", columns="country", values="inflation")
    peru = points.y[list(points.text).index("Peru")]
    assert peru == near(prices["Peru"][2009] - prices["Peru"][2008], 0.006)
    high = [c for c, y in zip(points.text, points.y, strict=True) if y is not None and prices[c][2009] > 30]
    assert not high
    with pytest.raises(ValueError):
        pm.shocks().plot("world", country="Atlantis")


def test_a_real_bank_beside_the_rule():
    bank = pm.policy(country="Brazil")
    graph = bank.plot("rule")
    first = graph._picture.clock["zero"]
    d = bank.data
    for year in (2010, 2022):
        rule = 2 + d.inflation[str(year - 1)] + 0.5 * (d.inflation[str(year)] - 2)
        text = move(graph, year=year - first).text
        assert f"In {year}, prices rose by" in text and f"asks for a rate of {rule:.1f}".rstrip("0").rstrip(".") in text
    text = move(graph, year=2022 - first, m=2.0, target=3.0, r=1.0).text
    rule = 1 + d.inflation["2021"] + 2 * (d.inflation["2022"] - 3)
    assert f"asks for a rate of {rule:.1f}".rstrip("0").rstrip(".") in text


def test_how_many_banks_are_below_the_rule():
    d = pm.data("central banks")
    rate, prices = (d.pivot(index="year", columns="country", values=i) for i in ("rate", "inflation"))
    graph = pm.policy(country="Japan").plot("rule")
    for year in (2009, 2021):
        gap = (2 + prices.loc[year - 1] + 0.5 * (prices.loc[year] - 2) - rate.loc[year]).dropna()
        text = move(graph, year=year - graph._picture.clock["zero"]).text
        assert f"{(gap > 1e-9).sum()} of {len(gap)} central banks were below the rule" in text
    assert isinstance(rate, pd.DataFrame) and math.isfinite(gap.sum())


def test_a_sum_of_gaps_is_a_cumulative_shortfall_and_lost_output_counts_units():
    """A gap is a percent of the output of its own year, so a sum of gaps is no percent of one year."""
    slump = pm.cycle(x=[-2, -4, -2]).plot().text
    assert "8 percentage-point years, and the lost output is 58 units" in slump
    crisis = pm.economy().plot("crisis")
    assert "shortfall is 2 percentage-point years" in move(crisis, help=2.0).text
    assert "shortfall is 6 percentage-point years" in move(crisis, help=3.0).text
    assert "shortfall is 1 percentage-point year." in pm.inflation(x=-1).plot().text
    # one bad year of 4 and one good year of 1: the reader hears that the good one counts against the bad one
    both = pm.inflation(x=[-4, 1]).plot().text
    assert "shortfall is 3 percentage-point years. Good years are taken off this sum." in both
    # the distance from an old path is no output gap, so it keeps its own words
    whole = pm.economy().change(e=3).plot().text
    assert "below its old path by 13.2 percentage-point years" in whole and "shortfall" not in whole
    prices, fuel = pm.inflation(start=6), pm.shocks(e=3)
    graphs = (fuel.plot("trust"), fuel.plot("banks"), prices.plot("plans"), prices.plot("rate"))
    for graph in graphs:
        assert "shortfall" in graph.text and "lost output" not in str(graph._picture.layout).lower() + graph.text.lower()
