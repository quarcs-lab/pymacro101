# level 1 | Chapter 7 | pm.budget() | plot("inflation")
def test_accounts_money_cycle_3():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.budget().plot(); t = T(text(g, {"G": 10.0}))
    assert "19.1 percent" in t
    assert "out of use" in t or "fewer coins" in t
    for T_, dB, growth, right in ((15.0, 5.0, 3.0, "and the island makes more goods, so prices fall by 2.9 percent"), (15.0, 5.0, 0.0, "prices stand still"), (15.0, 5.0, -5.0, "fewer goods, so prices rise by 5.3 percent"), (16.0, 4.5, -5.0, "output shrinks more, so prices rise")):
        t = T(text(g, {"T": T_, "ΔB": dB, "output growth": growth})); assert right in t, t
