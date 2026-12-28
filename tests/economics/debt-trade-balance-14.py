# level 2 | Chapter 13 | pm.debt() and pm.learn.debt | plot("path"), plot("starts")
import sys; None
from economics_harness import *
def test_equal_rates_and_no_repayment():
    g = pm.debt().plot("path")
    for now in ({"i": 0.05, "deficit": -0.01}, {"i": 0.06, "deficit": -0.01}):
        v = python_values(g, [now])[0][0]; assert v["i"] * v["debt"] + v["deficit"] > 0  # it borrows
        assert "pays back enough" not in text(g, now)
    assert "Interest grows faster" not in text(g, {"i": 0.05, "deficit": -0.01})
    assert "pays just enough" not in text(g, {"i": 0.05, "deficit": 0.0})
