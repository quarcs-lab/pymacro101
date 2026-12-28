# level 3 | Chapter 7 | pm.budget() | plot("inflation")
def test_accounts_money_cycle_36():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.budget().plot(); d, l = drawn(g, {"G": 39.0}); y = [t for t in d if t["type"] == "scatter" and len(t["x"]) == 1][-1]["y"][0]
    assert y <= l["yaxis"]["range"][1] or "above the picture" in T(text(g, {"G": 39.0})), y
    assert "above the picture" in " ".join(T(s["text"]) for s in steps(g, {"G": 39.0})) and "above the picture" not in T(text(g, {"G": 30.0}))
