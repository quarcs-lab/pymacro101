# level 2 | Chapter 13 | pm.debt() | plot("lenders")
from economics_harness import *
import re
def test_rate_of_a_saver():
    g = pm.debt(debt=-0.2, deficit=-0.01).plot("lenders")
    assert "Today, lenders ask for 4 percent" in text(g)
    d = -0.2
    for _ in range(80): d += (0.04 - 0.05) * d - 0.01
    assert abs(python_values(g, [{}], 80)[0][-1]["debt"] - d) < 1e-6
