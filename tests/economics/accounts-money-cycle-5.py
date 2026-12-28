# level 1 | Chapter 7 | pm.loan() | plot("goods"), step by step
def test_accounts_money_cycle_5():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.loan().plot(); now = {"expected π": 7.0, "π": 7.0}
    assert "nobody loses" in T(text(g, now)) or "agreed" in T(text(g, now))
    assert not any("The lender loses what the borrower gains" in T(s["text"]) for s in steps(g, now))
    last = [T(s["text"]) for s in steps(g, now) if "Movement along" in str(s["name"])][-1]
    assert "both sides get what they agreed on" in last and "loses" not in last
