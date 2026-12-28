# level 2 | Chapter 15 | pm.currency() | plot("prices"), step Start and story
from economics_harness import *
def test_fixed_coin_does_not_come_closer():
    g = pm.currency().plot("prices")
    assert g._state.now["fixed"] == 1
    t = steps(g, {})[0]["text"]
    assert "In the long run, it comes closer" not in t, t
