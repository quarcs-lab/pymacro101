# level 3 | Chapter 11 | pm.inflation() and pm.shocks() | inflation plot("trust"); shocks plot("rate")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_direction_of_the_questions():
    assert "come down" not in clean(pm.inflation(start=0).plot("trust").text)
    assert "When do loans really become cheaper?" not in clean(pm.shocks(a=3).plot("rate").text)
