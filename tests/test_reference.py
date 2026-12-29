"""The notebooks of the reference: each function has one, and the numbers in their answers are right."""

import sys
from pathlib import Path

import pytest

import pymacro101 as pm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import build_reference_notebooks as made  # noqa: E402
from build_site import COMMANDS, functions, slug  # noqa: E402
from reference_content import LEARN, OWN, TRY  # noqa: E402
from site_content import MODELS  # noqa: E402

from pymacro101._model import Model  # noqa: E402


def last(model, letter, **span):
    return model.simulate(**span).data[letter].iloc[-1]


def one(call: str, change: str) -> tuple:
    start = eval(call)  # noqa: S307
    return start, eval(f"start.change({change})", {"start": start})  # noqa: S307


def test_every_function_and_every_command_has_its_own_notebook():
    files = {f.stem for f in (ROOT / "notebooks" / "reference").glob("*.ipynb")}
    assert files == {slug(n) for n in functions()} | {f"command-{c}" for c in COMMANDS} | {f"facts-{n}" for n in pm.facts.__all__}
    public = {n for n in vars(Model) if not n.startswith("_") and callable(getattr(Model, n))}
    assert public - {"solve", "share_limit"} == set(COMMANDS)  # these two are for the graphs, and not for students
    listed = {n for n in functions() if not n.startswith("learn.")}
    assert listed | {"learn", "facts"} == set(pm.__all__)


@pytest.mark.parametrize("name", made.names())
def test_a_notebook_shows_the_function_alone(name):
    rows = made.rows(name)
    code = [r[1] for r in rows if not isinstance(r, str)]
    text = "\n".join(r for r in rows if isinstance(r, str))
    assert rows[0].startswith("# ") and f"reference/{slug(name)}.ipynb" in rows[0]
    plain = name.removeprefix("command.")
    called = f".{plain}(" if name.startswith("command.") else f"pm.{name}("
    assert sum(called in c for c in code) >= 3 or name.startswith("learn.") and called in code[1]
    assert "Your turn" in text and code[-1].startswith("help(pm.")
    assert "—" not in text and len(code) >= 6
    for i, row in enumerate(rows[1:], 1):  # words stand between two cells
        assert isinstance(row, str) or isinstance(rows[i - 1], str), row


def test_the_answers_of_the_models():
    assert set(TRY) == set(MODELS)
    a, b = one("pm.accounts()", TRY["accounts"].change)
    assert a["Y"] == b["Y"] == 400
    a, b = one("pm.production(A=2, k=8)", TRY["production"].change)
    assert (a["y"], b["y"]) == pytest.approx((4, 8))
    a, b = one("pm.growth(1, 3)", TRY["growth"].change)
    assert (last(a, "gap", years=60), last(b, "gap", years=60)) == pytest.approx((3.2, 1.8), abs=0.05)
    a, b = one("pm.saving()", TRY["saving"].change)
    assert (b["y"], last(b, "y", years=20), b["y*"]) == pytest.approx((4, 4.69, 4.90), abs=0.005)
    a, b = one("pm.ideas()", TRY["ideas"].change)
    old, new = a.simulate(years=30).data["y"], b.simulate(years=30).data["y"]
    assert (old[0], new[0]) == pytest.approx((4.75, 4.50)) and new[9] < old[9] and new[10] > old[10]
    a, b = one("pm.jobs(u=5)", TRY["jobs"].change)
    assert (b["u*"], last(b, "u", months=12), a["search"], b["search"]) == pytest.approx(
        (9.5, 8.3, 5.3, 10.5), abs=0.05
    )
    a, b = one("pm.labor()", TRY["labor"].change)
    assert (a["w"], b["w"], a["L"], b["L"], b["without a job"]) == (6, 5, 80, 70, 0)
    a, b = one("pm.money()", TRY["money"].change)
    assert (a["π"], b["π"]) == pytest.approx((1.9, 6.8), abs=0.05)
    a, b = one("pm.loan()", TRY["loan"].change)
    assert (a["R"], b["R"], b["i"]) == (2, -3, 4) and 104 / 1.07 < 100
    a, b = one("pm.budget()", TRY["budget"].change)
    assert (a["π"], b["π"]) == pytest.approx((21, 62), abs=0.5)
    a, b = one("pm.cycle()", TRY["cycle"].change)
    before, after = a.simulate(years=1).data, b.simulate(years=1).data
    assert (
        (before["u"][1], after["u"][1]) == (6, 7)
        and before["Y"][1] > 684
        and after["Y"][1] == pytest.approx(676, abs=0.5)
    )
    a, b = one("pm.spending()", TRY["spending"].change)
    assert (a["x"], b["x"]) == (0, -2)
    a, b = one("pm.policy()", TRY["policy"].change)
    assert b["x"] == -2 and b.change(i=3)["x"] == 0
    a, b = one("pm.inflation()", TRY["inflation"].change)
    assert list(b.simulate(years=9).data["π"])[1:] == pytest.approx([3] * 9)
    a, b = one("pm.shocks()", TRY["shocks"].change)
    years = b.simulate(years=3).data
    assert list(years["π"]) == pytest.approx([2, 4, 3.33, 2.89], abs=0.005) and years["x"][1] == -2
    a, b = one("pm.debt()", TRY["debt"].change)
    assert (last(a, "debt", years=30), last(b, "debt", years=30)) == pytest.approx((0.63, 1.02), abs=0.005)
    a, b = one("pm.trade()", TRY["trade"].change)
    assert (b["price here"], b["price there"], b["fish"] / b["p"], b["foreign shoes"] * b["p"]) == pytest.approx(
        (4, 2, 1.33, 24), abs=0.005
    )
    a, b = one("pm.balance()", TRY["balance"].change)
    assert (a["NX"], b["NX"]) == (14, -6)
    a, b = one("pm.currency()", TRY["currency"].change)
    free = pm.currency(fixed=False).change(foreign=5)
    assert (b["i"], b["x"], free["i"], free["E"]) == pytest.approx((5, -2, 4, 95))
    a, b = one("pm.economy()", TRY["economy"].change)
    ratio = b.simulate(years=100).data["Y"] / a.simulate(years=100).data["Y"]
    assert (ratio[1], ratio[20], ratio[100]) == pytest.approx((1, 1.098, 1.119), abs=0.0005)


@pytest.mark.parametrize("name", TRY)
def test_the_call_with_all_its_numbers_is_the_usual_one(name):
    start = TRY[name].start
    usual = eval(f"pm.{name}({start})").table().data  # noqa: S307
    written = eval(f"pm.{name}({TRY[name].written})").table().data  # noqa: S307
    assert usual.equals(written)


def test_the_answers_of_the_models_that_a_student_types():
    assert set(LEARN) == {n.removeprefix("learn.") for n in functions() if n.startswith("learn.")} - {"model"}
    new = {n: getattr(pm.learn, n)(o.text).change(o.change) for n, o in LEARN.items()}
    assert new["accounts"]["Y"] == 380 and new["production"]["y"] == pytest.approx(8)
    assert last(new["saving"], "y", years=500) == pytest.approx(5.66, abs=0.005)
    grown = new["ideas"].simulate(years=60).data["y"].diff().dropna()
    assert (grown > 0).all() and grown.is_monotonic_decreasing
    assert last(new["jobs"], "u", months=99) == pytest.approx(9.5, abs=0.05)
    assert (new["labor"]["w"], new["labor"]["L"]) == pytest.approx((5, 70))
    assert last(new["money"], "P", years=20) == pytest.approx(2)
    assert new["loan"]["R"] == pytest.approx(-3) and new["budget"]["ΔM"] == pytest.approx(0)
    assert pm.budget(loans=5)["π"] == pytest.approx(-2.9, abs=0.05)
    assert new["cycle"].simulate(years=1).data["u"][1] == 4
    assert new["spending"]["x"] == -2 and (new["policy"]["R"], new["policy"]["x"]) == (1, 0)
    assert list(new["inflation"].simulate(years=3).data["π"]) == pytest.approx([2, 3, 2, 2])
    shock = new["shocks"].simulate(years=1).data
    assert (shock["x"][1], shock["π"][1]) == pytest.approx((-2, 1))
    assert last(new["debt"], "debt", years=30) == pytest.approx(0.37, abs=0.005)
    assert new["trade"]["p"] == new["trade"]["price here"] == 4 and new["balance"]["NX"] == -6
    assert new["currency"]["E"] == pytest.approx(50)
    own = pm.learn.model(OWN.text).change(OWN.change).simulate(years=30).data["y"]
    assert own[13] <= 4 < own[14] and pm.saving(k=1).simulate(years=500).data["y"].iloc[-1] <= 4.0000001


@pytest.mark.parametrize("name", [n for n in LEARN if LEARN[n].wrong])
def test_check_finds_the_mistake(name):
    page, make = LEARN[name], getattr(pm.learn, name)
    assert "≠" not in make(page.text).check().text
    if " => " in page.wrong:
        right, wrong = page.wrong.split(" => ")
        assert page.text.count(right) == 1
        model = make(page.text.replace(right, wrong))
    else:
        model = make(page.text).change(page.wrong)
    assert "≠" in model.check().text


def test_the_second_models():
    stays = pm.learn.labor(LEARN["labor"].more[2])
    assert stays["without a job"] == 30
    fixed = pm.learn.currency(LEARN["currency"].more[2]).change("foreign R = 3")
    assert fixed["x"] == -2 and fixed.change("fixed = 0")["x"] == 1
