# level 3 | Chapter 15 | pm.balance() | plot("uses")
import sys; None
from economics_harness import *
def test_the_assumption_about_a_tax_is_said():
    said = text(pm.balance().plot("uses"), {"T": 60.0})
    assert "consume as before" in said
