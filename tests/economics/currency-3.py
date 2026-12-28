# level 2 | Chapter 15 | pm.currency() | plot("box")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_an_empty_box_has_the_right_reason():
    g = pm.currency().plot("box")
    said = plain(text(g, {"speed": 0.0, "calm": -1.0}))
    assert "100 notes and not 100" not in said and "0 percent too expensive" not in said
    assert "so it looked safe" not in plain(text(g, {"calm": -20.0}))
    assert "From the start, the island bought more than it sold" in said
    assert "too expensive" in plain(text(g, {"calm": 0.0})) and "so it looked safe" not in plain(text(g, {"calm": 0.0}))
