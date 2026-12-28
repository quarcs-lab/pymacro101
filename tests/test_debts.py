"""Public debt: where it rests, where it tips, and what real governments owe. Every number has its own calculation here."""

import math
import re

import pytest

import pymacro101 as pm
from pymacro101._live import State

near = lambda x: pytest.approx(x, abs=1e-6)  # noqa: E731
MODEL = """
    debt = 0.5
    deficit = 0.01
    i = 0.04
    g = 0.05
    Δdebt = (i - g) debt + deficit
"""


@pytest.fixture(scope="module")
def island():
    return pm.learn.debt(MODEL)


@pytest.fixture(scope="module")
def nervous(island):
    return island.change("i = 0.02 + 0.04 debt")


def move(graph, **now):
    state = State(**{**graph._state.__dict__, "now": graph._state.now | now})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def path(debt, deficit, g, base, fear=0.0, years=60):
    found = [debt]
    for _ in range(years):
        d = found[-1]
        found.append(d + min(10 - d, (base + fear * d - g) * d + deficit))
    return found


def line(graph, k):
    return [float(v) for v in graph.figure.data[k].y]


def test_both_forms_give_the_same_path(island):
    own = path(0.5, 0.01, 0.05, 0.04)
    assert list(island.simulate(years=60).data["debt"]) == near(own)
    assert list(pm.debt().simulate(years=60).data["debt"]) == near(own)
    assert line(pm.debt().plot(), 1) == near(own)
    assert own[60] == pytest.approx(0.726, abs=5e-4)


# The words above the graph ---------------------------------------------------------------------------------


def test_a_fixed_rate(island):
    assert "Output grows faster than the interest rate. The debt comes closer and closer to a rest, 100 percent of output." in island.plot().text  # fmt: skip
    late = island.change(g=0.03).plot().text
    assert "never rests" in late and "to 172.5 percent" in late and "tipping" not in late
    assert "at its resting point, 50 percent" in island.change(deficit=0.005).plot().text
    assert "slowly toward zero" in island.change(deficit=0).plot().text
    assert "savings" in island.change(deficit=-0.01).plot().text
    assert "stays where it is" in island.change(i=0.06, deficit=-0.005).plot().text


def test_a_surplus_is_enough_only_for_a_small_debt(island):
    """With interest above growth, the border is surplus / (i − g)."""
    falls = island.change(i=0.06, deficit=-0.01).plot().text
    assert "so the debt ratio falls" in falls and "tipping point is 100 percent" in falls
    climbs = island.change(i=0.06, deficit=-0.002).plot().text
    assert "never rests" in climbs and "tipping point is 20 percent" in climbs


def test_nervous_lenders_take_the_resting_point_away(nervous):
    """The error of version 0.19: the words still said that the debt rests at 100 percent."""
    text = nervous.plot().text
    assert "never rests" in text and "100 percent" not in text
    assert line(nervous.plot(), 1) == near(path(0.5, 0.01, 0.05, 0.02, 0.04))


@pytest.mark.parametrize("deficit", [0.0, 0.002, 0.004])
def test_two_points(nervous, deficit):
    """0.04 debt² − 0.03 debt + deficit = 0 has two solutions: a resting point and a tipping point."""
    root = math.sqrt(0.03**2 - 4 * 0.04 * deficit)
    rest, tip = (0.03 - root) / 0.08, (0.03 + root) / 0.08
    model = nervous.change(deficit=deficit)
    below, above = (model.change(debt=tip + k).plot() for k in (-0.1, 0.1))
    tip_words = f"{round(100 * tip, 1):g} percent"
    assert f"The tipping point is {tip_words}" in below.text and "climbs without end" in below.text
    if rest > 0.001:
        assert f"comes closer and closer to a rest, {round(100 * rest, 1):g} percent of output" in below.text
    else:
        assert "slowly toward zero" in below.text
    assert f"above the tipping point of {tip_words}" in above.text and "a rest, " not in above.text
    assert line(below, 1)[-1] < line(below, 1)[0] and line(above, 1)[-1] > line(above, 1)[0]
    lines = [t for t in below.figure.data if t.line.dash == "dot" and t.visible]
    assert [t.y[0] for t in lines] == near([rest, tip] if rest > 0.001 else [tip])


def test_exactly_on_the_border(island):
    """0.05 debt² − 0.04 debt + 0.006 = 0.05 (debt − 0.2) (debt − 0.6)"""
    text = island.change("i = 0.01 + 0.05 debt", debt=0.6, deficit=0.006).plot().text
    assert "exactly on the tipping point, 60 percent" in text and "comes closer and closer to 20 percent" in text


def test_the_two_points_meet(nervous):
    """The largest deficit that still has a resting point is 0.03² / (4 × 0.04)."""
    most = 0.03**2 / 0.16
    assert "never rests" in nervous.change(deficit=most + 1e-4, debt=0.1).plot().text
    assert "closer to a rest" in nervous.change(deficit=most - 1e-4, debt=0.1).plot().text


def test_the_words_follow_the_sliders(island, nervous):
    graph = island.change("i = 0.01 + 0.05 debt").plot()
    assert "never rests" in graph.text
    assert "closer to a rest, 20 percent" in move(graph, deficit=0.006).text
    assert "above the tipping point of 60 percent" in move(graph, deficit=0.006, debt=0.7).text
    assert "tipping point is 75 percent" in move(nervous.plot(), deficit=0.0).text


def test_a_rule_for_the_deficit():
    """Another equation of a student: the government saves more when it owes more."""
    text = pm.learn.debt("debt = 0.5, i = 0.06, g = 0.05 \n deficit = 0.02 - 0.03 debt \n Δdebt = (i - g) debt + deficit").plot().text  # fmt: skip
    assert "The debt comes closer and closer to a rest, 100 percent of output." in text
    assert "interest rate" not in text  # here, this is not the reason


def test_an_equation_of_another_kind_gets_no_wrong_words():
    model = pm.learn.debt("debt = 0.5, deficit = 0.01, g = 0.05 \n i = 0.02 + 0.03 debt^3 \n Δdebt = (i - g) debt + deficit")  # fmt: skip
    text = model.plot().text
    assert "a rest" not in text and "tipping" not in text
    assert "percent of output" in model.change(deficit=0).plot().text


def test_a_debt_without_end_still_has_a_graph(nervous):
    graph = nervous.change(debt=2).plot()
    assert "passes 1,000 percent of output before year 60" in graph.text and "?" not in graph.text
    assert max(line(graph, 1)) == near(10)


def test_a_percent_is_not_a_part(island):
    with pytest.raises(ValueError, match="For 4 percent, write i=0.04"):
        pm.debt(i=4)
    with pytest.raises(ValueError, match="For 50 percent, write debt=0.5"):
        pm.debt(debt=50)
    with pytest.raises(ValueError, match="i = 0.02 \\+ 0.04 debt"):
        island.change("i = 2 + 4 debt")


# The graphs behind the main one -----------------------------------------------------------------------------


def test_three_forces(nervous):
    bars = list(pm.debt().plot("forces").figure.data[0].y)
    assert bars == near([2, -2.5, 1, 0.5])
    assert list(pm.debt(debt=1).plot("forces").figure.data[0].y) == near([4, -5, 1, 0])
    assert "stays where it is" in pm.debt(debt=1).plot("forces").text
    assert "rises by 1.5 points" in pm.debt(g=0.03).plot("forces").text
    assert list(nervous.change(debt=1).plot("forces").figure.data[0].y) == near([6, -5, 1, 2])


def test_several_starts(nervous):
    graph = nervous.change(deficit=0).plot("starts")
    blue, orange = line(graph, 9), line(graph, 5)
    assert orange == near(path(0.8, 0, 0.05, 0.02, 0.04, 80)) and blue == near(path(0.5, 0, 0.05, 0.02, 0.04, 80))
    assert blue[60] == pytest.approx(0.186, abs=5e-4) and orange[60] == pytest.approx(1.179, abs=5e-4)
    assert [line(pm.debt().plot("starts"), k)[80] for k in (0, 1, 2)] == near([path(s, 0.01, 0.05, 0.04, 0, 80)[80] for s in (0, 1, 1.5)])  # fmt: skip


def test_lenders(nervous):
    graph = pm.debt().plot("lenders")
    assert "never rests" in graph.text and "At a debt of 75 percent" in graph.text
    for g in (graph, nervous.plot("lenders")):
        paths = [t for t in g.figure.data if t.xaxis == "x2" and t.line.dash != "dash"][:2]
        assert list(paths[0].y) == near(path(0.5, 0.01, 0.05, 0.04, 0, 80))
        assert list(paths[1].y) == near(path(0.5, 0.01, 0.05, 0.02, 0.04, 80))
    later = move(graph, debt=0.8, deficit=0.0)
    calm = [t for t in later.figure.data if t.xaxis == "x2" and t.line.dash != "dash"][0]
    assert list(calm.y) == near(path(0.8, 0, 0.05, 0.02 + 0.04 * 0.8, 0, 80))
    with pytest.raises(ValueError, match="ask for more when the debt is higher"):
        nervous.change("i = 0.05 - 0.01 debt").plot("lenders")


def test_the_books_of_one_year():
    text = pm.debt().plot("budget").text
    for part in ("140 units", "119 units", "borrow 21", "7 units for the primary deficit", "14 units", "371 units"):
        assert part in text
    graph = move(pm.debt().plot("budget"), T=150.0)
    assert "pays back 10 units" in graph.text and "340 units" in graph.text
    heights = [0.0, 0.0]
    for bar in (t for t in graph.figure.data if t.hoverinfo != "skip"):  # without the gray frames of before
        heights[bar.x[0]] += bar.y[0]
    assert heights == near([150, 150])


def test_units_and_ratio():
    debt, output = 350.0, 700.0
    for _ in range(30):
        debt, output = debt * 1.04 + 0.01 * output, output * 1.05
    text = pm.debt().plot("units").text
    assert f"{debt:,.0f} units" in text and f"{output:,.0f} units" in text and "62.5 percent" in text
    assert debt / output == pytest.approx(0.62478, abs=1e-5)


def test_a_gift_and_its_tax():
    graph = move(pm.debt().plot("gift"), i=0.04)
    assert "7.28 units" in graph.text
    late = move(graph, years=30.0)
    assert f"{7 * 1.04**30:.1f} units" in late.text and "0.75 percent" in late.text


def test_side_graphs_need_the_usual_equation():
    other = pm.learn.debt("debt = 0.5, deficit = 0.01, i = 0.04, g = 0.05 \n Δdebt = ((1 + i) / (1 + g) - 1) debt + deficit")  # fmt: skip
    assert "closer to a rest" in other.plot().text
    with pytest.raises(ValueError, match="is for the equation"):
        other.plot("forces")


# Real governments -------------------------------------------------------------------------------------------


def test_public_debt_table():
    d = pm.data("public debt")
    assert "CC BY 4.0" in d.attrs["source"] and "World Bank" in d.attrs["source"]
    assert d.country.nunique() == 191 and (d.year.min(), d.year.max()) == (2000, 2025)
    assert not d.duplicated(["code", "year"]).any() and d.debt.between(0, 700).all()
    both = d[d.year.isin([2019, 2020])].pivot(index="country", columns="year", values="debt").dropna()
    assert (len(both), int((both[2020] > both[2019]).sum())) == (189, 175)


def test_a_real_government():
    text = pm.debt(country="Jamaica").plot().text
    d = pm.data("public debt").set_index(["country", "year"]).debt
    assert f"owed {d['Jamaica', 2024]:g} percent" in text and f"it was {d['Jamaica', 2000]:g} percent" in text
    assert "Ghana owed" in pm.debt(country="JPN", other="Ghana").plot().text
    assert "In 2001, it was" in pm.debt(country="Ecuador").plot().text
    assert pm.debt(country="Japan").data.loc["2020", "change"] == pytest.approx(d["Japan", 2020] - d["Japan", 2019])
    with pytest.raises(ValueError, match="real numbers of the past"):
        pm.debt(country="Japan").change(debt=1)
    with pytest.raises(ValueError, match="its own numbers"):
        pm.debt(country="Japan", i=0.02)


def test_groups_and_bills():
    bills = pm.data("interest bill").set_index("country")
    group = bills.group.replace({"upper middle": "middle", "lower middle": "middle"})
    d = pm.data("public debt").pivot(index="country", columns="year", values="debt")
    middle = d[2024].groupby(group).median()
    text = pm.debt(country="Bolivia").plot("groups").text
    said = re.search(r"it was ([\d.]+) percent in rich countries, ([\d.]+) in middle-income countries, and ([\d.]+) in poor", text)  # fmt: skip
    assert [float(v) for v in said.groups()] == pytest.approx([middle[i] for i in ("high", "middle", "low")], abs=0.051)
    world = pm.debt().plot("world", country="France").text
    assert "4.2 percent of the revenue" in world and "Sri Lanka had nearly the same debt" in world
    with pytest.raises(ValueError, match="no interest bill for Venezuela in 2022"):
        pm.debt().plot("world", country="Venezuela")
