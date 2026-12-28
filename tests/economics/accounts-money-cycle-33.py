# level 3 | Chapter 8 | pm.cycle() | plot("map")
def test_accounts_money_cycle_33():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.cycle().plot("map")
    assert "in which order" not in T(g.text)
