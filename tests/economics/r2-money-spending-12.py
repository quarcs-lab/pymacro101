# level 3 | Chapter 10 | pm.policy() | plot("late")
def test_late_help_without_a_shock_or_without_an_answer():
    from economics_harness import pm, text
    g = pm.policy().plot("late")
    assert "The shock is over" not in text(g, {"a": 0.0})
    assert "makes a new gap of 0 percent" not in text(g, {"b": 0.0})
    start = pm.policy(b=0).plot("late").text
    assert not ("no help comes" in start and "better to do nothing" in start)
