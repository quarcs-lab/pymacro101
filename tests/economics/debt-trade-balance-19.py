# level 3 | Chapter 13 | pm.debt() | plot("budget")
import sys; None
from economics_harness import *
def test_savings_are_not_a_negative_debt():
    said = text(pm.debt().plot("budget"), {"B": 0.0, "T": 180.0})
    assert "owes −" not in said and "of its debt" not in said
