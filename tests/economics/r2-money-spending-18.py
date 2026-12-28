# level 3 | Chapter 8 | pm.cycle() | plot("map")
def test_map_at_a_rate_of_zero():
    from economics_harness import pm, text
    assert "can lower i" not in text(pm.cycle().plot("map"), {"i": 0.0, "a": -4.0, "e": -3.0})
