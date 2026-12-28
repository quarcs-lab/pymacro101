# level 3 | Chapter 15 | pm.balance() | plot("tariff")
import sys; None
from economics_harness import *
def test_both_changed():
    assert "did not change" not in text(pm.balance().plot("tariff"), {"I": 160.0, "C": 400.0})
    assert "did not change" in text(pm.balance().plot("tariff"), {"cut": 20.0})
