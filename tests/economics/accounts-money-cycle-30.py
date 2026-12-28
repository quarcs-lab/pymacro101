# level 3 | Chapter 2 | pm.accounts() | plot("world", country="Denmark")
def test_accounts_money_cycle_30():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.accounts().plot("world", country="Denmark"); t = T(text(g, None, 8))
    assert "In 2008" in t and "gap to the United States was 0.8 times" not in t
