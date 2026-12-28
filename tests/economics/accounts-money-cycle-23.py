# level 2 | Chapter 2 | pm.accounts() | plot("world")
def test_accounts_money_cycle_23():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.accounts().plot("world", country="India"); t = T(g._picture.source) + T(g.text)
    assert "of each year" in t or "over the years" in t
