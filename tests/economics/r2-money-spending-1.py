# level 1 | Chapter 10 | pm.policy() | plot("curves"), step by step
def test_people_change_or_do_not_change_what_they_expect():
    from economics_harness import pm, steps
    g = pm.policy(a=-2).plot()
    told = " ".join(s["text"] for s in steps(g, {"i": 3, "expected π": 0}))
    assert "expected π goes from 2 to 0" in told
    assert "do not change so quickly what they expect" not in told
