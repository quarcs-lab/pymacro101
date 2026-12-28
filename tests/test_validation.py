"""Changing how a student writes a number must not change its economic domain."""

import pytest

import pymacro101 as pm


@pytest.mark.parametrize(
    "make, letter, wrong",
    [
        (pm.jobs, "f", -0.1),
        (pm.jobs, "f", 0),
        (pm.jobs, "s", -0.1),
        (pm.jobs, "u", 150),
        (pm.saving, "s", 20),
        (pm.saving, "d", -0.1),
        (pm.money, "V", -1),
        (pm.currency, "fixed", 2),
        (pm.production, "A", -2),
    ],
)
def test_constructor_keyword_and_text_changes_reject_the_same_number(make, letter, wrong):
    model = make()
    with pytest.raises(ValueError) as expected:
        make(**{letter: wrong})
    for change in (lambda: model.change(**{letter: wrong}), lambda: model.change(f"{letter} = {wrong}")):
        with pytest.raises(ValueError) as found:
            change()
        assert str(found.value) == str(expected.value)
    assert model._before is None  # a rejected experiment leaves the original economy alone


@pytest.mark.parametrize(
    "make, letter, wrong",
    [(pm.jobs, "f", -0.1), (pm.jobs, "u", 150), (pm.saving, "s", 20), (pm.money, "V", -1)],
)
def test_sweeps_and_scheduled_changes_validate_inputs(make, letter, wrong):
    for values in ([wrong], {1: wrong}):
        with pytest.raises(ValueError):
            make().simulate(**({"years": 3} if isinstance(values, dict) else {}), **{letter: values})


def test_typed_macroeconomic_inputs_keep_their_domains():
    with pytest.raises(ValueError, match="larger than zero"):
        pm.learn.jobs("s = 0.01, f = -0.1, u = 10\nΔu = s (100 - u) - f u")
    with pytest.raises(ValueError, match="For 20 percent, write s=0.2"):
        pm.learn.saving("A = 2, s = 20, d = 0.1, k = 8\ny = A k^(1/3)\nΔk = s y - d k")


@pytest.mark.parametrize(
    "make, letter, value",
    [(pm.debt, "deficit", -0.01), (pm.inflation, "x", -2), (pm.spending, "a", -2), (pm.shocks, "e", -1)],
)
def test_valid_negative_economic_inputs_still_work(make, letter, value):
    expected = make(**{letter: value})
    assert make().change(**{letter: value})[letter] == expected[letter]
    assert make().change(f"{letter} = {value}")[letter] == expected[letter]


def test_generic_equations_keep_unrestricted_letters_and_equation_changes():
    own = pm.learn.model("f = -0.1\nresult = 2 f")
    assert own.change("f = -2").result == -4
    assert own.change(f=-2).result == -4
    assert pm.saving().change("y = A k^(1/2)").y == pytest.approx(2 * 8**0.5)


@pytest.mark.parametrize("graph", ["budget", "units"])
def test_government_savings_remain_valid_net_debt_in_related_graphs(graph):
    saved = pm.debt(debt=-0.2).plot(graph)
    assert saved.figure.data
    assert "savings" in saved.text


def test_equation_check_tries_valid_integer_horizons_instead_of_skipping_every_case():
    wrong = pm.learn.inflation("past π = 2, expected π = 2, x = 0, e = 0, v = 1/2\nπ = expected π + v x + e")
    assert not wrong.check().good
