# level 1 | Chapter 7 | pm.budget() | plot("inflation"), step by step
def test_accounts_money_cycle_4():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.budget().plot(); now = {"G": 10.0}; d, _ = drawn(g, now)
    curve = [t for t in d if t.get("mode") == "lines" and len(t["x"]) > 20][-1]; dot = [t for t in d if t["type"] == "scatter" and len(t["x"]) == 1][-1]
    assert any("Movement along" in s["name"] for s in steps(g, now)) and dot["x"][0] == -5
    assert min(curve["x"]) <= -5, "the point moves along a curve that is not drawn there"
