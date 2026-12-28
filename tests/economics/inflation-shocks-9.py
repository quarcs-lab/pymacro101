# level 2 | Chapter 11 | pm.inflation() | plot("lines")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_path_and_question_of_the_lines():
    g = pm.inflation(x=-2).plot("lines")
    assert "or does the whole line move" not in clean(g.text), clean(g.text)
    from pymacro101._look import ALONG
    data, _ = drawn(g, {}, 2)
    for t in data:                                      # an orange segment has to lie on the line of year 1 or of year 2
        if t.get("line", {}).get("color") == ALONG and len(t["x"]) > 1:
            for x0, x1, p0, p1 in zip(t["x"], t["x"][1:], t["y"], t["y"][1:]):
                x, p = (x0 + x1) / 2, (p0 + p1) / 2
                assert abs(x1 - x0) + abs(p1 - p0) < 1e-9 or min(abs(p - 2 - x / 2), abs(p - 1 - x / 2)) < 1e-9, (x, p)
