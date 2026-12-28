# level 2 | Chapter 8 | pm.cycle() | plot("gaps") and plot("world") with the tick at trend
def test_accounts_money_cycle_19():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.cycle().plot("gaps"); t = T(g._picture.source) + T(g.text) + T(g._picture.subtitle)
    assert "estimate" in t or "guess" in t
