# level 1 | Chapter 7 | pm.loan(country="Türkiye") | plot("path")
def test_accounts_money_cycle_6():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.loan(country="Türkiye").plot(); all_ = T(g._picture.subtitle) + T(g._picture.source) + T(g.text)
    assert "26.3 percent less" in all_
    assert "short cut" in all_ or "/ (1 + π" in all_
