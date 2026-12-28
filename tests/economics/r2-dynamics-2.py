# level 2 | Chapter 12 | pm.shocks() | plot("loop")
from economics_harness import *
def test_loop_question():
    t = text(pm.shocks(e=3, years=8, m=2).plot("loop"))
    assert "nothing bring" not in t, t
    t = text(pm.shocks(e=3, years=8, m=2.5, v=1.5).plot("loop"))
    p = pm.shocks(e=3, years=8, m=2.5, v=1.5).simulate(years=3).data["π"]
    assert p.iloc[2] - 2 > 0.03 and "so short a time" not in t, t
