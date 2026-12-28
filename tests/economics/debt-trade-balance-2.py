# level 1 | Chapter 14 | pm.trade() | plot("prices")
import sys; None
from economics_harness import *
def test_the_slope_is_one_over_the_price():
    g = pm.trade(p=3).plot("prices")
    line = next(t for t in drawn(g)[0] if "Islandia alone" in str(t.get("hovertemplate")))
    slope = line["y"][1] / line["x"][0]
    assert abs(slope - 1 / 4) < 1e-9  # and the price of a pair is 4
    told = " ".join(s["text"] for s in [*g.steps, *steps(g, {"p": 3.5})])
    assert "slope of each line is a price" not in told and "price is the slope" not in told
