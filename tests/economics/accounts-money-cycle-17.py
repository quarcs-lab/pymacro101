# level 2 | Chapter 8 | pm.cycle() | plot("path") and plot("map")
def test_accounts_money_cycle_17():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    for g, now in ((pm.cycle().plot(), {"x": 8.0, "u*": 0.0}), (pm.cycle().plot("map"), {"i": 0.0, "a": 4.0})):
        t = T(text(g, now)); assert not re.search(r"to −[14]( percent|,)", t) or "cannot" in t, t
