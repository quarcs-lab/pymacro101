# level 2 | Chapter 5 | pm.ideas() | plot("share")
from economics_harness import *
def test_share_zero_curve():
    g = pm.ideas().plot("share"); now = {"share": 0.0}
    top = max(max(t["y"]) for t in drawn(g, now)[0] if len(t["x"]) > 50 and t["line"]["color"] == "#1d5fb4")
    said_ = text(g, now) + " ".join(s["text"] for s in steps(g, now)); wrong = "The curve of the long run is at zero"
    assert not (top > 6 and wrong in said_), f"the curve reaches {top:.2f}, but the words say it is at zero"
    assert "curve of the long run is at zero" in text(g, {"z": 0.0})
