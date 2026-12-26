"""The production model: both groups of functions against known answers, and against each other."""

import numpy as np
import plotly.graph_objects as go
import pytest

import pymacro101 as pm

ONE = "A = 2\nk = 8\ny = A k^(1/3)\nr = 1/3 × y / k\nw = 2/3 × y"
WHOLE = "A = 2\nK = 800\nL = 100\nY = A K^(1/3) L^(2/3)\nr = 1/3 × Y / K\nw = 2/3 × Y / L\nk = K / L\ny = Y / L\nw L + r K = Y"


@pytest.fixture
def islandia():
    return pm.production(A=2, K=800, L=100)


@pytest.fixture
def mainland():
    return pm.production(A=6, k=64, name="Mainland")


def test_known_answers(islandia, mainland):
    assert (islandia.Y, islandia.k, islandia.y) == (400, 8, 4)
    assert islandia.r == pytest.approx(1 / 6)
    assert islandia.w == pytest.approx(8 / 3)
    assert islandia.w * islandia.L + islandia.r * islandia.K == pytest.approx(400)
    assert mainland.y == 24
    assert pm.production(A=2, K=8, L=8).Y == 16
    assert pm.production(A=2, K=64, L=8).Y == 32
    assert [pm.production(A=2, k=k).y for k in (1, 8, 27)] == [2, 4, 6]


def test_the_two_groups_give_the_same_numbers(islandia):
    for text, fast in ((ONE, pm.production(A=2, k=8)), (WHOLE, islandia)):
        typed = pm.learn.production(text)
        for letter in typed._letters():
            assert typed[letter] == pytest.approx(fast[letter], rel=1e-9)
        for change in ({"A": 6}, {"A": 0.5}):
            for letter in ("y", "r", "w"):
                assert typed.change(**change)[letter] == pytest.approx(fast.change(**change)[letter], rel=1e-9)


def test_the_simulation_group_can_become_a_typed_model(islandia):
    for fast in (islandia, pm.production(A=3, k=5), pm.production(country="India")):
        typed = pm.learn.production(repr(fast.equations()), name=fast.name)
        for letter in fast._letters():
            assert typed[letter] == pytest.approx(fast[letter], rel=1e-9)


def test_the_two_groups_draw_the_same_graph(islandia):
    pairs = [
        (pm.learn.production(ONE).plot(x="k", y="y"), pm.production(A=2, k=8).plot()),
        (pm.learn.production(ONE).plot(), pm.production(A=2, k=8).plot()),
        (pm.learn.production(ONE).change("k = 64").plot(), pm.production(A=2, k=8).change(k=64).plot()),
        (pm.learn.production(WHOLE).plot(x="K", y="Y"), islandia.plot("output")),
        (pm.learn.production(WHOLE).plot("markets"), islandia.plot("markets")),
        (pm.learn.production(WHOLE).plot("shares"), islandia.plot("shares")),
        (pm.learn.production(WHOLE).plot("extra"), islandia.plot("extra")),
    ]
    for one, two in pairs:
        assert one.figure.to_plotly_json() == two.figure.to_plotly_json()
        assert one.text == two.text


def test_check_separates_a_new_idea_from_a_mistake():
    good = pm.learn.production(ONE).check()
    assert good.good and repr(good).count("is right") == 3
    other = pm.learn.production("A = 2\nk = 8\ny = A k^(1/2)").check()
    assert not other.good
    assert "y = A k^(1/2) gives y = 5.66" in repr(other) and "y = A k^(1/3), which gives y = 4" in repr(other)
    assert "try something new" in repr(other)
    assert other.plot().text == "With k = 8, your equation gives y = 5.66, and the library gives y = 4."


def test_change_leaves_the_first_economy_alone(islandia):
    richer = islandia.change(k=64)
    assert (richer.y, islandia.y) == (8, 4)
    assert richer.name == "Islandia, k = 64"
    assert islandia.change(L=200).k == 4
    assert pytest.approx(634.9604, abs=1e-4) == islandia.change(L=200).Y


def test_compare_two_economies(islandia, mainland):
    row = mainland.compare(islandia).data.loc["Islandia"]
    assert row.tolist() == [6, 3, 2]


def test_simulate_many_values():
    table = pm.production(A=2, k=8).simulate(k=[1, 8, 27]).data
    assert table.y.tolist() == [2, 4, 6]
    assert table.index.name == "k"


def test_real_countries():
    d = pm.data("production")
    assert len(d) == 148
    assert (np.cbrt(d.k) > d.y * (1 + 1e-9)).sum() == 142
    usa = pm.production(country="United States")
    gaps = usa.compare("Poland", "Brazil", "India").data
    assert gaps["income gap"].round(1).tolist() == [1.9, 3.9, 8.1]
    assert gaps["from productivity"].round(1).tolist() == [1.4, 2.7, 4.4]
    product = gaps["from productivity"] * gaps["from tools"]
    np.testing.assert_allclose(product, gaps["income gap"])
    assert pm.production(country="ind").name == "India"


def test_every_graph_can_be_drawn(islandia, mainland):
    usa = pm.production(country="United States")
    graphs = [islandia.plot(g) for g in ("income", "output", "extra", "markets", "shares")]
    graphs += [usa.plot("world"), usa.compare("India").plot(), usa.compare("India", "Peru").plot()]
    graphs += [mainland.compare(islandia).plot(), islandia.simulate(k=[1, 8]).plot("w"), islandia.solve().plot()]
    for graph in graphs:
        assert isinstance(graph.figure, go.Figure) and len(graph.figure.data) > 0


def test_the_library_says_what_it_filled_in():
    assert "You did not give k, so Islandia has k = 8" in repr(pm.production(A=2))
    assert "did not give" not in repr(pm.production(A=2, k=8))


def test_a_change_shows_the_start_and_says_what_it_means(islandia):
    table = islandia.change(k=64).solve().data
    assert table.loc["y"].tolist() == ["income per person", 4, 8]
    assert "With 8 times the number of tools, Islandia has twice the income per person." in repr(islandia.change(k=64))


def test_a_country_has_no_rent_and_no_wage():
    assert pm.production(country="Bolivia").solve().data.index.tolist() == ["A", "k", "y"]


@pytest.mark.parametrize(
    "call, words",
    [
        (lambda: pm.production(A=-1, k=8), "larger than zero"),
        (lambda: pm.production(A="two", k=8), "without quotation marks"),
        (lambda: pm.production(A=2, k="8"), "without quotation marks"),
        (lambda: pm.production(A=2, k=8).plot("extra"), "needs the letters"),
        (lambda: pm.production(A=2, k=8).plot(sliders=["B"]), "no slider"),
        (lambda: pm.production(A=2, k=8, K=800), "not both"),
        (lambda: pm.production(A=2, K=800), "number of people"),
        (lambda: pm.production(A=2, k=8).change(B=3), "You can change"),
        (lambda: pm.production(A=2, k=8).change(L=3), "describes one person"),
        (lambda: pm.production(A=2, k=8).plot("incme"), "Did you mean 'income'"),
        (lambda: pm.production(country="Japan", other="Japan"), "Both countries are Japan"),
        (lambda: pm.production(other="Japan"), "come together"),
        (lambda: pm.production(country="Brasil"), "Did you mean 'Brazil'"),
        (lambda: pm.production(country="Venezuela"), "left out"),
        (lambda: pm.production(A=2, k=8).simulate(years=10), "no time"),
        (lambda: pm.production(A=2, k=8).simulate(k=8), "square brackets"),
        (lambda: pm.production(country="India").compare(pm.production(A=2, k=8)), "United States"),
        (lambda: pm.data("pen"), "Did you mean 'penn'"),
        (lambda: pm.learn.production("A = 2\nk = 8"), "no equation"),
        (lambda: pm.learn.production("k = 8\ny = k"), "needs the numbers"),
    ],
)
def test_mistakes_get_a_clear_message(call, words):
    with pytest.raises(ValueError, match=words):
        call()


def test_data_carries_its_source():
    assert "Feenstra" in pm.data("penn").attrs["source"]
    assert len(pm.data()) == 12


def test_save_for_print(tmp_path):
    pytest.importorskip("kaleido")
    pytest.importorskip("cairosvg")
    try:
        file = pm.save(pm.production(A=2, k=8).plot(), tmp_path / "graph.pdf")
    except RuntimeError as problem:
        pytest.skip(str(problem))
    assert file.read_bytes()[:4] == b"%PDF"
