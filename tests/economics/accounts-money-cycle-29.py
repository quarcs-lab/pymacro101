# level 3 | Chapter 7 | pm.money() | plot("world")
def test_accounts_money_cycle_29():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.money().plot("world"); t = T(g._picture.subtitle)
    assert "V stays the same" in t
