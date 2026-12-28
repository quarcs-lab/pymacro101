# level 2 | Chapter 7 | pm.money() | plot(x="M", y="P"), and pm.cycle().plot(x="x", y="Y")
def test_accounts_money_cycle_15():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.money().plot(x="M", y="P"); t = T(text(g, {"money growth": 50.0}))
    assert "stays at 2" in t and "whole curve moves" not in t
    t = T(text(g, {"money growth": 50.0, "M": 400.0})); assert "The curve stays." in t and "moves too" not in t
    assert "whole curve" in T(text(g, {"V": 6.0})) and "A change of V or Y shifts or turns the whole curve. A change of money growth or output growth leaves the curve where it is." in T(steps(g, {})[0]["text"])
