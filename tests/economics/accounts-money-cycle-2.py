# level 1 | Chapter 2 | pm.accounts(country="Bolivia") | plot("parts")
def test_accounts_money_cycle_2():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.accounts(country="Bolivia").plot(); t = T(text(g, {"C": 80.0}))
    assert "In 2023, people in Bolivia buy 80 percent" not in t
    t = T(text(g, {"C": 80.0, "I": 8.0})); assert "In 2023" not in t and "add up to about 100" in t
    for one in g._picture.places["list"][::9]:  # the numbers of another country are a fact again
        assert "any more" not in T(text(g, one["numbers"]))
