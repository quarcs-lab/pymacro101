"""Interest rates and spending: projects, rounds, the parts of output, saving, several years, and real countries."""

import statistics

import pytest

import pymacro101 as pm


def near(value: float, gap: float = 1e-9):
    return pytest.approx(value, abs=gap)


def move(graph, **values):
    """The same graph after a student moves its sliders."""
    year = values.pop("year", graph._state.year)
    state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | values, "year": year})
    return type(graph)(graph._engine, graph._before, state, graph._picture)


def test_the_letters_a_and_b_count_all_rounds():
    # a shock of -2 makes a gap of -2 in every model
    assert pm.spending(a=-2)["x"] == pm.policy(a=-2)["x"] == near(-2)
    assert pm.spending(R=3)["x"] == near(-2) and pm.spending(R=5)["x"] == near(-6) and pm.spending(a=-2, R=1)["x"] == 0
    for wrong in ({"a": -1, "share": 0.5}, {"R": 3, "share": 0.5}, {"b": 1, "first": -1}):
        with pytest.raises(ValueError, match="already count all rounds"):
            pm.spending(**wrong)


@pytest.mark.parametrize(("share", "multiplier"), [(0, 1), (0.5, 2), (0.8, 5), (0.9, 10)])
def test_rounds(share, multiplier):
    rounds = pm.spending(first=-1, share=share)
    assert rounds["multiplier"] == near(multiplier) and rounds["x"] == near(-multiplier)
    bars = rounds.plot().figure.data[0]
    assert list(bars.y[:3]) == near([-1, -share, -(share**2)]) and sum(bars.y) == near(
        -sum(share**n for n in range(10))
    )
    assert list(bars.base[1:]) == near([sum(bars.y[:n]) for n in range(1, 10)])  # each bar stands on the bars before


def test_five_rounds():
    graph = pm.spending(first=1, share=0.5).plot()
    assert "After five rounds, the sum is −1.94, and all rounds together reach −2." in move(graph, first=-1).text
    assert "carpenters" in str(graph.figure.layout) and "carpenters" not in str(pm.spending(share=0.5, name="Chile").plot().figure.layout)  # fmt: skip


def test_rounds_typed_as_equations():
    typed = pm.learn.spending("first = -1, share = 1/2 \n multiplier = 1/(1 - share) \n x = multiplier × first")
    assert typed["x"] == -2 and "✓ x" in str(typed.check()) and "Rounds" in typed.plot().title
    wrong = pm.learn.spending("first = -1, share = 1/2 \n multiplier = 1/share \n x = multiplier × first + 1")
    assert "only for these numbers" in str(wrong.check())
    with pytest.raises(ValueError, match="their sum has no end"):
        pm.spending(first=-1, share=1)


def test_a_share_stays_between_nobody_and_everybody():
    text = "share = 1/2 \n first = -1 \n multiplier = 1 / (1 - share) \n x = multiplier first"
    model = pm.learn.model(text)
    slider = next(s for s in model.plot()._picture.sliders if s["letter"] == "share")
    assert slider["values"][0] == 0 and 0.9 <= slider["values"][-1] <= 0.95
    for share in (1, 1.2, -0.1):
        with pytest.raises(ValueError, match="part of a whole, so it goes from 0 to 0.95"):
            model.change(share=share)
    assert model.change(share=0.8)["x"] == near(-5)
    # a model with an answer at 1 goes to 1, and a share in percent has no such limit
    half = pm.learn.model("share = 0.5, Y = 700 \n C = share Y")
    assert max(next(s for s in half.plot()._picture.sliders if s["letter"] == "share")["values"]) == 1
    assert pm.learn.model("share = 60, Y = 700 \n C = share Y / 100").change(share=80)["C"] == 560


def test_projects():
    graph = pm.spending().plot("projects")
    assert graph.text.startswith("20 of 22 projects") and move(graph, R=3).text.startswith("19 of 22 projects")
    assert "leaves its shed" in move(graph, R=3).text and "builds its shed" in move(graph, R=1).text
    assert "new tools are 19 percent" in pm.spending(R=3).plot("projects").text


def test_who_buys_less():
    graph = pm.spending().plot("parts")
    bank, rumor = move(graph, R=3), move(graph, families=-1)
    assert "Families buy 59 percent of potential output, and firms buy new tools for 19 percent." in bank.text
    assert "Families buy 58 percent of potential output, and firms buy new tools for 20 percent." in rumor.text
    for one in (bank, rumor):
        assert "2 percent less than normal" in one.text
        first, later = one.figure.data
        assert [a + b for a, b in zip(first.y, later.y)][4] == near(-2)
        assert sum(first.y[:4]) == near(first.y[4]) and sum(later.y[:4]) == near(later.y[4])
    assert pm.spending(R=3).plot("parts").text == bank.text and pm.spending(a=-2).plot("parts").text == rumor.text
    # three gifts of 1 percent, one after another: tools, families, and nobody
    assert "2 percent less" in move(graph, R=3, share=0.5, firms=0).text and "its normal output" in move(graph, R=3, firms=1).text  # fmt: skip


def test_saving_leaves_what_firms_want():
    graph = pm.spending(R=3).plot("saving")
    firms, saved = graph.figure.data[2:4]
    x = -2
    slope = (saved.y[1] - saved.y[0]) / (saved.x[1] - saved.x[0])
    assert saved.y[0] + slope * (x - saved.x[0]) == near(firms.y[0]) == near(19)
    assert "output rises until both are equal" in move(graph, R=1).text


def test_three_years_hide_the_work_of_the_interest_rate():
    years = pm.spending(R=[2, 3, 1], a=[0, 0, -4])
    assert [years[f"I{n}"] for n in (1, 2, 3)] == near([20, 19, 19]) and [years[f"x{n}"] for n in (1, 2, 3)] == near([0, -2, -2])  # fmt: skip
    graph = years.plot()
    assert "interest rates do nothing" in graph.text and "move a3 to 0" in graph.text
    assert "moves new tools by −1 point." in move(graph, a3=0).text
    assert "learns nothing" in move(graph, R2=2, R3=2).text
    assert pm.spending(R=[2, 4])["x2"] == near(-4) and pm.spending(a=[0, -2, 2])["x3"] == near(2)
    with pytest.raises(ValueError, match="for each year"):
        pm.spending(R=[2, 3], a=[0, 0, 1])
    with pytest.raises(ValueError):
        pm.spending(R=[2, "three"])


def test_the_line_of_the_visitor_is_the_line_through_the_points():
    rates, shocks = [2, 5, 1, 4], [1, 0, -4, -2]
    years = pm.spending(R=rates, a=shocks)
    slope, height = statistics.linear_regression(rates, [years[f"I{n}"] for n in range(1, 5)])
    line = years.plot().figure.data[1]
    assert list(line.y) == near([height + slope * x for x in line.x], 1e-6)


def test_real_investment_moves_more_than_consumption():
    spain = pm.spending(country="Spain")
    assert dict(spain.data.loc["2009"]) == {"output": -3.8, "consumption": -4.7, "investment": -21.1}
    assert "worst year for output in Spain was 2020" in spain.plot().text
    world = pm.spending().plot("world", country="Spain")
    assert "Our estimates for 2009: consumption in Spain fell by 4.7 percent, and investment fell by 21.1 percent." in world.text
    assert "Our estimates for 1981:" in move(world, year=0).text
    with pytest.raises(ValueError, match="own numbers"):
        pm.spending(country="Spain", R=3)
    with pytest.raises(ValueError, match="one million people"):
        pm.spending(country="Iceland")


def test_every_country_with_numbers():
    from pymacro101.models.countries import _buying

    names = list(_buying()[0].columns)
    assert len(names) == 81
    graph = pm.spending(country=names[0]).plot()
    for n, name in enumerate(names):
        text = move(graph, me=float(n)).text
        assert text.count("percent") >= 3 or "did not fall" in text, (name, text)
        assert "nan" not in text, (name, text)


def test_interest_rates_and_investment_in_eleven_countries():
    graph = pm.spending().plot("rates")
    assert "below zero in 7 of 11 countries, and above zero in 4" in graph.text
    found = {}
    for n, one in enumerate(graph._picture.places["list"]):
        text = move(graph, **one["numbers"]).text
        size = float(text.split("investment was ")[1].split(" point")[0])
        found[one["name"]] = size if "higher" in text else -size
        assert n < 11
    assert found["Türkiye"] == -2.5 and found["Chile"] == 1.6 and sum(v < 0 for v in found.values()) == 7
    with pytest.raises(ValueError, match="for 11 countries"):
        pm.spending().plot("rates", country="France")
