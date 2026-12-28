# level 2 | Chapter 9 | pm.spending(b=0) | plot("saving"), step by step
def test_saving_steps_without_an_answer_of_firms():
    from economics_harness import pm, steps
    told = " ".join(s["name"] + ". " + s["text"] for s in steps(pm.spending(b=0).plot("saving"), {"R": 3}))
    assert "Firms make less" not in told and "shifts down by 0" not in told and "Goods stay in the stores" not in told
