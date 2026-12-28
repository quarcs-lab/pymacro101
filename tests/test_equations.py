"""Reading, calculating, and writing equations in normal mathematics."""

import math

import pytest

import pymacro101 as pm
from pymacro101 import _equations as eq
from pymacro101._equations import EquationError

# standard equations of a first course, and one result of each model
READS = [
    ("C = 60\nI = 20\nG = 18\nNX = 2\nY = C + I + G + NX", "Y", 100),
    ("A = 2\nK = 800\nL = 100\nY = A K^(1/3) L^(2/3)\nMPK = 1/3 × Y / K", "MPK", 1 / 6),
    ("A1 = 6\nA2 = 2\nk1 = 64\nk2 = 8\ngap = (A1 / A2) × (k1 / k2)^(1/3)", "gap", 6),
    ("A = 2\ns = 0.2\nd = 0.1\nk* = (s A / d)^(3/2)", "k*", 8),
    ("k = 1\nk* = 8\nd = 0.1\ng = d ((k*/k)^(2/3) − 1)", "g", 0.3),
    ("M = 100\nV = 4\nY = 200\nP = ?\nM V = P Y", "P", 2),
    ("i = 5\nπ = 2\nR = ?\ni = R + π", "R", 3),
    ("w = ?\ndemand = 200 − 20 w\nsupply = 20 + 10 w\ndemand = supply", "w", 6),
    ("Y = 98\npotential Y = 100\nx = (Y − potential Y) / potential Y", "x", -0.02),
    ("past pi = 2\nv = 1/2\nx = 2\ne = 0\npi = past pi + v x + e", "π", 3),
    ("b = 2\nm = 1/2\nv = 1\ntarget = 2\ne = 2\npast π = 2\nx = − b m (π − target)\nπ = past π + v x + e", "π", 3),
    ("P = 100\nforeign P = 10000\nE = ?\nE × P = foreign P", "E", 100),
    ("assets = 50\nreturn = 0.04\nNX = 2\nnew assets = (1 + return) × assets + NX", "new assets", 54),
    ("ℓ = 0.05\nz = 2\ny = z (1 − ℓ)", "y", 1.9),
    ("k = 9\ny = √k + sqrt(k) + max(k, 1)", "y", 15),
    ("k = 3\ny = 2k² + −k", "y", 15),
]

# what a student types by mistake, and a word of the message
MISTAKES = [
    ("k = 8\ny = k^1/3", "two things"),
    ("k = 8\ny = k**(1/3)", "with ^"),
    ("A = 2\nk = 8\ny = Ak^(1/3)", "put a space between them: A k"),
    ("A = 2\nk = 8\ny = A K", "Did you mean k"),
    ("A = 2\ny = A k", "Add a line such as k"),
    ("K = 2,700", "2700"),
    ("k = 2\ny = 1/2k", "two things"),
    ("k = 2\ny = 2\nz = 1/k y", "two things"),
    ("k = 2\ny = k 3", "×"),
    ("k = 2\ny = (k + 1", "missing"),
    ("k = 2\ny = k + 1)", "too many"),
    ("k = 2\ny = k +", "missing"),
    ("y 2", "one ="),
    ("a = b = 2", "one ="),
    ("y = 5%", "percentage"),
    ("k = 1\nk = 2", "already has a line"),
    ("k = 4\ny = k^2^3", "two things"),
    ("k = 2\nk* = 3\nz = k* k", "two things"),
    ("k = 2\nΔk = 1\ny = Δ", "Δ needs a letter"),
    ("a = 0\ny = 1/a", "divides by zero"),
    ("a = −1\ny = a^(1/2)", "does not exist"),
    ("y = 9^(9^(9^9))", "too large"),
    ("P = ?", "No equation"),
    ("P = ?\nR = ?\nP + R = 3", "unknown letters"),
    ("w = 2\nL = 10\nY = 30\nw L = Y", "does not hold"),
    ("past x = 2\ny = past x", "needs an equation"),
    ("", "empty"),
]

ATTACKS = [
    "x = __import__('os').system('echo hi')",
    "x = open('a')",
    "x = [1][0]",
    "x = (lambda: 1)()",
    "x = 'a' × 9",
    "A = 1\nx = " + "(" * 500 + "A" + ")" * 500,
    "x = " + "1+" * 4000 + "1",
    "x = " + "1+" * 2000 + "1",
    "x = " + "-" * 3000 + "1",
]


@pytest.mark.parametrize("text, letter, value", READS)
def test_reads_and_calculates(text, letter, value):
    assert pm.learn.model(text)[letter] == pytest.approx(value)


@pytest.mark.parametrize("text, letter, value", READS)
def test_writes_the_same_model_again(text, letter, value):
    first = pm.learn.model(text)
    again = pm.learn.model(repr(first.equations()))
    assert again[letter] == pytest.approx(value)
    assert repr(again.equations()) == repr(first.equations())
    assert first.equations()._repr_latex_().count("{") == first.equations()._repr_latex_().count("}")


@pytest.mark.parametrize("text, letter, value", READS)
def test_python_gives_the_same_result(text, letter, value):
    pytest.importorskip("scipy")
    made = pm.learn.model(text)
    space: dict = {}
    exec(repr(made.python(years=1)), space)  # the program of the library, not the text of a student
    expected = made.simulate(years=1).data[letter].iloc[-1] if eq.moves(made._lines) else value
    assert space[eq._write_name(letter, "python")] == pytest.approx(expected)


@pytest.mark.parametrize("text, words", MISTAKES)
def test_mistakes_get_a_clear_message(text, words):
    with pytest.raises(EquationError, match=".*" + words.replace("^", r"\^").replace("(", r"\(")) as problem:
        pm.learn.model(text)
    assert len(str(problem.value)) < 400


@pytest.mark.parametrize("text", ATTACKS)
def test_text_never_runs_as_a_program(text):
    with pytest.raises(EquationError):
        pm.learn.model(text)


def test_order_of_the_lines_does_not_matter():
    assert pm.learn.model("y = A k^(1/3)\nk = 8\nA = 2").y == pytest.approx(4)


def test_latex():
    latex = pm.learn.model("A = 2\nK = 8\nL = 8\nY = A K^(1/3) L^(2/3)\nr = 1/3 × Y / K").equations()._repr_latex_()
    assert r"Y &= A\, K^{1/3}\, L^{2/3}" in latex
    assert r"r &= \frac{1}{3} \times \frac{Y}{K}" in latex


def test_a_model_with_time():
    text = "A = 2\ns = 0.2\nd = 0.1\nk = 1\ny = A k^(1/3)\nΔk = s y − d k"
    path = pm.learn.model(text).simulate(years=50).data
    k = 1.0
    for _ in range(50):
        k = k + 0.2 * 2 * k ** (1 / 3) - 0.1 * k
    assert path.k[50] == pytest.approx(k)
    space: dict = {}
    exec(repr(pm.learn.model(text).python(years=50)), space)
    assert space["k"] == pytest.approx(k)


def test_a_shock_for_one_year():
    text = "b = 2\nm = 1/2\nv = 1\ntarget = 2\ne = 0\npast π = 2\nx = −b m (π − target)\nπ = past π + v x + e"
    path = pm.learn.model(text).simulate(years=4, e={1: 2}).data
    assert path["π"].tolist() == pytest.approx([2, 3, 2.5, 2.25, 2.125])
    assert path["x"].tolist() == pytest.approx([0, -1, -0.5, -0.25, -0.125])


def test_two_answers_are_never_chosen_silently():
    text = "A = 2\ns = 0.2\nd = 0.1\nk = {}\ns A k^(1/3) = d k"
    with pytest.raises(EquationError, match="More than one answer"):
        pm.learn.model("x = ?\nx^2 = 4")
    assert pm.learn.model("x = ? near 5\nx^2 = 4").x == pytest.approx(2)
    assert pm.learn.model(text.format("? near 5")).k == pytest.approx(8)


def test_a_fraction_stays_a_fraction():
    made = pm.learn.model("g = 1/3\nA = 8\ny = A^g")
    assert "g = 1/3" in repr(made.equations())
    assert "g = 0.5" in repr(made.change(g=0.5).equations())


def test_steps_put_the_numbers_in():
    assert repr(pm.learn.model("A = 2\nk = 8\ny = A k^(1/3)").steps()) == "y = A k^(1/3) = 2 × 8^(1/3) = 4"


def test_change_an_equation_or_a_number():
    first = pm.learn.model("A = 2\nk = 16\ny = A k^(1/3)")
    assert first.change("y = A k^(1/2)").y == pytest.approx(8)
    assert first.change("k = 8").y == first.change(k=8).y == pytest.approx(4)
    assert first.y == pytest.approx(2 * math.cbrt(16) if hasattr(math, "cbrt") else 2 * 16 ** (1 / 3))


def test_fractions_and_several_lines_in_one_row():
    model = pm.learn.model("A = 2, k = 8; y = A k^⅓ # income")
    assert model.y == 2 * 8 ** (1 / 3) or model.y == 4
    assert model.meaning["y"] == "income"
    assert pm.learn.model("v = ½ \n x = 4 \n z = v x").z == 2
