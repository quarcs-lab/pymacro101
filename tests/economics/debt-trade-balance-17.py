# level 2 | Chapter 13 | pm.debt(debt=0) | plot("units")
import sys; None
from economics_harness import *
def test_units_without_a_debt():
    assert "units" in text(pm.debt(debt=0).plot("units"))
    assert "−2.1 times" not in text(pm.debt(debt=-0.2).plot("units"))
def test_the_start_is_told_as_it_is():
    assert "Today, it owes nothing" in text(pm.debt(debt=0).plot("units"))
    assert "Today, it has savings of 20 percent" in text(pm.debt(debt=-0.2).plot("units"))
