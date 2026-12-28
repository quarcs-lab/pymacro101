# level 3 | Chapter 7 | pm.money() | plot("path")
def test_accounts_money_cycle_28():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.money().plot(); t = T(text(g, {"money growth": -5.0, "output growth": -5.0}))
    assert "stand still" in t and "new goods" not in t
