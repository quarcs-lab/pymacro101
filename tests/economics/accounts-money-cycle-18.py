# level 2 | Chapter 8 | pm.cycle(x=[4, 4]) | plot("path")
def test_accounts_money_cycle_18():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.cycle(x=[4, 4]).plot(); y = [r["Y"] for r in python_values(g, [{}], 4)[0]]
    assert y[3] < y[2]
    assert "falls in no year" not in T(g.text)
    assert "it falls in 1 year. Nothing is lost, because output is never below its trend." in T(g.text)
