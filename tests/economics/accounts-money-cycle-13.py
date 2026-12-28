# level 2 | Chapter 7 | pm.budget() | plot("inflation"), right side
def test_accounts_money_cycle_13():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.budget().plot(); d, l = drawn(g, {"ΔB": 15.0})
    top = max(t["base"][0] + t["y"][0] for t in d if t["type"] == "bar" and t.get("hovertemplate"))
    notes = " ".join(str(a.get("text")) for a in l["annotations"])
    assert abs(top - 20) < 1e-9 or "out of use" in notes or "spending" in notes, top
    box = [s for s in l["shapes"] if s["visible"]][0]; assert (box["y0"], box["y1"]) == (20, 30) and "taken out of use: 10" in notes and l["yaxis2"]["range"][1] > 30
    assert not [s for s in drawn(g)[1]["shapes"] if s["visible"]]
