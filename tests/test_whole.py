"""The whole island of Chapter 16: one path, one gap, a crisis of banks, players, plans, and real countries."""

import re

import numpy as np
import pytest

import pymacro101 as pm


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
    assert "2,282.75 units and not 2,283.35" in text and "0.43 percent lower" in text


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
    assert "62 of the 114 countries" in text and "6.1 percent below" in text


def test_a_real_country_beside_the_island():
    graph = pm.economy(country="United States", since=2009, a=-2, premium=4, years=3, trust=True).plot()
    assert "−2.9, −2, and −2.2 percent" in graph.text and "−0.4, 1.6, and 3.2 percent" in graph.text
    assert "no shock yet" in pm.economy(country="Kenya", since=2008).plot().text
    with pytest.raises(ValueError):
        pm.economy(country="Atlantis")
