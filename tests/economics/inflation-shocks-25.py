# level 3 | Chapter 11 | pm.inflation(country="Chile") | plot("wave"), notebook Section 11
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_one_number_for_the_middle_of_2022():
    from economics_harness import lesson
    cells = json.load(open(lesson("when-prices-speed-up")))["cells"]
    assert not any("falls from 7.8 to 3.2 percent" in "".join(c["source"]) for c in cells)
