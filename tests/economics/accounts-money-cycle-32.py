# level 3 | Chapter 8 | pm.cycle(start=100) | plot("path"), step by step
def test_accounts_money_cycle_32():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    s = " ".join(T(s["text"]) for s in steps(pm.cycle(start=100).plot(), {"x": -2.4}))
    assert "output is 101, as before" not in s
    assert "output is 100.5, almost as before" in s
    big = " ".join(T(s["text"]) for s in steps(pm.cycle().plot(), {"x": -2.2})); assert "output is 689, almost as before" in big
