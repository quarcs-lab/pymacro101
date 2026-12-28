# level 2 | Chapter 4 | pm.saving() | plot("diagram"), steps Year 1 and Year 2
from economics_harness import *
from economics_harness import moved
def test_both_arrows():
    a, b = pm.saving().plot("diagram"), pm.jobs(u=5).plot("diagram")
    for g, now in ((a, {"s": .3}), (a, {"s": .21}), (a, {"A": 3.0}), (a, {"s": .4}), (a, {"d": .2}), (b, {"s": .0125}), (b, {"f": .18})):
        h = moved(g, now)
        for w in h._walk():
            if not w["name"].startswith(("Year ", "Month ")): continue
            data = h._step_picture(w)[0][len(h._picture.data):]
            seen = [t.get("visible", True) is not False for t in data if "arrow" in str(t.get("marker"))]
            assert len(seen) == 2 and len(set(seen)) == 1, f"{now} {w['name']}: arrows seen: {seen}"
