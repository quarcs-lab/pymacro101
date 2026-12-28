# level 3 | Chapter 7 | pm.loan() | plot("goods"), step by step, slider expected π
def test_length_of_the_step_of_expected_inflation():
    from economics_harness import pm, steps
    assert max(len(s["text"].split()) for s in steps(pm.loan().plot(), {"expected π": 10.6})) <= 65
