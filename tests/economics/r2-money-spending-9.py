# level 3 | Chapter 8 | pm.cycle() | plot("path"), step by step
def test_steps_at_an_unemployment_rate_of_zero():
    from economics_harness import pm, steps
    assert len(steps(pm.cycle().plot(), {"x": 2.0, "u*": 1.0})) > 1
    assert len(steps(pm.cycle(rest=1).plot(), {"x": 4.0, "u*": 5.0})) < 2  # on the way, the rate would be below zero
