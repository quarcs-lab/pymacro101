# level 2 | Chapter 8 | pm.cycle() | plot(x="x", y="Y")
def test_accounts_money_cycle_16():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.cycle().plot(x="x", y="Y"); d, _ = drawn(g); y = [t for t in d if len(t["x"]) == 1][-1]["y"][0]
    assert abs(y - 684 * 1.03 * 0.98) < 0.01, y
