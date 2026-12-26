"""What a coin is worth, what a fixed one costs, and the money of real countries."""

import math

import pytest

import pymacro101 as pm


def moved(graph, **values):
    year = values.pop("year", graph._state.year)
    now = graph._state.now | {i.replace("_", " "): float(v) for i, v in values.items()}
    state = type(graph._state)(**{**graph._state.__dict__, "now": now, "year": year})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def bars(graph, part: int = -1) -> list[float]:
    return [float(v) for v in [t for t in graph.figure.data if t.type == "bar"][part].y]


@pytest.mark.parametrize("foreign", [2, 4, 5, 7])
@pytest.mark.parametrize("a", [-2, 0, 1])
def test_the_two_ways_of_the_interest_rate(foreign, a):
    """x = a − 2 (R − 2) − 1 (R − foreign R), worked out by hand for each choice."""
    abroad = foreign - 2
    fixed = pm.currency(foreign=foreign, a=a)
    assert fixed["R"] == abroad and fixed["x"] == pytest.approx(a - 2 * (abroad - 2))
    flexible = pm.currency(foreign=foreign, a=a, fixed=False)
    assert flexible["R"] == 2 and flexible["x"] == pytest.approx(a + (abroad - 2))
    assert flexible["E"] == pytest.approx(100 - 5 * (abroad - 2))
    closed = pm.currency(foreign=foreign, a=a, free=False)  # the island of pm.spending and pm.policy
    assert closed["x"] == pytest.approx(pm.spending(a=a, R=2)["x"]) and closed["E"] == 100


def test_with_a_calm_neighbor_trade_makes_the_line_flatter():
    for own in (3, 4, 6):
        assert pm.currency(own=own, fixed=False)["x"] == pytest.approx(pm.spending(b=3, R=own - 2)["x"])


def test_the_rate_that_brings_normal_output():
    text = pm.currency(fixed=False).change(foreign=5).plot().text
    assert "With own i = 4.33, its output would be normal." in text
    assert pm.currency(fixed=False, own=4 + 1 / 3).change(foreign=5)["x"] == pytest.approx(0, abs=1e-9)
    assert "cannot use its interest rate to help" in pm.currency().change(a=-2).plot().text
    assert "No interest rate above zero" in pm.currency(fixed=False).change(a=-13).plot().text


def test_a_rounded_rate_is_close_enough():
    island = pm.learn.spending("r = 2, abroad = 3, R = 2 \n x = -2 (R - r) - 1 (R - abroad)")
    assert "produces almost exactly its normal output" in island.change(R=2.33).plot().text
    found = pm.learn.spending("r = 2, abroad = 3, R = ? \n x = -2 (R - r) - 1 (R - abroad) \n x = 0")
    assert abs(found.R - 7 / 3) < 1e-9


def test_the_same_news_on_two_islands():
    graph = moved(pm.currency().plot("choice"), foreign_R=3)
    assert bars(graph, 1) == [0, 0, 1, 1] and bars(graph, 3) == [0, -2, 0, -2]
    home = moved(pm.currency().plot("choice"), a=-2, aim=1)
    assert "1.33 percent" in home.text and bars(home, 1)[-1] == 0 and bars(home, 3)[-1] == -2


def test_a_coin_jumps_and_climbs_back():
    graph = pm.currency().plot("jump")
    assert "95.33 notes" in graph.text and "104 coins after one year at home, and 104 with notes" in graph.text
    line = next(t for t in graph.figure.data if t.hovertemplate and t.hovertemplate.startswith("year"))
    assert line.y[0] == pytest.approx(100 * (1.04 / 1.05) ** 5) and line.y[-1] == pytest.approx(100)
    assert "rises at once" in moved(graph, own_i=7).text
    assert "stays at 100" in moved(graph, own_i=5).text and "stays at 100" in moved(graph, years=0).text


def test_haircuts_are_cheap_where_workers_have_few_tools():
    graph = pm.currency().plot("haircut")
    assert "costs 3 and 8 baskets" in graph.text and "38 percent" in graph.text
    assert "costs 4 and 8 baskets" in moved(graph, fish=8).text
    assert "the same on both sides" in moved(graph, fish=24).text


def test_a_full_box_can_be_empty_soon():
    graph = pm.currency().plot("box")
    assert "empty in year 9" in graph.text and "up to 48 units" in graph.text
    real, box, year = 1.0, 14.0, 0
    while box > 0:
        real, box, year = real * 1.05, box + 14 - 70 * (real - 1), year + 1
    assert year == 9
    assert "can keep its promise" in moved(graph, speed=0).text
    for now in ({}, {"speed": 0.1}, {"calm": -10}, {"box": 0}):
        assert (
            min(
                v
                for t in moved(graph, **now).figure.data
                if t.type == "scatter" and t.mode == "lines+markers"
                for v in t.y
            )
            >= 0
        )


def test_a_box_below_zero_is_told():
    box = pm.learn.model("box = 10  # notes in a box, in units \n lost = 3 \n Δbox = -lost").simulate(years=9)
    text = box.plot("box").text
    assert "In year 4, notes in a box fall below zero." in text and "Do notes in a box keep changing" in text
    calm = pm.learn.model("box = 10  # notes in a box \n more = 3 \n Δbox = more").simulate(years=9)
    assert "below zero" not in calm.plot("box").text


def test_debt_in_the_money_of_others():
    graph = pm.currency().plot("debt")
    assert "from 50 percent to 60 percent" in moved(graph, E=50).text
    assert "to 100 percent" in (text := moved(graph, E=50, part=1).text) and "passed the tipping point" in text
    assert "stays at 50 percent" in moved(graph, E=50, part=0).text


def test_three_goals_and_only_two():
    graph = pm.currency().plot("goals")
    for fixed, free, lit in ((1, 1, 1), (0, 1, 1), (1, 0, 1), (0, 0, 0)):
        now = moved(graph, fixed=fixed, free=free)
        assert sum(t.visible is not False and t.line.width == 8 for t in now.figure.data) == lit
        assert ("gives up" in now.text) and now.text.count("gives up") == 1


def test_the_bill_after_the_good_years():
    graph = pm.currency().plot("bill")
    same = pm.shocks(a=1, b=3, years=3).simulate(years=6).data
    assert same["x"].iloc[1] == pytest.approx(0.5714, abs=1e-3) and same["x"].iloc[4] < 0
    assert "0.571 percent more than normal" in graph.text and "High interest rates abroad" in graph.title


def test_a_real_currency():
    table = pm.data("currency")
    japan = table[table.country == "Japan"].set_index("year")
    assert table[table.country == "United States"].price_level.eq(1).all()
    assert round(100 * japan.price_level[1995]) == 186 and round(100 * japan.price_level[2023]) == 69
    graph = pm.currency(country="Japan").plot()
    value = 100 * japan.dollar_price[2000] / japan.dollar_price[2023]
    assert graph.figure.data[0].y[-1] == pytest.approx(value, rel=1e-4) and round(value) == 77
    assert "higher line is a stronger currency" in graph._picture.source
    two = pm.currency(country="Mexico", other="Argentina", since=1994).plot()
    assert "Mexico" in two.title and "Argentina" in two.title
    early = moved(two, year=0)  # the year of the point is never before the first year of the picture
    assert "This year is 100." in early.text


def test_every_real_currency_has_a_picture():
    graph = pm.currency(country="Japan").plot()
    for place in graph._picture.places["list"]:
        for since in (1970, 2000, 2022):
            now = moved(graph, me=place["numbers"]["me"], since=since)
            low, high = now.figure.layout.yaxis.range
            assert math.isfinite(low) and math.isfinite(high) and low < high, (place["name"], since)


def test_real_currencies_explain_their_limits():
    with pytest.raises(ValueError, match="another country than the United States"):
        pm.currency(country="USA")
    with pytest.raises(ValueError, match="since="):
        pm.currency(country="Japan", since=1900)
    with pytest.raises(ValueError, match="has its own numbers"):
        pm.currency(country="Japan", a=2)
    with pytest.raises(ValueError, match="real numbers of the past"):
        pm.currency(country="Japan").change(a=2)
    with pytest.raises(ValueError, match="no data"):
        pm.currency(country="Venezuela")


def test_the_cloud_says_what_is_weaker():
    graph = pm.currency().plot("world", country="Kenya")
    assert "A higher point is a weaker currency" in graph._picture.source
    assert "Outside the picture: Angola." in moved(graph, year=30).text


def test_a_typed_coin():
    coin = pm.learn.currency("P = 2, foreign P = 200 \n E × P = foreign P \n E = ?")
    assert coin.E == 100 and coin.change(P=2.5).E == 80 and coin.check().good
    rates = """
        r = 2, foreign R = 2, own R = 2, fixed = 0
        R = own R + fixed × (foreign R - own R)
        E = 100 (1 + 5 (R - foreign R) / 100)
        x = -2 (R - r) - 1 (R - foreign R)
    """
    island = pm.learn.currency(rates).change(foreign_R=3)
    assert island.x == 1 and island.E == 95 and island.change(fixed=1).x == -2
    assert "its coin loses 5 percent of its value" in island.plot().text
