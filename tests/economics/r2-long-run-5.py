# level 2 | Chapter 4 | pm.saving(), pm.jobs() | plot(x="s", y="y*"), plot(x="s", y="k*"), plot(x="s", y="u*"), plot(x="f", y="u*")
from economics_harness import *
def test_resting_curve_is_no_way():
    for g, now in ((pm.saving().plot(x="s", y="y*"), {"s": .3}), (pm.jobs().plot(x="s", y="u*"), {"s": .02})):
        t = text(g, now) + " ".join(s["name"] + s["text"] for s in steps(g, now))
        assert "ovement along" not in t and "point moves along" not in t, t
