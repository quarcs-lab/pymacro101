# level 2 | Chapter 7 | pm.loan() | plot("goods")
def test_accounts_money_cycle_9():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.loan().plot(); t = T(text(g, {"expected π": -3.0}))
    assert "99 coins" in t and "below zero" in t
    assert "below zero" not in T(text(g, {"expected π": -2.0})), "a rate of zero is not below zero"
