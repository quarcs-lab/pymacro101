# level 2 | Chapter 12 | pm.shocks() | plot("world"), notebook Section 10
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_question_about_2022():
    from economics_harness import lesson
    cells = json.load(open(lesson("when-a-shock-hits")))["cells"]
    assert not any("look at 2020 and at 2022. Which letter arrived in each year?" in "".join(c["source"]) for c in cells)
