# level 2 | Chapter 12 | pm.shocks() | plot(), last step "The years after"
from economics_harness import *
def test_shock_leaves_something():
    s = steps(pm.shocks().plot(), {"e": 3.0, "m": 2.0, "years of a": 8.0})
    assert any("from 3 to 2.33" in i["text"] for i in s)
    assert "nothing behind" not in s[-1]["text"], s[-1]["text"]
