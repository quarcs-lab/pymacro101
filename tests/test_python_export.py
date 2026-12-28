"""The exported program selects the same equilibrium and ends in the same period as the model."""

from types import SimpleNamespace

import pytest

import pymacro101 as pm
from pymacro101 import _equations as eq


@pytest.mark.parametrize("guess, answer", [(-5, -5), (5, 5)])
def test_export_keeps_the_selected_root(guess, answer):
    model = pm.learn.model(f"a = 25\nx = ? near {guess}\nx^2 = a")
    values = {}
    exec(str(model.python()), values)
    assert values["x"] == pytest.approx(answer)


def test_export_finds_the_nonzero_solow_steady_state():
    model = pm.learn.model("A = 2, s = 0.2, d = 0.1\nk = ? near 5\ns A k^(1/3) = d k")
    values = {}
    exec(str(model.python()), values)
    k = values["k"]
    assert k == pytest.approx(8)
    assert 0.2 * 2 * k ** (1 / 3) - 0.1 * k == pytest.approx(0, abs=1e-10)


@pytest.mark.parametrize("success, answer", [(False, 5), (True, 1), (True, float("nan"))])
def test_export_rejects_failed_or_inaccurate_solver_results(monkeypatch, success, answer):
    import numpy as np
    import scipy.optimize

    monkeypatch.setattr(scipy.optimize, "root", lambda *args, **kwargs: SimpleNamespace(success=success, x=np.array([answer])))
    model = pm.learn.model("a = 25\nx = ? near 5\nx^2 = a")
    with pytest.raises(ValueError, match="Could not solve for x"):
        exec(str(model.python()), {})


@pytest.mark.parametrize("make", [pm.saving, pm.money, pm.jobs, pm.inflation, pm.shocks])
@pytest.mark.parametrize("years", [1, 3, 6])
def test_exported_stocks_and_outputs_match_the_same_terminal_period(make, years):
    model = make().change(k=1) if make is pm.saving else make()
    if make in (pm.inflation, pm.shocks):
        model = model.change(e=3)
    values = {}
    exec(str(model.python(years=years)), values)
    expected = model.simulate(years=years).data.iloc[-1]
    for letter in expected.index:
        assert values[eq._write_name(letter, "python")] == pytest.approx(expected[letter], abs=1e-8)


def test_months_and_next_stock_equations_use_the_same_time_convention():
    model = pm.learn.model("k = 1\nnext k = 2 k\ny = 3 k")
    values = {}
    exec(str(model.python(years=3)), values)
    assert (values["k"], values["y"]) == (8, 24)
    jobs = {}
    exec(str(pm.jobs().python(months=3)), jobs)
    assert jobs["u"] == pytest.approx(pm.jobs().simulate(months=3).data["u"].iloc[-1])


@pytest.mark.parametrize("years", [0, -1, 1.5, float("nan")])
def test_export_rejects_invalid_horizons(years):
    with pytest.raises(ValueError, match="whole number"):
        pm.saving().python(years=years)
