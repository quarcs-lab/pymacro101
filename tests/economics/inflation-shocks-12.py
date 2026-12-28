# level 2 | Chapter 12 | pm.shocks() | plot("rate")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_question_about_a_rate_that_goes_up():
    for island in (pm.shocks(m=2, e=3), pm.shocks(e=-3)):
        g = island.plot("rate"); y = python_values(g, [{}], 2)[0]
        assert y[2]["i"] < y[1]["i"]
        assert "still go up" not in clean(g.text), clean(g.text)
