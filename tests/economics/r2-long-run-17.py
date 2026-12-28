# level 3 | Chapter 5 | pm.ideas() | plot("share"), steps for share and for z = 0
from economics_harness import *
def test_share_steps_are_short():
    for now in ({"share": .1}, {"z": 0.0}):
        n = len(steps(pm.ideas().plot("share"), now)[1]["text"].split()); assert n <= 75, f"{now}: {n} words"
