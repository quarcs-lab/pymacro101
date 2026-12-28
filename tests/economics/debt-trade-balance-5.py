# level 1 | Chapter 14 | pm.balance(I=175) | plot("loan")
import sys; None
from economics_harness import *
def test_the_loan_costs_22_units_and_not_28():
    import json; from pathlib import Path
    debt, interest = 21.0, 0.0
    for _ in range(2): interest += 0.04 * max(debt, 0); debt = 1.04 * debt - 14
    assert abs(21 + interest - 22.1536) < 1e-9 and debt < -5
    from economics_harness import lesson
    cells = json.loads(lesson("what-can-an-island-sell").read_text())["cells"]
    assert "28 units of goods, more than the 21 that it got, because lenders want interest" not in "".join("".join(c["source"]) for c in cells)
