# level 3 | Chapter 2 | pm.accounts() | plot("counts")
def test_accounts_money_cycle_26():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.accounts().plot("counts"); t = T(g._picture.subtitle)
    assert "makes" in t or "made" in t
