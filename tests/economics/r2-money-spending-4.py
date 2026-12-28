# level 2 | Chapter 7 | pm.budget() | plot(x="T", y="π"), plot(x="G", y="π")
def test_a_point_that_rises_is_on_another_curve():
    from economics_harness import pm, steps, text
    g = pm.budget().plot(x="T", y="π")
    assert "from 21.36 to 29.45" in text(g, {"V": 5})
    assert "curve stays" not in text(g, {"V": 5}) and "does not move" not in text(g, {"V": 5})
    assert "does not move" not in " ".join(s["text"] for s in steps(g, {"V": 5}))
