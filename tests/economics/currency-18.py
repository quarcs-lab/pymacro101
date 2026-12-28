# level 3 | Chapter 15 | pm.currency(fixed=False, foreign=5) | plot("ways")
import sys; None
from economics_harness import *
def plain(x): return re.sub(r"\s+", " ", re.sub("<.*?>", "", str(x)))
def test_the_two_lines_say_what_stays_normal():
    m = pm.currency(fixed=False, foreign=5); g = m.plot("ways")
    x = python_values(g, [{"R": 2.0}])[0][0]["moves"]
    assert abs(x - m["x"]) < 1e-9 or "abroad is normal" in plain(g._picture.source)
