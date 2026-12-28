# level 3 | Chapter 15 | pm.currency() | plot("box")
from economics_harness import *
def test_empty_box_that_fills():
    g = pm.currency().plot("box")
    lines = [t["y"] for t in drawn(g, {"box": 0.0})[0] if t.get("type") == "scatter" and len(t["y"]) == 21]
    assert max(lines[-1]) > 30
    assert "empty from the start, so the bank cannot promise anything" not in text(g, {"box": 0.0})
