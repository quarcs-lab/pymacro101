"""The models of the long run and of the short run give the answers that you can find with a pencil."""

from dataclasses import replace

import pytest

import pymacro101 as pm
from pymacro101._live import Graph

MODELS = ("growth", "saving", "ideas", "jobs", "labor", "debt", "spending", "policy", "inflation", "shocks")
MODELS += ("accounts", "money", "loan", "budget", "cycle", "economy", "trade", "currency")


def end(model, letter, years, plan=None):
    return float(model.simulate(years=years, **(plan or {})).data[letter].iloc[-1])


def near(value, tol=0.006):
    return pytest.approx(value, abs=tol)


def test_growth():
    two = pm.growth(1, 3)
    assert end(two, "y2", 60) / end(two, "y1", 60) == near(3.24)
    assert "3.24 times" in two.plot().text


def test_saving():
    poor = pm.saving(k=1)
    assert (poor["y"], end(poor, "y", 10), end(poor, "y", 50)) == (near(2), near(3.14), near(3.95))
    assert pm.saving(s=0.3)["y*"] == near(4.9)
    eaten = {s: pm.saving(s=s)["c*"] for s in (0.2, 0.3, 1 / 3, 0.4, 0.5)}
    assert max(eaten, key=eaten.get) == 1 / 3 and eaten[1 / 3] == near(3.44)
    assert end(pm.saving(), "k", 60) == near(8)


def test_ideas():
    now, more = pm.ideas(), pm.ideas(share=0.1)
    assert more["y"] / now["y"] - 1 == near(-0.053, 0.0005)
    assert end(more, "y", 9) < end(now, "y", 9) and end(more, "y", 10) > end(now, "y", 10)
    assert end(more, "y", 900) / end(now, "y", 900) == near(1.19, 0.01)


def test_debt():
    assert end(pm.debt(), "debt", 900) == near(0.5)
    assert "goes to 50 percent of GDP" in pm.debt().plot().text
    assert "never rests" in pm.debt(i=0.05, g=0.03).plot().text


def test_jobs():
    assert pm.jobs()["u*"] == near(5) and pm.jobs()["search"] == near(5.26)
    slow = pm.jobs(s=0.005, f=0.095)
    assert slow["u*"] == near(5) and slow["search"] == near(10.53)


def test_labor():
    calm, free, stuck = pm.labor(), pm.labor(demand=170), pm.labor(demand=170, floor=6)
    assert (calm["w"], calm["L"]) == (near(6), near(80))
    assert (free["w"], free["L"], free["without a job"]) == (near(5), near(70), near(0))
    assert (stuck["w"], stuck["L"], stuck["without a job"]) == (near(6), near(50), near(30))


def test_spending_and_policy():
    assert pm.spending(R=3)["x"] == near(-2) and pm.spending(a=-1, share=0.5)["x"] == near(-2)
    assert pm.policy(a=-2)["x"] == near(-2)
    graph = pm.policy(a=-2, i=3).plot()
    assert "You closed the gap." in pm.policy().change(a=-2, i=3).plot().text and graph
    assert pm.policy(a=-10, i=0)["x"] == near(-2)
    assert min(next(s for s in graph._picture.sliders if s["letter"] == "i")["values"]) == 0


def test_inflation():
    assert "inflation ends at 4 percent" in pm.inflation(e=2).plot().text
    for x, years in ((-8, 1), (-2, 4)):
        assert "inflation ends at 2 percent" in pm.inflation(start=6, x=x, years=years).plot().text


@pytest.mark.parametrize(
    ("shock", "m", "π", "x"),
    [({"e": 3}, 0.5, 4, -2), ({"e": 3}, 2, 3, -4), ({"a": -3}, 0.5, 1, -2), ({"a": -3}, 2, 1.5, -1)],
)
def test_shocks(shock, m, π, x):
    hit = pm.shocks(m=m, **shock)
    assert (hit["π"], hit["x"]) == (near(π), near(x))
    text = hit.plot().text
    assert f"Year 1: inflation is {π} percent, and Islandia produces {-x} percent less than normal." in text
    if "e" in shock:
        assert "loses 6 percent of the output of one normal year" in text


def test_the_table_and_the_graph_tell_the_same_story():
    table = pm.shocks(e=3).simulate(years=5).data
    assert table["π"].tolist()[:2] == [2, 4] and table["π"].iloc[-1] < 2.6
    table = pm.inflation(start=6, x=-2, years=4).simulate(years=9).data
    assert table["π"].tolist() == [6, 5, 4, 3, 2, 2, 2, 2, 2, 2]


def test_a_shock_starts_from_a_calm_island():
    assert "loses" in pm.shocks(e=3).plot().text and "instead of 0" in pm.inflation(e=2).plot().text
    assert "Fuel becomes expensive" in pm.shocks().plot().text


TYPED = {
    "cycle": "g = 3, x = -2, years of x = 1, u* = 5, potential Y = 684\nY = potential Y × (1 + x / 100)\nu = u* - x / 2\nΔpotential Y = g / 100 × potential Y",
    "economy": "A = 2, s = 0.2, d = 0.1, k = 8, b = 2, m = 1/2, v = 1/2, target = 2, past π = 2, a = 0, e = 0\npotential y = A k^(1/3)\nx = a - b m (π - target)\nπ = past π + v x + e\ny = potential y × (1 + x / 100)\nΔk = s y - d k",
    "saving": "A = 2, s = 0.2, d = 0.1, k = 8 \n y = A k^(1/3) \n Δk = s y - d k",
    "ideas": "share = 0.05, z = 0.5, n = 0.02, L = 100, A = 125 \n ΔA = z × share × L \n ΔL = n L \n y = A^(1/3) (1 - share)",
    "debt": "debt = 0.6, deficit = 0.01, i = 0.03, g = 0.05 \n Δdebt = (i - g) × debt + deficit",
    "jobs": "s = 0.01, f = 0.19, u = 10 \n Δu = s (100 - u) - f u",
    "spending": "a = 0, b = 2, R = 2, r = 2 \n x = a - b (R - r)",
    "policy": "i = 4, π = 2, a = 0, b = 2, r = 2 \n R = i - π \n x = a - b (R - r)",
    "inflation": "past π = 2, v = 1/2, x = 0, e = 0 \n π = past π + v x + e",
    "shocks": "b = 2, m = 1/2, v = 1/2, target = 2, past π = 2, a = 0, e = 0 \n x = a - b m (π - target) \n π = past π + v x + e",
}


@pytest.mark.parametrize("name", TYPED)
def test_the_typed_model_and_the_short_command_agree(name):
    typed, short = getattr(pm.learn, name)(TYPED[name]), getattr(pm, name)()
    for letter in typed._letters():
        assert typed[letter] == pytest.approx(short[letter]), letter
    assert "✓" in repr(typed.check()) and "✗" not in repr(typed.check())
    a, b = typed.plot(), short.plot()
    assert a.title == b.title
    for mine, other in zip(a.figure.data, b.figure.data, strict=True):
        assert list(mine.y) == pytest.approx(list(other.y), rel=1e-6, abs=1e-6)


@pytest.mark.parametrize("name", TYPED)
def test_a_model_without_an_equation_shows_an_example(name):
    with pytest.raises(ValueError, match="no equation yet|needs an equation"):
        getattr(pm.learn, name)(TYPED[name].split("\n")[0])


def test_the_python_program_gives_the_numbers_of_the_graph():
    for model, letters in (
        (pm.shocks(a=2, years=4), {"pi": "π"}),
        (pm.inflation(start=6, x=-2, years=4), {"pi": "π"}),
        (pm.saving(k=1), {"y": "y"}),
        (pm.jobs(), {"u_star": "u*"}),
    ):
        space = {}
        exec(repr(model.python(years=6)), space)
        table = model.simulate(years=5).data
        for name, letter in letters.items():
            wanted = table[letter].iloc[-1] if letter in table else model[letter]
            assert space[name] == pytest.approx(wanted, abs=1e-6)


def test_the_words_of_the_short_command_also_work_later():
    assert pm.policy().change(inflation=5)["R"] == -1
    assert pm.shocks().change(a=2, years=4)["years of a"] == 4


def test_a_percent_is_not_a_share():
    with pytest.raises(ValueError, match="For 20 percent, write s=0.2"):
        pm.saving(s=20)
    with pytest.raises(ValueError, match="write i=0.03"):
        pm.debt(i=3)
    with pytest.raises(ValueError, match="write s=0.2"):
        pm.learn.saving(TYPED["saving"].replace("0.2", "20"))


def test_two_economies_beside_each_other():
    both = pm.saving(k=1).compare(pm.saving(s=0.3, name="Mainland"))
    assert both.plot().title == "Islandia and Mainland"
    assert "Mainland" in both.plot().text


def test_a_new_target_starts_in_year_1():
    table = pm.shocks(v=1, target=4, start=4).change(target=2).simulate(years=20).data
    assert table["π"].tolist()[:2] == [4, 3] and table["x"].sum() == near(-2)


# Points that could teach something wrong ---------------------------------------------------------


def test_check_uses_many_numbers():
    typed = pm.learn.production("A = 2, k = 1, y = A k^(1/2)")
    answer = typed.check()
    assert not answer.good and "is right here, but only for these numbers" in repr(answer)
    assert answer.plot().title.endswith("two equations")
    wrong = pm.learn.saving(TYPED["saving"].replace("k^(1/3)", "k^(1/2)")).check()
    assert repr(wrong).count("≠") == 1 and "✓ Δk" in repr(wrong)  # the second line is right
    other_way = pm.learn.saving(TYPED["saving"].replace("s y - d k", "-(d k - s y)"))
    assert other_way.check().good


def test_a_prediction_says_when():
    more = pm.saving()
    assert more.predict(s=0.3, y=6).text == (
        "You predicted y = 6 at rest. The model finds y = 4.9 at rest. This year, y is 4."
    )
    assert "after 20 years" in more.predict(s=0.3, y=4.7, after=20).text
    assert "Your prediction is right: y goes up from 4 to 4.9 at rest." in more.predict(s=0.3, y="up").text
    assert "stays at 4 this year" in more.predict(s=0.3, y="same", after=0).text
    assert "gap = 3.24 after 60 years" in pm.growth(1, 3).predict(years=60, gap=2).text
    assert "after 30 years" in pm.growth(1, 3).predict(years=30, gap=2).text
    assert "in year 1" in pm.shocks().predict(e=3, π=5).text
    assert "50 percent" not in pm.debt().predict(i=0.06, debt="down").text
    with pytest.raises(ValueError, match="does not come to rest"):
        pm.growth(1, 3).predict(y1=200, after="rest")
    with pytest.raises(ValueError, match="no time"):
        pm.production(A=2, k=8).predict(k=64, y=8, after=3)


def test_a_direction_is_a_prediction():
    one = pm.production(A=2, k=8)
    assert one.predict(k=64, y="up").text.startswith("Your prediction is right: y goes up from 4 to 8.")
    assert one.predict("k = 64", "y goes down").text.startswith("You said that y goes down. In the model, y goes up")
    assert pm.spending().predict(R=3, x="down").text.startswith("Your prediction is right: x goes down from 0 to −2.")
    assert pm.jobs().predict(s=0.005, f=0.095, u="same").text.startswith("Your prediction is right: u stays at 5")
    with pytest.raises(ValueError, match='"up", "down", and "same"'):
        one.predict(k=64, y="big")


def test_a_prediction_follows_the_sliders():
    graph = pm.production(A=2, k=8).predict(k=64, y=8)
    graph._state.now = graph._state.now | {"k": 27}
    assert "The model finds y = 6." in graph.text


def test_the_interest_rate_stops_at_zero():
    for call in (
        lambda: pm.policy(i=-1),
        lambda: pm.policy().change(i=-1),
        lambda: pm.learn.policy(TYPED["policy"].replace("i = 4", "i = -1")),
    ):
        with pytest.raises(ValueError, match="keep cash"):
            call()
    assert "cannot help more" in pm.policy(a=-10, i=0).plot().text
    slider = next(s for s in pm.policy().plot()._picture.sliders if s["letter"] == "i")
    assert slider["least"] == 0 and min(slider["values"]) == 0


def test_a_risk_premium_makes_the_work_of_the_central_bank_harder():
    assert pm.policy(a=-2, premium=3, i=0)["x"] == near(0) and pm.policy(a=-2, premium=5, i=0)["x"] == near(-4)


def test_every_opening_asks_a_question():
    for name in MODELS:
        model = getattr(pm, name)()
        for graph in model.graphs:
            if (name, graph) != ("spending", "rounds"):
                assert "?" in model.plot(graph).text or "find" in model.plot(graph).text, (name, graph)
    four = pm.production(A=2, k=8).simulate(k=[1, 8, 27, 64]).plot()
    assert four.text == "k = 1, 8, 27, and 64 give y = 2, 4, 6, and 8. What do you notice?"
    assert ["2", "4", "6", "8"] in [list(t.text) for t in four.figure.data if t.text is not None]


def test_a_slider_waits_for_its_shock():
    waits = {s["letter"]: s.get("needs") for s in pm.shocks().plot()._picture.sliders}
    assert waits["years of a"] == "a" and waits["m"] is None


def test_small_signs():
    assert "γ = 1/3" in repr(pm.ideas()._text()) and "1/3" in repr(pm.ideas().python())
    assert pm.learn.model("A = 2, k = 8 \n y = A ∛k")["y"] == 4
    with pytest.raises(ValueError, match="Write 2.5"):
        pm.learn.model("A = 2,5 \n y = 2 A")
    assert all(pm.growth().solve().data.meaning)


def moved(graph, letter: str, value: float):
    """The same graph after a student moves one slider."""
    state = replace(graph._state, now=graph._state.now | {letter: value})
    return Graph(graph._engine, graph._before, state, graph._picture)


@pytest.mark.parametrize("name", MODELS)
def test_every_slider_changes_the_picture(name):
    graph = getattr(pm, name)().plot()
    # with a shock in the economy, no slider is without an effect
    for i in ("e", "x", "a"):
        if name != "trade" and any(s["letter"] == i for s in graph._picture.sliders):
            graph = moved(graph, i, 2)
    if name == "policy":
        graph = moved(graph, "i", 6)
    if name == "spending":
        graph = moved(graph, "R", 4)
    if name == "currency":  # with an open border and a fixed currency, the island has no rate of its own
        graph = moved(moved(graph, "own i", 3), "fixed", 0)
    for slider in graph._picture.sliders:
        letter, now = slider["letter"], graph._state.now[slider["letter"]]
        for value in (slider["values"][0], slider["values"][-1]):
            if value != now:
                assert drawn(moved(graph, letter, value)) != drawn(graph), (name, letter, value)


def drawn(graph) -> str:
    return graph.figure.to_json()


def test_islands_that_start_with_another_income():
    start = pm.growth(1, 3, start=50)
    assert start["y2"] == 50 and start.simulate(years=60).data["gap"].iloc[-1] == near(1.62, 0.01)
    assert "has only 10.2 percent" in moved(pm.growth().plot(), "first", 7).text


def test_the_reward_comes_only_after_the_work():
    graph = pm.policy().plot()
    assert "You closed the gap" not in graph.text + moved(graph, "b", 4).text
    assert "You closed the gap" in moved(moved(graph, "a", -2), "i", 3).text
    assert "The curve turns" in moved(graph, "b", 4).text


def test_a_slider_without_a_shock_says_what_to_do():
    assert "Move e first" in moved(pm.shocks().plot(), "m", 2).text
    assert "Without a shock e or a gap x" in moved(pm.inflation().plot(), "v", 1).text
    assert "Move e first" not in moved(pm.shocks(e=3).plot(), "m", 2).text


def test_the_lost_output_does_not_depend_on_the_central_bank():
    for m in (0.5, 1, 2):
        assert "loses 6 percent of the output of one normal year" in pm.shocks(m=m).change(e=3).plot().text


def test_years_are_whole_numbers():
    for graph, letter in ((pm.shocks(a=2).plot(), "years of a"), (pm.inflation(x=-2).plot(), "years of x")):
        slider = next(s for s in graph._picture.sliders if s["letter"] == letter)
        assert slider["whole"] and all(v == int(v) for v in slider["values"])


def test_an_arrow_without_a_length_is_hidden():
    arrows = [t for t in moved(pm.spending().plot(), "b", 4).figure.data if t.marker.symbol == "arrow"]
    assert arrows and not any(t.visible for t in arrows)


def test_accounts_count_what_the_island_makes():
    island = pm.accounts()
    assert island._numbers == pm.accounts(C=240, I=80, G=72, exports=80, imports=72)._numbers
    machine = island.change(I=90, imports=82)
    assert island["Y"] == machine["Y"] == 400 and "GDP stays at 400" in machine.plot().text
    assert island.change(C=250)["Y"] == 410
    twice = island.change(P=2)
    assert (twice["nominal GDP"], twice["Y"]) == (800, 400)
    assert "only the prices change" in twice.plot("prices").text


def test_money_and_prices():
    island = pm.money(money=10, output=3)
    assert island["P"] == 2 and island["π"] == near(6.796, 0.001)
    path = island.simulate(years=1).data["P"]
    assert path[1] / path[0] == near(1.06796, 0.00001)
    assert "prices stand still" in pm.money().change(money=3).plot().text
    typed = pm.learn.money("M = 100, V = 4, Y = 200, P = ?\nM V = P Y\nmoney growth = 10, output growth = 3")
    assert typed["P"] == near(2) and typed.check().good
    assert (
        not pm.learn.money("M = 100, V = 4, Y = 200, P = ?\nM V = P Y^2\nmoney growth = 10, output growth = 3")
        .check()
        .good
    )


def test_the_cycle():
    year = pm.cycle(x=-2, start=100, g=2)
    assert (year["Y"], year["u"]) == (98, 6)
    table = pm.cycle(x=-4, years=3, g=2, start=100).simulate(years=5).data
    assert list(table["u"]) == [5, 7, 7, 7, 5, 5] and table["potential Y"][5] == near(110.41, 0.01)
    assert "Output grows in year 1, and the year is still bad." in pm.cycle(x=0).change(x=-2).plot().text
    assert "it is only a little below its trend" in pm.cycle().change(x=-1).plot().text
    assert "Output falls in year 1, and this is a bad year." in pm.cycle().change(x=-4).plot().text
    assert "this is a good year" in pm.cycle().change(x=2).plot().text
    assert "recession" not in "".join(pm.cycle().change(x=x).plot().text for x in range(-10, 7))


def test_a_bad_year_in_which_output_rises():
    """The numbers of the island in the notebook about good and bad years."""
    d = pm.cycle().simulate(years=5).data
    assert [round(v, 1) for v in d["Y"]] == [684, 690.4, 725.7, 747.4, 769.8, 792.9]
    assert [round(v, 1) for v in d["potential Y"][:2]] == [684, 704.5] and list(d["u"]) == [5, 6, 5, 5, 5, 5]
    assert round(pm.cycle(x=-4).simulate(years=1).data["Y"][1], 1) == 676.3
    assert pm.cycle().simulate(years=3).data.equals(pm.cycle(x=-2, years=1, g=3, start=684).simulate(years=3).data)
    text = pm.cycle().plot().text
    assert "2 percent less than normal" in text and "still higher than in year 0" in text


def test_a_slump_with_a_gap_for_each_year():
    slump = pm.cycle(x=[-2, -4, -2])
    d = slump.simulate(years=5).data
    assert [round(v) for v in d["Y"]] == [684, 690, 697, 732, 770, 793] and list(d["u"]) == [5, 6, 7, 6, 5, 5]
    text = slump.plot().text
    assert text.startswith("Output is clearly below its trend in 3 years, and it falls in no year.")
    assert "cost 8 percent of the output of one year, or 58 units" in text
    deep = slump.change(x1=-6, x2=0, x3=-2).plot().text
    assert "in 2 years, and it falls in 1 year." in deep and "8 percent" in deep
    assert "below its trend in no year, and it falls in no year. Nothing is lost." in pm.cycle(x=[0, 0]).plot().text
    lines = "potential Y = 684, g = 3, x1 = -2, x2 = -4, x3 = -2, u* = 5 \n Y = potential Y × (1 + x / 100) \n u = u* - x / 2 \n Δpotential Y = g / 100 × potential Y"  # fmt: skip
    typed = pm.learn.cycle(lines)
    assert typed.check().good and typed.plot().text == text
    for wrong in ([-2], [1] * 9):
        with pytest.raises(ValueError):
            pm.cycle(x=wrong)
    with pytest.raises(ValueError, match="x2"):
        slump.change(x=-3)


def test_the_typed_gap_without_years():
    gap = pm.learn.cycle("Y = 690.4, potential Y = 704.5 \n x = 100 × (Y − potential Y) / potential Y \n u = 5 - x / 2")
    now = gap.change(Y=676.3)
    assert (round(now["x"]), round(now["u"])) == (-4, 7)
    assert now.plot() is not None  # once, this graph stopped with an error of the computer


def test_the_map_of_the_short_run():
    d = pm.cycle().plot("map")
    now = {i: d._state.now[i] for i in "iae"}
    assert now == {"i": 4, "a": 0, "e": 0}
    state = type(d._state)(**{**d._state.__dict__, "now": d._state.now | {"i": 5}})
    text = type(d)(d._engine, d._before, state, d._picture).text
    assert "This is a bad year." in text and "Inflation is below 2 percent" in text


def test_a_typed_model_without_a_name_has_a_short_title():
    lines = "Y = 690.4 \n potential Y = 704.5 \n x = 100 × (Y − potential Y) / potential Y  # output gap"
    assert pm.learn.model(lines).plot(x="Y", y="x").title == "Output gap"
    assert pm.learn.model(lines, name="Islandia").plot(x="Y", y="x").title == "Output gap in Islandia"


def test_trade_helps_both():
    two = pm.trade()
    assert (two["price here"], two["price there"]) == (4, 2)
    world = two.change(n=2, m=1)
    assert (world["extra apples"], world["extra computers"]) == (2, 1)
    assert "2 more apples and 1 more computer." in world.plot("workers").text
    graph = two.plot()
    for p, words in ((2.5, "both have more"), (3.9, "both have more"), (4.5, "wants to make apples"), (1.5, "wants to make computers")):  # fmt: skip
        assert words in moved(graph, "p", p).text
    assert "trade brings nothing" in moved(graph, "c", 2).text


def test_a_country_can_choose_two_of_three():
    island = pm.currency().change(foreign=5)
    assert (island["i"], island["x"], island["E"]) == (5, -3, 100)
    flexible = pm.currency(fixed=False).change(foreign=5)
    assert (flexible["i"], flexible["x"], flexible["E"]) == (4, 0, 95)
    closed = pm.currency(free=False).change(foreign=5)
    assert (closed["i"], closed["x"], closed["E"]) == (4, 0, 100)
    assert pm.currency(prices=4)["normal E"] == 50
    assert "a flexible currency" in pm.currency().change(fixed=False).plot().text
    with pytest.raises(ValueError, match="True or False"):
        pm.currency(fixed=2)


def test_the_whole_economy_joins_two_models():
    shock = pm.economy(e=3).simulate(years=10).data
    alone = pm.shocks(e=3).simulate(years=10).data
    assert list(shock["x"]) == pytest.approx(list(alone["x"])) and list(shock["π"]) == pytest.approx(list(alone["π"]))
    saver = pm.economy().change(s=0.3)
    assert end(saver, "y", 400) == near(4.9, 0.01) == pm.saving(s=0.3)["y*"]
    assert "The shock passes" in pm.economy().change(e=3).plot().text
    assert "This change stays" in saver.plot().text


def test_a_change_is_told_with_its_meaning():
    assert "produces 2 percent less than normal" in repr(pm.policy().change(a=-2))
    assert "at rest rises from 4 to 4.9" in repr(pm.saving().change(s=0.3))
    with pytest.raises(ValueError, match="after=20"):
        pm.saving().predict(s=0.3, y=6, year=20)


def test_a_graph_asks_for_a_missing_line():
    typed = pm.learn.accounts(
        "C = 60, I = 20, G = 18, exports = 20, imports = 18\nNX = exports - imports\nY = C + I + G + NX"
    )
    assert typed.check().good and typed.plot().figure
    with pytest.raises(ValueError, match="nominal GDP = P"):
        typed.plot("prices")


def test_a_curve_without_an_end_keeps_its_picture():
    for graph in (pm.currency().plot("prices"), pm.currency().predict("prices = 4", "normal E = 200")):
        assert graph.figure.layout.yaxis.range[1] < 400


def test_two_equal_islands_and_their_names():
    graph = pm.growth(1, 1).plot()
    assert "both islands have the same income" in graph.text and "?" in graph.text
    names = {a.text: a.yshift for a in graph.figure.layout.annotations}
    assert names == {"first": -9, "second": 9}  # the names of two equal lines do not cover each other
    moved = pm.growth(1, 1).change(second=3).plot()
    assert "3.24 times the income of the first one" in moved.text
    assert {a.yshift for a in moved.figure.layout.annotations} == {0}
    named = pm.growth(1, 3, names=["Islandia", "Mainland"])
    assert "Mainland has 3.24 times the income of Islandia" in named.plot().text
    assert named.plot().title == "Islandia and Mainland, two growth rates"
    assert "growth of Mainland, percent a year" in repr(named)
    assert "the lines cross" in pm.growth(2, 1, start=120).plot().text
    for wrong in (["Islandia"], "Islandia", ["a", "a"], [1, 2]):
        with pytest.raises(ValueError, match="two different names"):
            pm.growth(1, 3, names=wrong)


@pytest.mark.parametrize("years", [0, -3, 2.5, "ten", None])
def test_a_graph_needs_a_whole_number_of_years(years):
    with pytest.raises(ValueError, match="whole number from 1 to 2,000"):
        pm.growth(1, 3, years=years)


def test_a_mistyped_command_gets_a_short_answer():
    for call, hint in [
        (lambda: pm.growht, "The library has no 'growht'. Did you mean 'growth'?"),
        (lambda: pm.growth(1, 3).plott(), "This model has no 'plott'. Did you mean 'plot'?"),
        (lambda: pm.growth(1, 3).simulate(years=3).plott(), "This result has no 'plott'. Did you mean 'plot'?"),
    ]:
        with pytest.raises(AttributeError) as told:
            call()
        assert str(told.value) == hint
    with pytest.raises(AttributeError, match="It has: accounts"):
        pm.xyz  # noqa: B018
    with pytest.raises(AttributeError, match="Its commands are .plot"):
        pm.growth(1, 3).xyz  # noqa: B018


def test_a_wrong_prediction_stays_in_the_picture():
    graph = pm.growth(2, 4).predict(gap=5)
    assert graph.figure.layout.yaxis.range[1] > 5 * 328
    table = pm.growth(1, 3, names=["Islandia", "Mainland"]).table("y1", "y2", years=5)
    assert "in year 0" not in table._repr_html_() and "income of Mainland" in table._repr_html_()
