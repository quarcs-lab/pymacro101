# level 2 | Chapter 13 | pm.debt() | plot("lenders"), and "starts", "forces", "units" with i = base + fear debt
import sys; None
from economics_harness import *
def test_savings_do_not_earn_less_than_nothing():
    d = 0.5
    for _ in range(80): d += (0.02 + 0.04 * max(d, 0) - 0.05) * d - 0.04
    g = pm.debt().plot("lenders")
    assert abs(python_values(g, [{"deficit": -0.04}], 80)[0][80]["debt"] - d) < 1e-6  # −1.169
