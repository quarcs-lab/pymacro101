# level 2 | Chapter 7 | pm.loan() | plot("goods")
def test_accounts_money_cycle_8():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.loan().plot(); t = T(text(g, {"expected R": -3.0}))
    assert "48.5 units" in t and "nobody loses" not in t
    t = T(pm.loan(real=5).change(inflation=4).plot().text); assert "51.4 units" in t and "less than agreed" in t and "lender loses" not in t
    s = " ".join(T(s["text"]) for s in steps(g, {"expected R": -3.0, "π": 3.0})); assert "nobody" not in s and "lender loses" not in s
