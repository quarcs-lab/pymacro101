# level 2 | Chapter 7 | pm.money() | plot("path"), step by step
def test_accounts_money_cycle_20():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    s = " ".join(T(s["text"]) for s in steps(pm.money().plot(), {"V": 8.0}))
    assert "The same money buys more" not in s
