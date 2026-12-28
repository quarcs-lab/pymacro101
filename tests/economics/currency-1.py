# level 1 | Chapter 15 | pm.currency() | plot("box")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_a_box_that_is_still_full_in_year_20_is_not_safe_for_ever():
    for now in ({"speed": 0.018}, {"speed": 0.01}, {"speed": 0.0, "calm": -2.0, "box": 100.0}):
        assert "so the bank can keep its promise" not in plain(text(pm.currency().plot("box"), now)), now
    assert "so the bank can keep its promise" in plain(text(pm.currency().plot("box"), {"speed": 0.0}))
