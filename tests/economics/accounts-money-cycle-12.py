# level 2 | Chapter 7 | pm.budget() | plot("inflation"), step by step
def test_accounts_money_cycle_12():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.budget().plot(); now = {"G": 40.0}
    assert not any("Movement along" in str(s["name"]) for s in steps(g, now)), "movement along the curve to a point that does not exist"
