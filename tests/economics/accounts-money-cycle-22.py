# level 2 | Chapter 7 | pm.money(country="Bolivia") | plot("path")
def test_accounts_money_cycle_22():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.money(country="Bolivia").plot(); t = T(text(g, None, 1986 - 1980))
    assert "In 1986" in t
    assert "People spent their money faster, so V went up." not in t or "timing" in t
    t = T(text(g, None, 1984 - 1980)); assert "V changed by less" not in t and "timing" in t
    assert "timing" not in T(text(g, None, 1989 - 1980))
