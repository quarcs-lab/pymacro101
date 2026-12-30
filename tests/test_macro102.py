"""The library draws the model graphs of Macro 102 again, with the numbers of the originals.

Macro 102 is "Intermediate Macroeconomics: An Interactive Python Approach".
Each case compares two positions of the slider in that book.
"""

import pytest

import pymacro101 as pm


def path(model, letter, years):
    return model.simulate(years=years).data[letter].tolist()


def near(value, tol):
    return pytest.approx(value, abs=tol)


@pytest.mark.parametrize(("n", "last", "doubling"), [(0.02, 47.99, 35.0), (0.025, 80.2, 28.1)])
def test_3_4_steady_growth(n, last, doubling):
    model = pm.learn.model(f"n = {n}, L = 6 \n ΔL = n L \n doubling = ln(2) / ln(1 + n)")
    assert path(model, "L", 105)[-1] == near(last, 0.01) and model["doubling"] == near(doubling, 0.05)


@pytest.mark.parametrize(("L", "extra1", "at10"), [(64, 4.16, 34.47), (112, 6.04, 50.06)])
def test_4_1_more_machines(L, extra1, at10):
    y = {K: pm.production(A=1, K=K, L=L)["Y"] for K in (1, 2, 10)}
    assert y[2] - y[1] == near(extra1, 0.01) and y[10] == near(at10, 0.01)


@pytest.mark.parametrize(("K", "r", "w"), [(1, 0.333, 0.667), (2, 0.210, 0.840)])
def test_4_2_rent_and_wage(K, r, w):
    model = pm.production(A=1, K=K, L=1)
    assert (model["r"], model["w"]) == (near(r, 0.001), near(w, 0.001))


@pytest.mark.parametrize(("s", "rest", "gain", "eaten"), [(0.4, 8.0, 0.287, 1.20), (0.6, 14.70, 0.565, None), (0.7, None, None, 0.79)])  # fmt: skip
def test_5_1_and_5_2_the_saving_diagram(s, rest, gain, eaten):
    model = pm.saving(A=1, s=s, d=0.1, k=2.7)
    assert rest is None or (model["k*"], model["Δk"]) == (near(rest, 0.005), near(gain, 0.001))
    assert eaten is None or model["c*"] == near(eaten, 0.005)


@pytest.mark.parametrize(("s", "y", "first"), [(0.6, 2.449, 1.6), (0.8, 2.828, 3.2)])
def test_5_5_more_saving(s, y, first):
    model = pm.saving(A=1, s=0.4, d=0.1, k=8).change(s=s)
    years = path(model, "y", 1)
    assert model["y*"] == near(y, 0.001) and 100 * (years[1] / years[0] - 1) == near(first, 0.06)


@pytest.mark.parametrize(("d", "k", "y"), [(0.15, 4.355, 1.633), (0.2, 2.828, 1.414)])
def test_5_6_and_5_7_machines_wear_out_faster(d, k, y):
    model = pm.saving(A=1, s=0.4, d=d, k=8)
    assert (model["k*"], model["y*"]) == (near(k, 0.001), near(y, 0.001))


@pytest.mark.parametrize(("left", "y0", "year", "at2065"), [(0.5, 1.587, 43, 1.966), (0.1, 0.9283, 54, 1.927)])
def test_5_12_and_5_13_a_disaster(left, y0, year, at2065):
    years = path(pm.saving(A=1, s=0.4, d=0.1, k=8 * left), "y", 85)
    assert years[0] == near(y0, 0.001) and years[35] == near(at2065, 0.001)
    assert next(t for t, y in enumerate(years) if y >= 0.99 * 2) == year


@pytest.mark.parametrize(("share", "drop", "ratio"), [(0.35, -33.0, 2.93), (0.75, -74.2, 1.78)])
def test_6_4_more_people_do_research(share, drop, ratio):
    start = pm.ideas(share=0.03, z=1, n=0.05, power=0.6, L=100, A=60)  # A grows by 5 percent a year from the start
    more = start.change(share=share)
    assert 100 * (more["y"] / start["y"] - 1) == near(drop, 0.05)
    assert path(more, "y", 600)[-1] / path(start, "y", 600)[-1] == near(ratio, 0.01)


@pytest.mark.parametrize(("fall", "w", "L", "stuck", "without"), [(20, 45, 35, 25, 20), (40, 35, 25, 5, 40)])
def test_7_5_and_7_6_fewer_jobs(fall, w, L, stuck, without):
    model = pm.labor(demand=100, supply=-10, c=1, h=1)
    assert (model["w"], model["L"]) == (55, 45)
    free = model.change(demand=100 - fall)
    assert (free["w"], free["L"]) == (w, L)
    fixed = pm.labor(demand=100 - fall, supply=-10, c=1, h=1, floor=55)
    assert (fixed["w"], fixed["L"], fixed["without a job"]) == (55, stuck, without)


@pytest.mark.parametrize(("f", "rest", "at30"), [(0.2, 4.8, 4.766), (0.5, 2.0, 1.961)])
def test_7_unemployment(f, rest, at30):
    model = pm.jobs(s=0.01, f=f, u=10)
    assert model["u*"] == near(rest, 0.05) and path(model, "u", 30)[-1] == near(at30, 0.001)


@pytest.mark.parametrize(("R", "a", "x"), [(6, 0, -2), (8, 0, -6), (5, 2, 2), (5, 4, 4)])
def test_11_3_and_11_4_spending(R, a, x):
    assert pm.spending(R=R, a=a, b=2, r=5)["x"] == x


@pytest.mark.parametrize(("i", "R", "x", "change"), [(7, 5, 0, 0), (9, 7, -4, -2)])
def test_12_1_the_chain(i, R, x, change):
    model = pm.policy(i=i, inflation=2, r=5)
    assert (model["R"], model["x"]) == (R, x)
    assert pm.inflation(x=x, v=0.5, start=2)["π"] - 2 == change


@pytest.mark.parametrize(("a", "R"), [(-2, 4), (-1, 4.5)])
def test_12_5_the_central_bank_answers(a, R):
    assert pm.policy(i=7, inflation=2, a=a, r=5)["x"] == a
    assert pm.policy(i=R + 2, inflation=2, a=a, r=5)["x"] == 0


@pytest.mark.parametrize(("years", "end"), [(5, 5), (8, 2)])
def test_12_12_the_cost_of_lower_inflation(years, end):
    text = pm.inflation(start=10, x=-2, years=years).plot().text
    assert f"inflation ends at {end} percent" in text and f"shortfall is {2 * years} percentage-point year" in text


@pytest.mark.parametrize(("v", "π1", "x1", "total"), [(1, 3, -1, 2), (2, 2.667, -0.6667, 1)])
def test_13_9_a_price_shock(v, π1, x1, total):
    model = pm.shocks(e=2, v=v, m=0.5, b=2)
    assert (model["π"], model["x"]) == (near(π1, 0.001), near(x1, 0.001))
    unit = "percentage-point year" if total == 1 else "percentage-point years"
    assert f"the cumulative shortfall is {total} {unit}." in model.plot().text


@pytest.mark.parametrize(("m", "π1", "x1"), [(0.5, 3, -1), (2, 2.4, -1.6)])
def test_13_11_a_lower_target(m, π1, x1):
    model = pm.shocks(v=1, m=m, target=4, start=4).change(target=2)
    table = model.simulate(years=20).data
    assert table["x"].sum() == near(-2, 0.01) and table["π"].iloc[-1] == near(2, 0.001)
    assert (model["π"], model["x"]) == (near(π1, 0.001), near(x1, 0.001))


@pytest.mark.parametrize(("years", "at10"), [(9, 2.998), (12, 3.998)])
def test_13_15_a_demand_shock(years, at10):
    graph = pm.shocks(a=2, years=years, v=1, m=0.5, b=2).plot("path")
    line = next(t for t in graph.figure.data if list(t.y)[:2] == [2, 3])
    assert list(line.y)[10] == near(at10, 0.001) and list(line.y)[20] == near(2, 0.01)
