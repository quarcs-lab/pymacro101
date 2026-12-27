"""Fish and shoes, winners and losers, and the trade balance."""

import json

import nbformat
import pandas as pd
import pytest
from test_models import moved

import pymacro101 as pm


def test_trade_helps_both():
    two = pm.trade()
    assert (two["price here"], two["price there"]) == (4, 2)
    world = two.change(n=6, m=1)
    assert (world["extra fish"], world["extra shoes"]) == (8, 2)
    assert "8 more baskets of fish and 2 more pairs of shoes." in world.plot("workers").text
    good = [n for n in range(13) if min(pm.trade(n=n, m=1)[i] for i in ("extra fish", "extra shoes")) > 0]
    assert good == [5, 6, 7]
    graph = two.plot()
    assert "nobody trades yet" in graph.text and "catches more fish and makes more shoes" in graph.text
    for p, words in ((2.5, "both can have more"), (3.9, "both can have more"), (4.5, "nobody wants to fish"), (1.5, "nobody wants to make shoes"), (4, "Islandia wins nothing")):  # fmt: skip
        assert words in moved(graph, "p", p).text
    assert "Mainland wins nothing" in moved(pm.trade(p=3).plot(), "p", 2).text
    assert "trade brings nothing" in moved(graph, "shoes", 2).text


def test_the_roles_can_change():
    two = pm.trade(p=3, fish=16, shoes=8, foreign_fish=4, foreign_shoes=1)
    assert "Islandia sells shoes, Mainland sells fish" in moved(two.plot(), "p", 2.5).text
    assert "a worker of Islandia earns 6 times as much as a worker of Mainland" in two.plot("limits").text
    with pytest.raises(ValueError, match="sells fish and buys shoes"):
        two.plot("winners")


def test_how_much_each_country_wins():
    text = pm.trade(p=3).plot("limits").text
    assert "up to 33.3 percent more shoes" in text and "up to 50 percent more fish" in text and "6 times" in text
    assert "no reason to trade" in pm.trade().plot("limits").text


def test_winners_losers_and_a_tariff():
    graph = pm.trade(p=3).plot("winners")
    text = moved(graph, "n", 3).text
    assert "the winners win 4 baskets and the losers lose 1 basket" in text and "8 fish now" in text
    half = moved(moved(graph, "n", 3), "tariff", 0.5).text
    assert "win 2 baskets" in half and "lose 0.5 baskets" in half and "The government receives 0.5 baskets" in half
    assert "the ships stay away" in moved(graph, "tariff", 1).text
    assert "do not trade" in pm.trade().plot("winners").text


def test_a_typed_worker():
    text = "fish = 4, shoes = 1 \n price of shoes = fish / shoes"
    worker = pm.learn.trade(text)
    assert worker["price of shoes"] == pm.trade()["price here"] == 4
    assert worker.check().good and not pm.learn.trade(text.replace("/", "×")).check().good
    assert "prediction is right" in worker.predict(fish=16, shoes=8, price_of_shoes=2).text
    rich = pm.learn.trade(text + " \n world price = 3").change(world_price=5)
    assert "makes shoes and buys fish" in rich.plot().text
    both = pm.learn.trade("fish = 4, shoes = 1, foreign fish = 16, foreign shoes = 8, p = 3 \n price here = fish / shoes \n price there = foreign fish / foreign shoes")  # fmt: skip
    assert both.check().good and "Islandia" in both.plot().title and both.plot("limits").text


def test_a_fleet_or_a_feast():
    island = pm.learn.balance("Y = 700, C = 420, G = 126, I = 140 \n S = Y - C - G \n NX = S - I")
    assert island.check().good and (island.S, island.NX) == (154, 14)
    for new in ({"I": 175}, {"C": 455}):
        assert island.change(**new).NX == pm.balance().change(**new).NX == -21
    assert "35 units more of new tools" in pm.balance().change(I=175).plot().text
    assert "It saves 35 units less" in pm.balance().change(C=455).plot().text
    assert "prediction is right" in island.predict(I=175, NX=-21).text
    with pytest.raises(ValueError, match="S = Y − C − G"):
        pm.learn.balance("Y = 700, C = 420, G = 126, I = 140 \n S = Y - C \n NX = S - I").plot("uses")


def test_where_the_savings_go():
    graph = pm.balance().plot("uses")
    assert "Families save 161 units. The government uses 7 units more than its taxes." in graph.text
    lower = moved(graph, "T", 100).text  # families keep what the government loses, so other countries see nothing
    assert "Families save 180 units" in lower and "What is left, 14 units, goes to other countries." in lower


def test_a_tariff_can_leave_the_deficit():
    graph = moved(pm.balance(I=175).plot("tariff"), "cut", 21)
    assert "stays at −21" in graph.text
    bars = graph.figure.data[1]
    assert list(bars.y) == pytest.approx([119, 140, -21])
    assert "is 0 instead of −21" in moved(graph, "C", 399).text


def test_a_loan_is_paid_with_goods():
    graph = pm.balance(I=175).plot("loan")
    path = list(graph.figure.data[2].y)
    assert path[:4] == pytest.approx([-21, -7.84, 5.8464, 20.080256])
    assert "The loan is gone in year 2. Until then, 28 units more goods left" in graph.text
    assert "it owes 91.1 units" in moved(graph, "later", -5).text
    typed = pm.learn.model("assets = -21 \n return = 0.04 \n NX = 14 \n Δassets = return assets + NX")
    assert typed.simulate(years=3).data.assets.tolist() == pytest.approx(path[:4])


def test_a_comment_reads_well_inside_a_sentence():
    loan = pm.learn.model("debt = 5   # what we owe \n Δdebt = 2")
    assert "Does what we owe keep changing" in loan.simulate(years=3).plot("debt").text


def test_the_table_of_trade():
    d = pm.data("trade")
    assert (d.saving - (d.investment + d.exports - d.imports)).abs().max() < 0.011
    norway = d[d.country == "Norway"].set_index("year")
    assert norway.index.min() == 1970 and len(norway) == norway.index.nunique() == 55
    assert norway.loc[1977, ["investment", "saving"]].tolist() == [38.11, 28.86]


def test_real_countries():
    two = pm.trade(country="kenya", other="Bolivia")
    assert "Kenya sold 16.7 percent" in two.plot().text and "Bolivia" in two.plot().title
    assert two.data.loc["2023", "NX"] == -7.5
    norway = pm.balance(country="Norway")
    assert "NX = S − I = 15.4" in norway.plot().text and norway.data.index[0] == "1970"
    assert pm.balance(country="Kenya").data.index[0] == "1980"
    for graph in (pm.trade(country="Kenya").plot("world"), pm.balance(country="Kenya").plot("world")):
        assert "79 of 143 countries" in graph.text
    for wrong in (lambda: pm.trade(country="Kenya", p=3), lambda: pm.balance(other="Kenya"), lambda: norway.change(I=3)):  # fmt: skip
        with pytest.raises(ValueError):
            wrong()


def test_a_country_outside_the_picture_makes_it_larger():
    for name, large in (("Kenya", False), ("Singapore", True)):
        graph = pm.trade().plot("world", country=name)
        assert (graph.figure.layout.yaxis.range[1] > 180) == large
        assert "Outside the picture: Hong Kong, Ireland, Luxembourg, Malta and Singapore." in graph.text


def test_the_numbers_of_the_lesson():
    """The notebook "What can a small island sell?" names these results."""
    d = pm.data("trade").set_index(["country", "year"])
    nx = d.exports - d.imports
    assert round(d.exports["Ireland", 2023]) == 138 and d.imports["Ireland", 2023] > 100
    assert round(nx["Philippines", 2023]) == -14
    assert (d.investment["South Korea", 1980], d.saving["South Korea", 1980]) == pytest.approx((34.5, 25.7), abs=0.05)
    assert (nx["South Korea"].loc[1998:] < 0).sum() <= 2
    assert (d.investment["Thailand", 1996], d.investment["Thailand", 1998]) == pytest.approx((42.5, 20.1), abs=0.05)
    assert nx["Thailand", 1996] < 0 < nx["Thailand", 1998]
    assert round(d.investment["China", 2023]) == 41 < d.saving["China", 2023]
    assert d.saving["United States", 2023] < d.investment["United States", 2023] < 0.55 * d.investment["China", 2023]
    year = pd.DataFrame({"NX": nx, "S": d.saving, "I": d.investment}).xs(2023, level="year")
    middle = year.dropna().groupby(year.NX > 0)[["S", "I"]].median()
    assert abs(middle.I[True] - middle.I[False]) < 1 and middle.S[True] - middle.S[False] > 15
    assert pm.trade(foreign_fish=32)["price there"] == pm.trade()["price here"]
    with open("notebooks/what-can-an-island-sell.ipynb", encoding="utf-8") as file:
        assert "apples" not in json.dumps(nbformat.read(file, 4))
