# level 3 | Chapter 13 | pm.debt() | plot("starts")
from economics_harness import *
def test_savings_are_not_owed():
    t = text(pm.debt().plot("starts"), {"deficit": -0.04})
    assert "owes −" not in t and "savings of 198.6" in t
