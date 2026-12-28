# level 2 | Chapter 11 | pm.inflation() | plot("busy")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_the_rate_falls_first():
    g = pm.inflation().plot("busy"); y = python_values(g, [{}], 3)[0]
    assert y[1]["rate"] < y[0]["rate"] and y[2]["rate"] > y[1]["rate"]
    says = clean(g.text)
    assert "has to raise its rate every year, up to" not in says or "lowers" in says or "from year 2" in says, says
