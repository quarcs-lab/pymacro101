# level 2 | Chapter 13 | pm.debt() | plot("path"), plot("starts"), plot("lenders")
import sys; None
from economics_harness import *
def test_interest_is_not_the_interest_rate():
    v = python_values(pm.debt().plot("units"), [{}], 1)[0]
    assert v[1]["B"] / v[0]["B"] > v[1]["Y"] / v[0]["Y"]  # interest = i B grows faster than output
    g = pm.debt().plot("path")
    assert "Output grows faster than interest." not in text(g) and "Interest grows as fast" not in text(g, {"i": 0.06})
    assert "Output grows faster than the interest rate." in text(g) and "The interest rate is above the growth of output" in text(g, {"i": 0.06})
