# level 2 | Chapter 7 | pm.budget() | plot(x="G", y="π"), plot(x="T", y="π"), plot(x="ΔB", y="π"), step by step, slider V
def test_V_turns_the_curve_of_the_budget():
    from economics_harness import pm, steps
    m = pm.budget(loans=5)
    low = [m.change(G=15, V=v)["π"] for v in (4, 8)]; high = [m.change(G=25, V=v)["π"] for v in (4, 8)]
    assert low[1] < low[0] and high[1] > high[0]
    told = " ".join(s["text"] for s in steps(m.plot(x="G", y="π"), {"V": 8}))
    assert "at every G" not in told
    told = " ".join(s["text"] for s in steps(pm.budget().plot(x="ΔB", y="π"), {"V": 3.0}))  # both curves meet at the right end
    assert "at every ΔB" not in told
