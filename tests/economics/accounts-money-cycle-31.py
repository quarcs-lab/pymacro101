# level 3 | Chapter 8 | pm.cycle(x=[-6, -6]) | plot("path")
def test_accounts_money_cycle_31():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.cycle(x=[-6, -6]).plot()
    assert "without a gap below −3 that has the same cumulative shortfall" not in T(g.text)
    assert "without a gap below −3 that has the same cumulative shortfall" in T(pm.cycle(x=[-2, -4, -2]).plot().text)
    assert "without a gap below −3 that has the same cumulative shortfall" not in T(pm.cycle(x=[3, 3]).plot().text)
