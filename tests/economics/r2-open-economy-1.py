# level 1 | Chapter 13 | pm.debt() | plot("path"), step "At once"
from economics_harness import *
def test_zero_deficit():
    t = steps(pm.debt().plot(), {"deficit": 0.0})[1]["text"]
    assert "goes from 0.01 to 0" in t and "takes in more than it spends" not in t
    assert "takes in more than it spends" in steps(pm.debt().plot(), {"deficit": -0.01})[1]["text"]
