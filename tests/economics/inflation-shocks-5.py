# level 2 | Chapter 12 | pm.shocks() | plot("diagram"), step by step
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_steps_say_that_they_are_one_year():
    says = " ".join(clean(s["name"] + ". " + s["text"]) for s in steps(pm.shocks(e=3).plot(), {}))
    assert re.search("order of the explanation|not of time|not time|in the same year|at the same time", says), says[:300]
