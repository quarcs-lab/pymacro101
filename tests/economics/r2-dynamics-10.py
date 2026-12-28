# level 3 | Chapter 12 | pm.shocks() | plot(), plot("path"), plot("loop"), with b m v of exactly −1
from economics_harness import *
def test_no_balance():
    for more in ({"m": -1}, {"m": -0.5, "v": 1}):
        for name in ("diagram", "loop"):
            try: t = text(pm.shocks(**more).plot(name))
            except Exception as x: t = str(x)
            assert "no balance" in t, (more, name, t)
