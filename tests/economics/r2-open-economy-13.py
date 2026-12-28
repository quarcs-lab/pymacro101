# level 3 | Chapter 15 | pm.currency() | plot("bill"), note below the graph
from economics_harness import *
def test_note_for_low_rates():
    s = str(pm.currency(foreign=2).plot("bill")._picture.source)
    assert "climbs back slowly, so the help" not in s
