# level 2 | Chapter 7 | pm.loan() | plot("goods")
def test_accounts_money_cycle_7():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.loan().plot(); all_ = T(g._picture.subtitle) + T(g._picture.source or "") + T(g.text) + (pm.loan.__doc__ or "")
    assert "≈" in all_ or "short cut" in all_
