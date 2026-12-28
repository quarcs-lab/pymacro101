# level 3 | Chapter 8 | pm.cycle() | .predict(u=...), and plot(x="x", y="u") as it opens
def test_a_prediction_with_a_rate_below_zero():
    from economics_harness import pm
    assert "below zero" in pm.cycle(rest=1).predict(x=4, u=0).text
    assert "below zero" in pm.cycle(rest=0.5, x=4).plot(x="x", y="u").text
