# level 2 | Chapter 7 | pm.budget() | plot("inflation"), step by step, slider V
def test_V_and_the_direction_of_prices():
    from economics_harness import pm, steps
    for m, v in ((pm.budget(loans=4), 1.8), (pm.budget(G=17, V=1, output=8), 2.0), (pm.budget(G=21, T=20, V=1, output=8), 2.0)):
        s = [s for s in steps(m.plot(), {"V": v}) if "V goes from" in s["text"]][0]["text"]
        after = m.change(V=v)["π"]
        assert after < 0
        assert "prices rise faster" not in s and "prices rise more slowly" not in s
