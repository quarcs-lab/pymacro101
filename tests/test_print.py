"""Commands that stand in print. Paper cannot change, so these commands and their results have to stay the same.

When a test of this file fails, repair the library and not the test.
"""

import json
from pathlib import Path

import pytest

import pymacro101 as pm

ISLANDIA = """
    A = 2              # productivity
    k = 8              # tools per person
    y = A k^(1/3)      # income per person
"""


def test_the_typed_model():
    islandia = pm.learn.production(ISLANDIA)
    assert repr(islandia.steps()) == "y = A k^(1/3) = 2 × 8^(1/3) = 4   # income per person"
    assert repr(islandia.change("A = 6").steps()) == "y = A k^(1/3) = 6 × 8^(1/3) = 12   # income per person"
    assert islandia.plot().title == "Income per person in Islandia"


def test_the_two_graphs():
    crew, person = pm.production(A=2, K=8, L=8), pm.production(A=2, k=8)
    question = "Which slider moves the point along the curve, and which one moves the whole curve?"
    assert (crew.plot("output").title, crew.plot("output").text) == ("Output in Islandia", question)
    assert (person.plot().title, person.plot().text) == ("Income per person in Islandia", question)
    assert [s["letter"] for s in crew.plot("output")._picture.sliders] == ["A", "K", "L"]
    assert [s["letter"] for s in person.plot()._picture.sliders] == ["A", "k"]
    assert "1.26 times the output" in crew.change(K=16).plot("output").text
    assert "1.59 times the output" in crew.change(L=16).plot("output").text
    assert "twice the output" in crew.change(K=16, L=16).plot("output").text


def test_the_comparison_of_countries():
    usa = pm.production(country="United States")
    assert repr(usa.compare("Poland", "Brazil", "India")).splitlines() == [
        "United States compared with",
        "       income gap from productivity from tools",
        "Poland       1.86               1.4       1.33",
        "Brazil        3.9              2.74       1.43",
        "India        8.15              4.36       1.87",
        "In each row, the income gap is the part from productivity times the part from tools.",
    ]
    assert "5.57 = 3.29 × 1.69" in repr(usa.compare("Viet Nam"))
    assert round(pm.production(country="Viet Nam").A, 3) == 0.304
    assert usa.plot("world").title == "142 of 148 countries are poorer than the model predicts"


def test_the_whole_island():
    island = pm.production(A=2, K=800, L=100)
    more = island.change(L=200)
    assert (island.Y, island.y) == pytest.approx((400, 4))
    assert (more.Y, more.y) == pytest.approx((634.96, 3.1748), rel=1e-4)


STORM = """
    A = 2
    s = 0.2
    d = 0.1
    k = 1
    y = A k^(1/3)
    Δk = s y - d k
"""


def test_the_typed_model_of_saving():
    island = pm.learn.saving(STORM)
    assert repr(island.simulate(years=5)).splitlines() == [
        "Islandia, 5 years",
        "      k     y     Δk",
        "0     1     2    0.3",
        "1   1.3  2.18  0.307",
        "2  1.61  2.34  0.308",
        "3  1.91  2.48  0.305",
        "4  2.22  2.61    0.3",
        "5  2.52  2.72  0.292",
    ]


def test_the_graphs_of_saving():
    rest = pm.saving(A=2, s=0.2, d=0.1, k=8)
    assert rest.plot().title == "Saving, wear, and rest in Islandia"
    assert [s["letter"] for s in rest.plot()._picture.sliders] == ["A", "s", "d", "k"]
    assert "so the island rests" in rest.plot().text
    storm = rest.change(k=1).plot().text
    assert "gets 0.4 new tools and loses 0.1" in storm and "at rest stays at 4" in storm
    path = pm.saving(k=8).plot("path")
    assert path.title == "Income per person in Islandia"
    assert [s["letter"] for s in path._picture.sliders] == ["A", "s", "d", "k"]
    assert "1.22 times the income per person after 60 years" in pm.saving(k=8).change(s=0.3).plot("path").text
    assert pm.saving().plot("rest").title == "Saving and income at rest in Islandia"
    assert [s["letter"] for s in pm.saving().plot("rest")._picture.sliders] == ["A", "s", "d"]
    world = pm.saving().plot("world")
    assert world.title == "Do poor countries catch up? 142 countries"
    assert "From 1950 to 2022, Japan grew by 3.6 percent a year" in world.text


def test_the_numbers_of_saving():
    """The numbers that a notebook or a printed page says about these graphs."""

    def path(**numbers):
        return pm.saving(**numbers).simulate(years=60).table["y"]

    storm, more = path(k=1), path(k=8, s=0.3)
    assert [round(storm[t], 1) for t in (0, 20, 60)] == [2, 3.6, 4]
    assert (more[0], round(more[60], 1), round(pm.saving(s=0.3)["y*"], 1)) == (4, 4.9, 4.9)
    near, far = path(k=4), path(k=1, d=0.05)
    assert [round(100 * (y[1] / y[0] - 1), 1) for y in (near, far)] == [1.9, 10.5]
    assert [far[t] > near[t] for t in (12, 13)] == [False, True]
    assert [round(pm.saving(d=d)["y*"], 1) for d in (0.1, 0.05)] == [4, 5.7]
    assert set(path(k=1, s=0.05).round(9)) == {2}
    use = {s: pm.saving(s=s)["c*"] for s in (0.2, 0.32, 1 / 3, 0.35, 0.6)}
    assert max(use, key=use.get) == 1 / 3
    fast = path(k=1, s=0.4)
    assert fast[8] < 4 < fast[9]


def test_the_program_of_saving():
    code = pm.saving(k=1).python(years=50)
    names: dict = {}
    exec(str(code), names)  # the program that a student copies
    assert "for year in range(50):" in str(code)
    assert names["k"] == pytest.approx(pm.saving(k=1).simulate(years=50).table["k"].iloc[-1])


IDEAS = """
    share = 0.05              # share of researchers
    z = 0.5                   # new ideas of one researcher
    n = 0.02                  # growth of the number of people
    L = 100, A = 125          # people and ideas in year 0
    ΔA = z × share × L        # new ideas
    ΔL = n L                  # new people
    y = A^(1/3) (1 - share)   # income per person
"""
ISLAND = {"z": 0.5, "n": 0.02, "L": 100, "A": 125}


def test_the_typed_model_of_ideas():
    island = pm.learn.ideas(IDEAS)
    assert repr(island.simulate(years=5)).splitlines() == [
        "Islandia, 5 years",
        "        L       A    ΔA    ΔL     y",
        "0     100     125   2.5     2  4.75",
        "1     102   127.5  2.55  2.04  4.78",
        "2  104.04  130.05   2.6  2.08  4.81",
        "3  106.12  132.65  2.65  2.12  4.84",
        "4  108.24   135.3  2.71  2.16  4.88",
        "5  110.41  138.01  2.76  2.21  4.91",
    ]
    assert island.check().good


def test_the_graphs_of_ideas():
    calm = pm.ideas(share=0, **ISLAND)
    assert calm.plot().title == "Income per person in Islandia"
    text = calm.change(share=0.05).plot().text
    assert "income today is 5 percent lower and income after 100 years is 83.8 percent higher" in text
    assert "lower for 8 years, and then it is higher" in text
    now = pm.ideas(**ISLAND)
    sliders = {s["letter"]: s["values"] for s in now.plot()._picture.sliders}
    assert list(sliders) == ["share", "z", "n"]
    assert {0, 0.05, 0.1} <= set(sliders["share"]) and {0.25, 0.5, 1} <= set(sliders["z"]) and 0 in sliders["n"]
    more = now.change(share=0.1).plot().text
    assert "16.5 percent higher" in more and "lower for 10 years, and then it is higher" in more
    assert "23 percent higher" in now.change(z=1).plot().text
    assert "17.1 percent lower" in now.change(z=0.25).plot().text
    assert pm.ideas(z=0.5, n=0.01, L=100, A=125).simulate(years=100).table["y"][100] == pytest.approx(7.79, abs=0.005)


def test_the_start_numbers_of_ideas():
    """Printed programs leave out the share and the power, and the short form leaves out everything."""
    assert pm.ideas()._numbers == pm.ideas(share=0.05, power=1 / 3, **ISLAND)._numbers


def test_growth_from_saving_and_from_ideas():
    table = pm.ideas(**ISLAND).compare(pm.saving(k=1)).table
    first, last = table.loc[1], table.loc[60]
    assert [round(first[f"growth, {i}"], 2) for i in ("saving", "ideas")] == [9.14, 0.66]
    assert [round(last[f"growth, {i}"], 2) for i in ("saving", "ideas")] == [0.04, 0.66]


def test_two_real_countries():
    graph = pm.growth(country="United States", other="Japan").plot()
    assert "This is 12.2 times as much" in graph.text and [s["letter"] for s in graph._picture.sliders] == ["growth"]


def test_the_best_share_of_researchers():
    graph = pm.ideas().change(share=0.25).plot("share")
    assert "income this year is 21.1 percent lower and income in the long run is 35 percent higher" in graph.text
    assert "No other share gives more income" in graph.text
    assert "No other share" not in pm.ideas().change(share=0.24).plot("share").text
    assert "best: share = 0.333" in str(pm.ideas().change(power=0.5).plot("share").figure)
    assert "best: share" not in str(pm.ideas().plot("share").figure)  # students look for it first
    typed = pm.learn.ideas(IDEAS)
    assert typed.change(share=0.25).plot("share").text == graph.text
    path = IDEAS + "    A* = z share L / n \n y* = (1 - share) (z share L / n)^(1/3)"
    assert pm.learn.ideas(path).check().good
    with pytest.raises(ValueError, match="n has to be larger than zero"):
        pm.ideas(n=0).plot("share")


def test_the_numbers_of_ideas():
    """The numbers that a notebook or a printed page says about these graphs."""

    def path(**numbers):
        return pm.ideas(**numbers).simulate(years=120).table["y"]

    now, alone, more = path(), path(n=0), path(share=0.25)
    assert [round(100 * (alone[t + 1] / alone[t] - 1), 2) for t in (50, 100)] == [0.33, 0.22]
    assert (round(now[100], 2), now[105] / now[0] < 2 < now[106] / now[0]) == (9.19, True)
    assert more[15] < now[15] and more[16] > now[16]
    both = pm.ideas().compare(pm.saving(k=1)).table
    assert [bool(both["income, ideas"][t] > both["income, saving"][t]) for t in (103, 106)] == [False, True]
    assert [round(pm.saving(A=a)["y*"], 2) for a in (2, 3, 4)] == [4, 7.35, 11.31]


def test_researchers_in_real_countries():
    t = pm.data("researchers").set_index("country")
    top = t.nlargest(20, "researchers")
    assert (len(t), t.researchers.idxmax()) == (79, "South Korea")
    assert [round(x.growth.mean(), 1) for x in (top, t.drop(top.index))] == [1.5, 3.1]
    assert [round(t.growth[c], 1) for c in ("Viet Nam", "China", "South Korea", "Bolivia")] == [5.0, 6.6, 2.7, 2.0]
    graph = pm.ideas().plot("world")
    assert graph.title == "Researchers, income, and growth in 79 countries"
    assert "South Korea had 9.1 researchers for each 1,000 people" in graph.text
    assert "the United States had 4.9 researchers" in pm.ideas().plot("world", country="USA").text


MARKET = """
    w = ?
    L = 200 - 20 w     # people whom firms want
    L = 20 + 10 w      # people who want to work
"""
JOBS = """
    s = 0.01                     # share of workers who lose their job
    f = 0.19                     # share of the unemployed who find one
    u = 10                       # unemployment rate in month 0
    Δu = s (100 - u) - f u
"""


def test_the_market_for_work():
    now, fixed = pm.labor(), pm.labor(floor=6)
    results = {(m.change(**c)["w"], m.change(**c)["L"]) for m, c in ((now, {"demand": 230}), (now, {"supply": 35}))}
    assert results == {(7, 90), (5.5, 90)}
    assert (now.w, now.L, now.change(demand=170).w, now.change(demand=170).L) == (6, 80, 5, 70)
    bad = fixed.change(demand=170)
    assert (bad.w, bad.L, bad["without a job"]) == (6, 50, 30)
    high = pm.labor(floor=7)
    assert (high.L, high["without a job"]) == (60, 30)
    for typed in (pm.learn.model(MARKET), pm.learn.labor(MARKET)):
        steps = repr(typed.steps()).splitlines()
        assert steps[0] == "L = 200 − 20 w = 200 − 20 × 6 = 80   # people whom firms want"
        assert steps[1].split("#")[0].strip() == "L = 20 + 10 w:  80 = 20 + 10 × 6"
        assert steps[2].split("#")[0].strip() == "w = 6"


def test_the_typed_market_has_the_same_graph():
    typed = pm.learn.labor(MARKET)
    pairs = [(typed, pm.labor()), (typed.change("L = 230 - 20 w"), pm.labor().change(demand=230))]
    pairs.append((typed.change("L = 35 + 10 w"), pm.labor().change(supply=35)))
    for mine, short in pairs:
        assert mine.plot().figure.to_json() == short.plot().figure.to_json()
        assert mine.plot().text == short.plot().text
        assert (mine.w, mine.L) == (short.w, short.L)
        assert mine.check().good
    fixed = pm.learn.labor("w = 6 \n L = 170 - 20 w \n without a job = 20 + 10 w - L")
    assert fixed["without a job"] == 30 and fixed.check().good
    assert "the wage rises to 6" in repr(
        pm.learn.labor("w = 4 \n L = 200 - 20 w \n without a job = 20 + 10 w - L").check()
    )
    for wrong, say in (("L = 20 - 10 w", "same direction"), ("", "unknown letters"), ("L = w^2", "straight|answer")):
        with pytest.raises(ValueError, match=say):
            pm.learn.labor("w = ? \n L = 200 - 20 w \n " + wrong)
    with pytest.raises(ValueError, match="write the new line"):
        typed.change(demand=170)


def test_the_graph_of_the_market_keeps_its_scale():
    """A picture before a move and a picture after it stand side by side in print."""
    start = pm.labor()
    for new in ({"demand": 170}, {"demand": 230}, {"demand": 290}, {"supply": 35}, {"floor": 7}):
        for axis in ("xaxis", "yaxis"):
            now, later = (m.plot().figure.layout[axis].range for m in (start, start.change(**new)))
            assert now == pytest.approx(later)


def test_the_months_of_unemployment():
    typed, short = pm.learn.jobs(JOBS), pm.jobs(s=0.01, f=0.19, u=10)
    lines = ["Islandia, 6 months", "      u      Δu", "0    10      -1", "1     9    -0.8", "2   8.2   -0.64"]
    lines += ["3  7.56  -0.512", "4  7.05   -0.41", "5  6.64  -0.328", "6  6.31  -0.262"]
    assert repr(typed.simulate(years=6)).splitlines() == repr(typed.simulate(months=6)).splitlines() == lines
    table = short.simulate(months=12).table
    assert round(table["u"][12], 1) == 5.3
    law = short.change(s=0.005, f=0.095)
    assert (law["u*"], round(law.search, 1), round(short.search, 1)) == (5, 10.5, 5.3)
    assert round(law.simulate(months=12).table["u"][12], 1) == 6.4
    assert "for month in range(9)" in repr(short.python(months=9)) and "for month in range(50)" in repr(short.python())
    for wrong in (lambda: pm.saving().simulate(months=3), lambda: short.simulate(years=3, months=3)):
        with pytest.raises(ValueError, match="years"):
            wrong()


def test_jobs_lost_and_jobs_found():
    typed, short = pm.learn.jobs(JOBS), pm.jobs()
    assert typed.plot("diagram").text == short.plot("diagram").text
    assert "0.9 lose a job and 1.9 find one, so unemployment falls" in short.plot("diagram").text
    assert "so unemployment rises" in short.change(u=1).plot("diagram").text
    assert "so unemployment rests" in short.change(u=5).plot("diagram").text
    assert "rest: u = 5" in str(short.plot("diagram").figure)
    ranges = {
        str(short.change(**c).plot("diagram").figure.layout.xaxis.range) for c in ({"u": 10}, {"s": 0.005}, {"u": 2})
    }
    assert len(ranges) == 1


def test_jobs_in_real_countries():
    t = pm.data("jobs").set_index("country")
    assert len(t) == 144
    who = ["Japan", "Niger", "Bolivia", "Germany"]
    assert [round(t.unemployment[c], 1) for c in who] == [2.6, 0.4, 3.0, 3.1]
    assert [round(t.self_employed[c]) for c in ("Niger", "Bolivia", "Japan", "Germany")] == [90, 67, 10, 8]
    t = t.sort_values("income").unemployment
    assert (round(t[:36].median(), 1), round(t[-36:].median(), 1)) == (3.6, 3.7)
    years = pm.data("unemployment").set_index(["country", "year"])
    rate, young = years.unemployment, years.youth_unemployment
    now = {c: round(young[c][2025]) for c in rate.index.levels[0]}
    assert now == {"Brazil": 14, "Japan": 4, "South Africa": 60, "Spain": 25, "United States": 9}
    ratio = (young / rate).xs(2025, level="year")
    assert (round(ratio.min(), 1), round(ratio.max(), 1)) == (1.6, 2.4)
    assert (round(rate["Spain"][2007]), round(rate["Spain"][2013]), round(rate["Spain"].mean())) == (8, 26, 16)
    assert (round(rate["United States"][2010], 1), round(rate["United States"][2015], 1)) == (9.6, 5.3)
    assert round(rate["Japan"].max(), 1) == 5.4 and 22 < rate["South Africa"].min() < rate["South Africa"].max() < 35
    assert "You found the middle" in pm.jobs(country="Spain").change(level=16).plot().text
    assert "unemployment in Niger was 0.4 percent" in pm.jobs().plot("world", country="Niger").text
    with pytest.raises(ValueError, match="Brazil, Japan, South Africa, Spain, United States"):
        pm.jobs(country="Peru")


PRINTED = {
    "try-the-production-model": [
        'pm.production(A=2, K=8, L=8).plot("output")',
        "pm.production(A=2, k=8).plot()",
        "islandia.steps()",
        'islandia.change("A = 6").steps()',
        'usa.compare("Poland", "Brazil", "India"',
    ],
    "try-the-model-of-saving": [
        "pm.saving(A=2, s=0.2, d=0.1, k=8).plot()",
        "pm.learn.saving(",
        "islandia.simulate(years=5)",
        'pm.saving(k=8).plot("path")',
        'pm.saving(k=4).plot("path")',
        'pm.saving(k=1, d=0.05).plot("path")',
        'pm.saving().plot("rest")',
        'pm.saving().plot("world")',
        "pm.saving(k=1).python(years=50)",
    ],
    "try-the-model-of-jobs": [
        "pm.labor().plot()",
        "w = ?",
        "market.steps()",
        "pm.labor(floor=6).plot()",
        "pm.jobs(s=0.01, f=0.19, u=10).plot()",
        "pm.learn.jobs(",
        "islandia.simulate(months=6)",
        'islandia.plot("diagram")',
        "pm.jobs().predict(s=0.005, f=0.095",
        'pm.jobs(country="Spain", other="Japan").plot()',
        'pm.jobs().plot("world", country="Niger")',
    ],
    "try-the-model-of-ideas": [
        "pm.ideas(share=0, z=0.5, n=0.02, L=100, A=125).plot()",
        "pm.learn.ideas(",
        "islandia.simulate(years=5)",
        "pm.ideas().compare(pm.saving(k=1)).plot()",
        "pm.ideas().plot()",
        'pm.ideas().plot("share")',
        'pm.growth(country="United States", other="Japan").plot()',
        'pm.ideas().plot("world"',
    ],
}


@pytest.mark.parametrize("name", PRINTED)
def test_the_notebooks_keep_their_names(name):
    """Their addresses stand in print too."""
    file = Path(__file__).parents[1] / "notebooks" / f"{name}.ipynb"
    code = "\n".join("".join(c["source"]) for c in json.loads(file.read_text(encoding="utf-8"))["cells"])
    for command in PRINTED[name]:
        assert command in code
