"""The whole island of Chapter 16: one path, one gap, a crisis of banks, players, plans, and real countries."""

import re
from itertools import product

import numpy as np
import pytest

import pymacro101 as pm
from pymacro101.facts import currencies
from pymacro101.models import realcrisis

TYPED = """
    s = 0.2, m = 1/2, e = 0, past π = 2, K = 1077, potential Y = 700
    loan rate = 2 + m (π - 2)
    x = -2 (loan rate - 2)
    π = past π + x / 2 + e
    Y = potential Y (1 + x / 100)
    ΔK = (s - (loan rate - 2) / 100) potential Y - 0.1 K
    Δpotential Y = (0.02 + ΔK / (3 K)) potential Y
"""


def near(value, tol=0.006):
    return pytest.approx(value, abs=tol)


def moved(graph, **now):
    now = {k.replace("_", " "): float(v) for k, v in now.items()}
    state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | now})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def by_hand(years, e=0.0, s=0.2, m=0.5, a=0.0, premium=0.0, long=1):
    """The island with plain Python, one line for each equation."""
    past, tools, path, rows = 2.0, 1077.0, 700.0, []
    for t in range(years + 1):
        now = 1 <= t <= long
        shock, extra, push = (e if t == 1 else 0), (premium if now else 0), (a if now else 0)
        x = (push - 2 * extra - 2 * m * (past + shock - 2)) / (1 + 2 * m / 2)
        inflation = past + x / 2 + shock
        rate = 2 + m * (inflation - 2) + extra
        rows.append((x, inflation, path * (1 + x / 100), tools))
        more = ((s if t else 0.2) - (rate - 2) / 100) * path - 0.1 * tools
        past, tools, path = inflation, tools + more, path * (1.02 + more / (3 * tools))
    return np.array(rows)


@pytest.mark.parametrize("change", [{"e": 2}, {"m": 1.5, "e": -1}, {"a": -3, "premium": 2}])
def test_the_island_follows_its_equations(change):
    table = pm.economy(**change).simulate(years=25).data
    hand = by_hand(25, **change)
    for k, letter in enumerate(("x", "π", "Y", "K")):
        assert list(table[letter]) == pytest.approx(list(hand[:, k]), rel=1e-9, abs=1e-9), letter


def test_a_shock_passes_and_leaves_a_small_mark():
    calm, fuel = (pm.economy(e=e).simulate(years=40).data for e in (0, 3))
    assert fuel["x"].iloc[1] == near(-2) and fuel["π"].iloc[1] == near(4)
    assert calm["K"].iloc[8] - fuel["K"].iloc[8] == near(16.6, 0.1)
    far = 100 * (fuel["Y"] / calm["Y"] - 1)
    assert far.iloc[40] == near(-0.03, 0.005)
    text = pm.economy().change(e=3).plot().text
    assert "output comes back" in text and "2,282.75" not in text and "0.43 percent lower" in text


def test_a_typed_island_and_the_words_about_a_small_mark():
    typed = pm.learn.economy("""
        s = 0.2, m = 1/2, e = 0, past π = 2, K = 1077, potential Y = 700
        loan rate = 2 + m (π - 2)
        x = -2 (loan rate - 2)
        π = past π + x / 2 + e
        Y = potential Y (1 + x / 100)
        ΔK = (s - (loan rate - 2) / 100) potential Y - 0.1 K
        Δpotential Y = (0.02 + ΔK / (3 K)) potential Y
    """)
    assert typed.check().good
    later = typed.change(e=3)
    assert later.plot().text == pm.economy().change(e=3).plot().text
    assert "hardly changes (2,282.75, not 2,283.35)" in later.simulate(years=40).plot("Y").text


def test_the_town_map_shows_one_year():
    told = moved(pm.economy().plot("map"), e=3).text
    assert "706.6 units" in told and "rate of 5 percent" in told


def test_the_books_of_the_banks():
    graph = pm.economy().plot("banks")
    assert "falls by 50 percent" in graph.text
    assert "falls by 25 percent" in moved(graph, own=20).text
    assert "8.4 units of savings are missing" in moved(graph, loss=12).text


@pytest.mark.parametrize(
    "move, gaps",
    [({}, [0, -2, -4, -8, -6, -12]), ({"help": 3}, [0, -2, -4, 0, 0, 0]), ({"trust": 1}, [0, -2, -2, -2, 0, 0])],
)
def test_a_crisis_of_banks_with_early_and_late_help(move, gaps):
    graph = moved(pm.economy().plot("crisis"), **move)
    assert list(graph.figure.data[1].y) == near(gaps, 0.01)


def test_no_player_wins_everything():
    graph = pm.economy(surprises=7).plot("players")
    hopeless = moved(graph, answer=0).text
    assert "output is 0 percent away" in hopeless and "inflation 3 points away" in hopeless
    strict = moved(graph, answer=1).text
    assert "output is 1.5 percent away" in strict and "inflation 0 points away" in strict
    with pytest.raises(ValueError):
        pm.economy().plot("nobody")


def test_a_plan_has_winners_and_losers():
    graph = pm.economy(surprises=7).plot("plans")

    def shown(**now):
        notes = moved(graph, **now).figure.layout.annotations
        return " ".join(n.text for n in notes)

    assert "4.64 units" in shown() and "4.53 units" in shown(s=0.25)
    assert "105 percent of output" in shown(deficit=3)
    assert "0.55 points" in shown(m=2) and "7.9 percent" in shown(m=2)


def test_the_end_of_the_game_gives_both_distances_and_no_winner():
    game = pm.economy(surprises=7).simulate(years=20, R=[2] * 20)
    told = game.plot().text if hasattr(game, "plot") else ""
    assert "for output and" in told and "The rule has 1.29 and 1.56" in told
    assert not re.search(r"better than|worse than", told)


def test_crises_of_banks_have_a_source_and_leave_out_what_is_missing_there():
    table = pm.data("bank crises")
    assert "CC BY 4.0" in table.attrs["source"] or "CC BY 4.0" in str(table.attrs)
    assert len(table) == 137 and table["country"].nunique() == 107
    assert (table["start"] <= table["end"]).all() and table["end"].max() <= 2017
    text = pm.economy().plot("world", country="Mexico").text
    assert "62 of the 114 crises" in text and "6.1 percent below" in text


@pytest.mark.parametrize("place", [realcrisis, currencies])
def test_the_countries_without_a_list_of_crises_have_the_names_of_the_data(place):
    """A name that the data no longer have leaves nobody out, and the graph changes without a word."""
    names = set(pm.data("penn").country)
    assert set(place.WITHOUT) <= names, f"not in the data: {set(place.WITHOUT) - names}"
    assert not set(place.WITHOUT) & set(pm.data("bank crises").country)


def test_the_line_without_a_crisis_leaves_these_countries_out():
    hit, others = realcrisis._after()
    assert not set(realcrisis.WITHOUT) & set(realcrisis._distances().index.get_level_values("country"))
    assert len(hit) == 114 and others[10].median() == near(2.42) and hit[10].median() == near(-4.93)
    ours = [others.median().tolist(), hit.median().tolist()]
    facts = pm.facts.output_after_bank_crises().data  # the same question, calculated in another place of the library
    assert facts["without a crisis in the same years"].tolist() == pytest.approx(ours[0])
    assert facts["with a crisis of banks"].tolist() == pytest.approx(ours[1])
    drawn = [list(line["y"]) for line in pm.economy().plot("world").figure.data if len(line["y"]) == 12]
    assert any(line == pytest.approx(ours[0], abs=0.005) for line in drawn)


def test_a_real_country_beside_the_island():
    graph = pm.economy(country="United States", since=2009, a=-2, premium=4, years=3, trust=True).plot()
    assert "−2.9, −2, and −2.2 percent" in graph.text and "−0.4, 1.6, and 3.2 percent" in graph.text
    assert "no shock yet" in pm.economy(country="Kenya", since=2008).plot().text
    with pytest.raises(ValueError):
        pm.economy(country="Atlantis")


def positions(graph, few=5):
    """Each slider alone, all of its ends together, and both together with expensive fuel."""
    values = {i["letter"]: i["values"] for i in graph._picture.sliders}
    some = {i: v[:: max(1, len(v) // few)] + [v[-1]] for i, v in values.items()}
    alone = [{i: n} for i, v in some.items() for n in v]
    return alone + [dict(zip(values, c)) for c in product(*((v[0], v[-1]) for v in values.values()))]


@pytest.mark.parametrize("start", [{}, {"e": 3}, {"premium": 4, "years": 3}, {"start": 5, "target": 2}])
def test_the_words_about_the_years_are_true_for_every_slider(start):
    graph = pm.economy(**start).plot()
    old = graph._engine.path(graph._state.start, 40)
    for change in positions(graph):
        here = moved(graph, **{k.replace(" ", "_"): v for k, v in change.items()})
        text, new = here.text, here._engine.path(here._state.now, 40)
        far = [100 * (a["Y"] / b["Y"] - 1) for a, b in zip(new, old)]
        base = [100 * (a["path"] * a["A"] / b["path"] / b["A"] - 1) for a, b in zip(new, old)]
        lasting = any(abs(here._state.now[i] - here._state.start[i]) > 1e-9 for i in ("s", "A"))
        said = re.search(r"(above|below) its old path by ([\d.,]+) percentage-point", text)
        assert not (said and lasting), text
        if said:
            assert float(said[2]) * (1 if said[1] == "above" else -1) == near(sum(far), 0.06), text
        if "comes back." in text or "very slowly" in text:
            assert not lasting, text
        if "output comes back." in text:
            assert abs(far[-1]) < 0.1 and max(map(abs, far)) > 0.1 * abs(far[-1]), text
        if up := re.search(r"up to ([\d.]+) percent (lower|higher)", text):
            assert float(up[1]) == near(-min(base) if up[2] == "lower" else max(base)), text
            assert ("expensive" in text) == (up[2] == "lower"), text
        if most := re.search(r"at most ([\d.]+) percent (above|below)", text):
            assert float(most[1]) == near(max(map(abs, far))), text
            assert max(map(abs, far)) > abs(far[-1]) + 1e-12, text
        if "still moves away" in text:
            assert max(map(abs, far[:-1])) < abs(far[-1]), text
        low = min(v["loan rate"] - v["premium"] + v["past π"] for v in new)
        if change and "stops at zero" in text:
            assert low < 0, text
        elif text.startswith("With"):
            assert low > -0.06, text


def test_tools_make_output_in_year_0_and_the_island_comes_back():
    calm = pm.economy()
    for tools in (400, 800, 1200, 2000):  # later, a very small part stays, because the line for the path adds up yearly steps
        far = calm.change(K=tools).simulate(years=30).data["Y"] / calm.simulate(years=30).data["Y"] - 1
        assert (far > 0).all() if tools > 1077 else (far < 0).all()
        assert (far.abs().diff().dropna() < 0).all()  # it comes back
    assert calm.change(K=800).path == near(700 * (800 / 1077) ** (1 / 3))
    assert calm.change(K=800, path=700).path == 700  # who types both numbers gets both
    assert near(calm.change(K=800).Y) == calm.change("K = 800").Y
    typed = pm.learn.economy(TYPED).change(K=800)
    assert typed["potential Y"] == near(700 * (800 / 1077) ** (1 / 3))
    curve = calm.plot(x="K", y="Y")
    assert moved(curve, K=800).figure.data[1].y is not None and "falls from 700 to 633.95" in moved(curve, K=800).text


def test_a_new_habit_works_from_year_1_and_its_tools_from_year_2():
    calm, more = (m.simulate(years=3).data for m in (pm.economy(), pm.economy().change(s=0.3)))
    assert more["Y"].iloc[1] == near(calm["Y"].iloc[1]) and more["K"].iloc[1] == near(calm["K"].iloc[1])
    assert more["K"].iloc[2] > calm["K"].iloc[2] + 70 and more["Y"].iloc[2] > calm["Y"].iloc[2] + 10


def test_bars_of_a_later_year_keep_a_shock_in_its_year():
    islands = pm.economy(), pm.economy(e=3), pm.economy(s=0.3)
    bars = islands[0].compare(*islands[1:]).plot().figure.data[1].y
    assert list(bars) == near([m.simulate(years=40).data["Y"].iloc[40] for m in islands])
    prices = pm.inflation().compare(pm.inflation(e=3), pm.inflation(x=2)).plot().figure.data[1].y
    assert list(prices) == near([2, 5, 3])
