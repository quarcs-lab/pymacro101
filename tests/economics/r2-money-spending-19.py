# level 3 | Chapter 10 | pm.policy() | plot("parts")
def test_new_tools_below_zero():
    from economics_harness import pm, text
    t = text(pm.policy().plot("parts"), {"i": 10.0, "expected π": -2.0, "b": 5.0})
    assert "new tools for −5 percent" not in t or "cannot happen" in t
