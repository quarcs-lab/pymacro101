# level 3 | Chapter 7 | pm.budget(), pm.money() | step by step, slider output growth
def test_no_new_goods_when_output_shrinks():
    from economics_harness import pm, steps
    for m in (pm.budget(), pm.money()):
        told = " ".join(s["text"] for s in steps(m.plot(), {"output growth": -5.0}))
        assert "ewer new goods" not in told
    assert "slow prices down" not in " ".join(s["text"] for s in steps(pm.money().plot(), {"output growth": 8.0}))
