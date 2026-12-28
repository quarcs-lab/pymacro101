# level 2 | Chapter 13 | pm.debt() | plot("gift")
import sys; None
from economics_harness import *
def test_no_growth_is_not_growth():
    assert "Output grows too" not in text(pm.debt().plot("gift"), {"g": 0.0})
