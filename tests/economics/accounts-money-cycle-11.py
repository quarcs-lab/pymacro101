# level 2 | Chapter 7 | pm.budget() | plot("inflation"), step by step
def test_accounts_money_cycle_11():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    s = " ".join(T(s["text"]) for s in steps(pm.budget().plot(), {"V": 8.0}))
    assert "61.8 percent" in s and ("two islands" in s or "jump" in s)
