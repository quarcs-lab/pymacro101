"""Commands that stand in print. Paper cannot change, so these commands and their results have to stay the same.

When a test of this file fails, repair the library and not the test.
"""

import json
from pathlib import Path

import pytest

import pymacro101 as pm
from pymacro101._data import average_growth, full_years

ISLANDIA = """
    A = 2              # productivity
    k = 8              # tools per person
    y = A k^(1/3)      # income per person
"""


def test_the_typed_model():
    islandia = pm.learn.production(ISLANDIA)
    assert repr(islandia.steps()) == "y = A k^(1/3) = 2 × 8^(1/3) = 4   # income per person"
    assert repr(islandia.change(A=6).steps()) == "y = A k^(1/3) = 6 × 8^(1/3) = 12   # income per person"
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
        "How many times as high is income in the United States?",
        "       income gap from productivity from tools",
        "Poland       1.86              1.40       1.33",
        "Brazil       3.90              2.74       1.43",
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
        "0  1.00  2.00  0.300",
        "1  1.30  2.18  0.307",
        "2  1.61  2.34  0.308",
        "3  1.91  2.48  0.305",
        "4  2.22  2.61  0.300",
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
    assert world.title == "Do poor countries catch up? 149 countries"
    assert "From 1960 to 2022, Japan grew by 2.9 percent a year" in world.text


def test_the_numbers_of_saving():
    """The numbers that a notebook or a printed page says about these graphs."""

    def path(**numbers):
        return pm.saving(**numbers).simulate(years=60).data["y"]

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
    assert "for year in range(51):" in str(code)
    assert names["k"] == pytest.approx(pm.saving(k=1).simulate(years=50).data["k"].iloc[-1])


IDEAS = """
    share = 0.05              # share of researchers
    z = 0.5                   # new ideas of one researcher
    n = 0.02                  # growth of the number of people
    L = 100                   # number of people
    A = 125                   # number of ideas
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
        "0  100.00  125.00  2.50  2.00  4.75",
        "1  102.00  127.50  2.55  2.04  4.78",
        "2  104.04  130.05  2.60  2.08  4.81",
        "3  106.12  132.65  2.65  2.12  4.85",  # income is 4.845, exactly half way
        "4  108.24  135.30  2.71  2.16  4.88",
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
    assert pm.ideas(z=0.5, n=0.01, L=100, A=125).simulate(years=100).data["y"][100] == pytest.approx(7.79, abs=0.005)


def test_the_start_numbers_of_ideas():
    """Printed programs leave out the share and the power, and the short form leaves out everything."""
    assert pm.ideas()._numbers == pm.ideas(share=0.05, power=1 / 3, **ISLAND)._numbers


def test_growth_from_saving_and_from_ideas():
    table = pm.ideas(**ISLAND).compare(pm.saving(k=1)).data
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
        return pm.ideas(**numbers).simulate(years=120).data["y"]

    now, alone, more = path(), path(n=0), path(share=0.25)
    assert [round(100 * (alone[t + 1] / alone[t] - 1), 2) for t in (50, 100)] == [0.33, 0.22]
    assert (round(now[100], 2), now[105] / now[0] < 2 < now[106] / now[0]) == (9.19, True)
    assert more[15] < now[15] and more[16] > now[16]
    both = pm.ideas().compare(pm.saving(k=1)).data
    assert [bool(both["income, ideas"][t] > both["income, saving"][t]) for t in (103, 106)] == [False, True]
    assert [round(pm.saving(A=a)["y*"], 2) for a in (2, 3, 4)] == [4, 7.35, 11.31]


def test_researchers_in_real_countries():
    t = pm.data("researchers").set_index("country")
    top = t.nlargest(20, "researchers")
    assert (len(t), t.researchers.idxmax()) == (80, "South Korea")
    assert [round(x.growth.mean(), 1) for x in (top, t.drop(top.index))] == [1.5, 3.1]
    assert [round(t.growth[c], 1) for c in ("Viet Nam", "China", "South Korea", "Bolivia")] == [5.0, 6.6, 2.7, 2.0]
    graph = pm.ideas().plot("world")
    assert graph.title == "Researchers, income, and growth in 80 countries"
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
    u = 10                       # unemployment rate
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
    lines = ["Islandia, 6 months", "       u     Δu", "0  10.00  −1.00", "1   9.00  −0.80", "2   8.20  −0.64"]
    lines += ["3   7.56  −0.51", "4   7.05  −0.41", "5   6.64  −0.33", "6   6.31  −0.26"]
    assert repr(typed.simulate(years=6)).splitlines() == repr(typed.simulate(months=6)).splitlines() == lines
    table = short.simulate(months=12).data
    assert round(table["u"][12], 1) == 5.3
    law = short.change(s=0.005, f=0.095)
    assert (law["u*"], round(law.search, 1), round(short.search, 1)) == (5, 10.5, 5.3)
    assert round(law.simulate(months=12).data["u"][12], 1) == 6.4
    assert "for month in range(10)" in repr(short.python(months=9)) and "for month in range(51)" in repr(short.python())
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


MONEY = """
    M = 342        # coins
    V = 4          # how often a coin is spent in a year
    Y = 684        # units of output
    P = ?          # price of one unit
    M V = P Y
"""
LOAN = """
    i = 4          # nominal rate, agreed at the start
    π = 2          # inflation during the year
    R = ?          # real rate of the lender
    i = R + π
"""
HOLE = "G = 20, T = 15, ΔB = 0, V = 4, output growth = 3 \n ΔM = ? \n G = T + ΔB + ΔM"


def test_money_and_prices():
    start = pm.money(money=5).plot()
    assert (
        "Money grows by 5 percent a year, and output by 3 percent. So prices rise by 1.9 percent a year" in start.text
    )
    assert "prices rise by 6.8 percent a year" in pm.money(money=5).change(money=10).plot().text
    assert "prices fall by 2.9 percent a year" in pm.money(money=0).plot().text
    assert pm.money()._numbers == pm.money(money=5, output=3, V=4, M=342, Y=684)._numbers and pm.money().P == 2
    sliders = {s["letter"]: s["values"] for s in start._picture.sliders}
    assert list(sliders) == ["money growth", "output growth", "V"]
    assert {3, 5, 10, 25, 67} <= set(sliders["money growth"]) and 0 in sliders["output growth"]
    assert round(pm.money(money=25)["π"], 1) == 21.4
    typed = pm.learn.money(MONEY)
    lines = ["Islandia, M = 684", "                               meaning start  now"]
    lines += ["M                                coins   342  684", "V  how often a coin is spent in a year     4    4"]
    lines += ["Y                      units of output   684  684", "P                    price of one unit     2    4"]
    lines += ["With M = 684 instead of 342, the price of one unit rises from 2 to 4."]
    said = " ".join(repr(typed.change(M=684)).split())
    assert said == " ".join(" ".join([*lines, "The point moves along the curve."]).split())
    assert typed.change(Y=1368).P == 1


def test_a_loan_in_coins_and_in_goods():
    lines = ["My model, π = 7", "meaning start now", "i nominal rate, agreed at the start 4 4"]
    lines += ["π inflation during the year 2 7", "R real rate of the lender 2 −3"]
    lines += ["With π = 7 instead of 2, the real rate of the lender falls from 2 to −3."]
    assert " ".join(repr(pm.learn.model(LOAN).change(π=7)).split()) == " ".join(lines)
    assert "R real rate of the lender 2 −3" in " ".join(repr(pm.learn.loan(LOAN).change(π=7)).split())
    loan = pm.loan()
    bad, known = loan.change(inflation=7), pm.loan(expected=7, inflation=7)
    assert (loan.i, loan.R, bad.R, known.i, known.R, loan.change(inflation=1).R) == (4, 2, -3, 9, 2, 3)
    assert [round(m["units back"], 1) for m in (loan, bad, known)] == [51, 48.6, 50.9]
    assert "the lender gets less than agreed, and the borrower wins" in bad.plot().text
    assert "the lender gets more than agreed, and the borrower loses" in loan.change(inflation=1).plot().text
    assert all("both sides get what they agreed on" in one.plot().text for one in (known, loan))
    rows = "expected R = 2 \n expected π = 2 \n π = 7 \n i = expected R + expected π \n R = i - π"
    typed = pm.learn.loan(rows)
    assert typed.check().good and pm.learn.loan(LOAN).check().good
    assert typed.plot().figure.to_json() == pm.loan(inflation=7).plot().figure.to_json()


def test_a_government_that_pays_with_new_coins():
    budget = pm.budget()
    ten, fifteen, twenty = (budget.change(T=t) for t in (10, 5, 0))
    assert [round(m["π"]) for m in (budget, ten, fifteen, twenty)] == [21, 62, 143, 385]
    assert (budget["new coins"], budget["money growth"], ten["new coins"], round(ten["money growth"])) == (
        20,
        25,
        40,
        67,
    )
    assert "a year later it can buy 41.2" in budget.plot().text
    assert "inflation rises from 21.4 to 61.8 percent" in ten.plot().text
    assert "It needs no new coins" in pm.budget(loans=5).plot().text
    with pytest.raises(ValueError, match="less than 25 percent of output"):
        pm.budget(G=30, T=5)
    with pytest.raises(ValueError, match="less than 12.5 percent"):
        budget.change(T=0, V=8)
    typed = pm.learn.budget(HOLE)
    assert typed.check().good and typed.plot().text == budget.plot().text
    assert typed.change("T = 10").plot().figure.to_json() == ten.plot().figure.to_json()


def test_money_and_interest_in_real_countries():
    bolivia = pm.money(country="Bolivia", other="Brazil")
    table = bolivia.data.round()
    assert table.loc["1985"].tolist() == [6988, 11750, 226]
    assert (table.inflation["1986"], *table.loc["1987"].tolist()[:2]) == (276, 95, 15)
    text = bolivia.plot().text
    assert "In 1985, money grew by 6,988 percent, and prices rose by 11,750 percent" in text and "V went up" in text
    peaks = {"Ukraine": 4735, "Democratic Republic of the Congo": 23773, "Israel": 373}
    assert {c: round(pm.money(country=c).data.inflation.max()) for c in peaks} == peaks
    money, prices = full_years("money", ("money_growth", "inflation"), 1994, 2023)
    long = [average_growth(t, 30).rank() for t in (money, prices)]
    assert (len(long[0]), round(long[0].corr(long[1]), 2)) == (90, 0.88)
    assert round(money.loc[2023].rank().corr(prices.loc[2023].rank()), 2) == 0.45
    turkey = pm.loan(country="Türkiye").data
    assert turkey.loc["2022"].round().tolist() == [27, 72, -26] and (turkey["savings can buy"] < 0).sum() == 6
    d = pm.data("interest")
    mean = d[d.year >= 2002].groupby("country")[["deposit_rate", "inflation"]].mean()
    assert (len(mean), (mean.inflation > mean.deposit_rate).sum()) == (12, 5)
    assert mean.loc["Türkiye"].round().tolist() == [25, 19]
    assert "5 of 12 countries are below the line" in pm.loan(real=0).plot("world").text
    for wrong, say in (
        (lambda: pm.loan(country="Peru"), "12 countries: Bolivia"),
        (lambda: pm.money(country="Bolivia", money=3), "come alone"),
        (lambda: pm.money(country="Bolivia").change(money=3), "nothing can change here"),
        (lambda: pm.money(country="Argentina"), "fewer than 25 years"),
    ):
        with pytest.raises(ValueError, match=say):
            wrong()


def test_the_ten_countries_with_the_lowest_unemployment():
    """The notebook about jobs says so."""
    d = pm.data("jobs").sort_values("unemployment").head(10).set_index("country")
    rich = {"Qatar", "Bahrain"}
    assert d.income[list(rich)].min() > 0.7 and d.income.drop(list(rich)).max() < 0.4
    assert d.self_employed.drop(list(rich)).min() > 50


def test_new_money_and_jobs():
    """Prices rise by 20 percent, and a contract of 12 coins buys 5 units and not 6."""
    bad = pm.labor(floor=6, demand=170)
    assert (bad.L, bad.change(floor=5).L) == (50, 70)


def test_the_numbers_of_the_lesson_about_gdp():
    """What the notebook count-an-economy says about its graphs."""
    island = pm.accounts(C=240, I=80, G=72, exports=80, imports=72)
    assert "move I to 90 and imports to 82" in island.plot().text
    assert "move I to 22 and imports to 20" in pm.accounts(C=60, I=20, G=18, exports=20, imports=18).plot().text
    assert "Y stays at 400" in island.predict(I=90, imports=82, Y="up").text
    assert island.change(G=96).Y == 424
    model = "Y = 400, share = 0.6, G = 72, NX = 8\nC = share Y\nI = Y - C - G - NX  # new tools"
    typed = pm.learn.model(model, name="Islandia")
    said = "With G = 96 instead of 72, new tools fall from 80 to 56. The point moves along the line."
    assert typed.change(G=96).plot(x="G", y="I").text == said
    assert "new tools rise from 80 to 120. The whole line" in typed.change(share=0.5).plot(x="G", y="I").text
    assert "new tools rise from 80 to 120" in repr(typed.change(share=0.5))
    places = {s["letter"]: s["values"] for s in typed.plot(x="G", y="I")._picture.sliders}
    assert 96 in places["G"] and 0.5 in places["share"] and 18 in places["NX"]
    every = pm.data("spending").pivot(index="year", columns="country", values="C")
    miss = {c: (every[c].dropna() - best).abs().mean() for c, best in (("France", 55), ("China", 44))}
    assert miss["France"] == pytest.approx(0.6, abs=0.05) and miss["China"] == pytest.approx(5.1, abs=0.1)
    assert all((every.China.dropna() - x).abs().mean() >= miss["China"] - 0.01 for x in range(30, 60))
    france = pm.accounts(country="France").plot("years")._picture
    assert "misses by" in json.dumps(france.story) and len(france.places["list"]) > 150
    growth = pm.data("growth").set_index(["country", "year"]).loc[("Germany", 2023)]
    assert growth[["output_growth", "price_growth"]].round(1).tolist() == [-1.0, 7.2]
    money = (
        "output in Germany grew by 6.1 percent in money. Prices grew by 7.2 percent, and real output fell by 1 percent"
    )
    assert money in pm.accounts(country="Germany").plot("prices").text
    world = pm.accounts().plot("world", country="India").text
    assert "$2,442" in world and "$9,886" in world and "33.8 times" in world and "8.4 times" in world
    d = pm.data("dollars")
    level = d.at_exchange_rate / d.at_common_prices
    assert (level[d.year == 2023] > 1).sum() == 7 and level[(d.country == "Japan") & (d.year == 2000)].item() > 1.4


def test_what_counts():
    """The game about GDP: five of the eleven things count."""
    from pymacro101.models.island import THINGS

    graph = pm.accounts().plot("counts")
    right = {i: float(counts) for i, (_, _, counts, _) in THINGS.items()}
    assert (len(right), sum(right.values())) == (11, 5)

    def said(now):
        state = type(graph._state)(**{**graph._state.__dict__, "now": graph._state.now | now})
        return type(graph)(graph._engine, graph._before, state, graph._picture).text

    assert "Your GDP is 245 coins, and all answers are right" in said(right | {"check": 1.0})
    assert "are right" not in said(right)
    assert "10 of your 11 answers are right" in said(right | {"check": 1.0, "gift": 1.0})


def test_a_country_with_an_older_year_says_why():
    assert "In 2019 (the newest year in which the parts add up" in pm.accounts(country="Kenya").plot().text
    assert "newest" not in pm.accounts(country="Kenya", year=2019).plot().text
    assert "newest" not in pm.accounts(country="Ghana").plot().text
    with pytest.raises(ValueError, match="19 countries without a break"):
        pm.accounts(country="Peru").plot("prices")
    assert "begin later" in json.dumps(pm.accounts(country="Bolivia").plot("prices")._picture.story)


PRINTED = {
    "interest-rates-and-spending": [
        "pm.spending().predict(R=3",
        "pm.spending().plot()",
        'pm.spending().plot("projects")',
        'pm.spending().plot("parts")',
        "pm.spending(first=-1, share=0.5).plot()",
        "pm.learn.spending(",
        'pm.spending().plot("saving")',
        'pm.spending().plot("world", country="Spain")',
        'pm.spending(country="Mexico").plot()',
        'pm.spending().plot("rates", country="Chile")',
        "pm.spending(R=[2, 3, 1], a=[0, 0, -4]).plot()",
    ],
    "good-and-bad-years": [
        "pm.cycle().plot()",
        "pm.learn.model(",
        "pm.cycle(x=[-2, -4, -2])",
        'pm.cycle(country="Japan").plot()',
        'pm.cycle(country="Spain", until=2007).plot()',
        'pm.cycle().plot("gaps", country="Egypt")',
        'pm.cycle().plot("shock", country="Peru")',
        'pm.cycle(country="Spain").plot("jobs")',
        'pm.cycle().plot("map")',
    ],
    "try-the-model-of-money": [
        "pm.money().plot()",
        "pm.learn.money(",
        "islandia.change(M=684)",
        "i = R + π",
        "loan.change(π=7)",
        "pm.loan().plot()",
        "pm.budget().plot()",
        'pm.money(country="Bolivia", other="Brazil").plot()',
        'pm.money().plot("world", country="Bolivia")',
        'pm.loan(country="Türkiye").plot()',
        'pm.loan().plot("world", country="Türkiye")',
    ],
    "try-the-production-model": [
        'pm.production(A=2, K=8, L=8).plot("output")',
        "pm.production(A=2, k=8).plot()",
        "islandia.steps()",
        "islandia.change(A=6).steps()",
        'usa.compare("Poland", "Brazil", "India"',
    ],
    "start-here": [
        "pm.growth(1, 1).plot()",
        "pm.growth(2, 1, start=120, ",
        'pm.growth(country="Japan", other="Bolivia", since=1950).plot()',
        'pm.growth().plot("world", country="Bolivia")',
        'pm.cycle().plot("world", country="Bolivia")',
        'pm.inflation(country="Egypt", other="Japan").plot()',
        'pm.trade().plot("world", country="Viet Nam")',
    ],
    "count-an-economy": [
        'pm.accounts().plot("counts")',
        "pm.accounts(C=240, I=80, G=72, exports=80, imports=72)",
        "island.plot()",
        'island.plot("prices")',
        "pm.learn.model(",
        'islandia.plot(x="G", y="I")',
        'pm.accounts(country="Ghana").plot()',
        'pm.accounts(country="China").plot("years")',
        'pm.accounts(country="Germany").plot("prices")',
        'pm.accounts().plot("world", country="India")',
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


def test_the_numbers_of_the_first_lesson():
    """The notebook "Start here" names these results."""
    assert pm.growth(1, 1).simulate(years=60).data["y1"].iloc[-1] == pytest.approx(181.67, abs=0.01)
    jobs = pm.growth(2, 1, start=120).simulate(years=40).data
    assert int((jobs.y1 > jobs.y2).idxmax()) == 19 and round(1 / jobs.gap.iloc[-1], 2) == 1.24
    income = pm.data("income").pivot(index="year", columns="country", values="income")
    japan, bolivia = income["Japan"], income["Bolivia"]
    rates = [100 * ((c[2022] / c[1950]) ** (1 / 72) - 1) for c in (japan, bolivia)]
    assert [round(r, 1) for r in rates] == [3.6, 1.1] and round(japan[2022] / bolivia[2022], 1) == 5.9
    every = income.loc[1950:2022].dropna(axis=1)
    times = every.loc[2022] / every.loc[1950]
    assert ((times > 4).sum(), (times < 1).sum(), len(times)) == (76, 8, 142)
    trade = pm.data("spending").query("year == 2023").set_index("country").exports
    assert [round(trade[c]) for c in ("Viet Nam", "United States")] == [87, 11] and trade["Singapore"] > 100


def test_the_numbers_of_interest_rates_and_spending():
    """The notebook "Interest rates and spending" names these results."""
    from pymacro101.models.countries import _buying

    output, eaten, built = _buying()
    fell, worse = output < 0, built < eaten
    assert output.shape[1] == 81 and (built.std() > eaten.std()).all()
    assert [(int(fell.loc[y].sum()), int((fell & worse).loc[y].sum())) for y in (2009, 2020)] == [(37, 35), (65, 39)]
    assert (int(fell.sum().sum()), int((fell & worse).sum().sum())) == (485, 369)
    assert pm.spending(R=0)["x"] == 4 and pm.spending(first=-1, share=0.75)["multiplier"] == 4
    assert pm.spending(first=1.5, share=0.5)["x"] == 3 and pm.spending(first=-0.5, share=0.5)["x"] == -1
    rounds = {share: next(n for n in range(99) if 1 - share**n >= 0.99) for share in (0.5, 0.9)}
    assert rounds == {0.5: 7, 0.9: 44}


def test_the_numbers_of_good_and_bad_years():
    """The notebook "Good years and bad years" names these results."""
    from pymacro101.models.countries import _cycles

    grew, gap = _cycles()
    bad, up = gap <= -2, grew > 0
    assert (int(bad.loc[2021].sum()), int((bad & up).loc[2021].sum()), bad.shape[1]) == (56, 53, 127)
    assert round(100 * (bad & up).sum().sum() / bad.sum().sum()) == 68
    assert int(bad["Egypt"].sum()) == 13 and up["Egypt"].all()
    japan = {bend: pm.cycle(country="Japan").change(bend=bend).data.gap for bend in (0, 1, 2, 3, 4, 5)}
    assert [round(japan[b].iloc[-4]) for b in (0, 2)] == [-17, -3]
    assert all(-6.1 < x.iloc[-15] < -3.4 for x in japan.values())  # 2009, with every trend
    output = pm.data("output").query("country == 'Japan'").set_index("year").output
    middle = {y: 100 * (output[y] / output.loc[y - 3 : y + 3].mean() - 1) for y in (2007, 2009, 2020)}
    assert [round(x, 1) for x in middle.values()] == [2.9, -4.5, -3.4]
    assert round(100 * (output[2007] / output.loc[2004:2007].mean() - 1), 1) == 2.2
    island = pm.learn.model("trend = 704.5 \n x = -2 \n u* = 5 \n Y = trend × (1 + x / 100) \n u = u* − x / 2")
    assert island.change(x=2)["u"] == 4 and island.change(trend=634)["u"] == 6
    assert pm.cycle(x=-3).simulate(years=1).data["Y"][1] < 684 < pm.cycle(x=-2.9).simulate(years=1).data["Y"][1]
