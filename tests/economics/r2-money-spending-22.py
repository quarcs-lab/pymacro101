# level 3 | Chapter 7 | pm.budget() | plot("inflation"), step by step, slider V
def test_length_of_the_step_of_V():
    from economics_harness import pm, steps
    assert max(len(s["text"].split()) for s in steps(pm.budget().plot(), {"V": 8.0})) <= 65
