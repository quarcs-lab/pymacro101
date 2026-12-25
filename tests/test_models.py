"""The models of the long run and of the short run give the answers that you can find with a pencil."""

import pytest

import pymacro101 as pm


def end(model, letter, years, plan=None):
    return float(model.simulate(years=years, **(plan or {})).table[letter].iloc[-1])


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
    assert end(more, "y", 19) < end(now, "y", 19) and end(more, "y", 21) > end(now, "y", 21)
    assert end(more, "y", 900) / end(now, "y", 900) == near(1.19, 0.01)


def test_debt():
    assert end(pm.debt(), "debt", 900) == near(0.5)
    assert "goes to 0.5" in pm.debt().plot().text
    assert "does not stop" in pm.debt(i=0.05, g=0.03).plot().text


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
    assert "The gap is closed" in pm.policy().change(a=-2, i=3).plot().text and graph
    assert pm.policy(a=-10, i=0)["x"] == near(-2)
    assert min(next(s for s in graph._picture.sliders if s["letter"] == "i")["values"]) == 0


def test_inflation():
    assert "inflation in year 9 is 4 instead of 2" in pm.inflation(e=2).plot().text
    for x, years in ((-8, 1), (-2, 4)):
        assert "inflation in year 9 is 2 instead of 6" in pm.inflation(start=6, x=x, years=years).plot().text


@pytest.mark.parametrize(
    ("shock", "m", "π", "x"),
    [({"e": 3}, 0.5, 4, -2), ({"e": 3}, 2, 3, -4), ({"a": -3}, 0.5, 1, -2), ({"a": -3}, 2, 1.5, -1)],
)
def test_shocks(shock, m, π, x):
    hit = pm.shocks(m=m, **shock)
    assert (hit["π"], hit["x"]) == (near(π), near(x))
    text = hit.plot().text
    assert f"Year 1: π = {π} and x = {str(x).replace('-', '−')}." in text
    if "e" in shock:
        assert "add up to −6." in text


def test_the_table_and_the_graph_tell_the_same_story():
    table = pm.shocks(e=3).simulate(years=5).table
    assert table["π"].tolist()[:2] == [2, 4] and table["π"].iloc[-1] < 2.6
    table = pm.inflation(start=6, x=-2, years=4).simulate(years=9).table
    assert table["π"].tolist() == [6, 5, 4, 3, 2, 2, 2, 2, 2, 2]


def test_a_shock_starts_from_a_calm_island():
    assert "instead of 0" in pm.shocks(e=3).plot().text and "instead of 0" in pm.inflation(e=2).plot().text
    assert "instead of" not in pm.shocks().plot().text


TYPED = {
    "saving": "A = 2, s = 0.2, d = 0.1, k = 8 \n y = A k^(1/3) \n Δk = s y - d k",
    "ideas": "share = 0.05, z = 0.2, n = 0.01, L = 1000, A = 1000 \n ΔA = z × share × L \n ΔL = n L \n y = A^(1/3) (1 - share)",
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
    for letter in typed.solve().table.index:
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
        table = model.simulate(years=5).table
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
    table = pm.shocks(v=1, target=4, start=4).change(target=2).simulate(years=20).table
    assert table["π"].tolist()[:2] == [4, 3] and table["x"].sum() == near(-2)
