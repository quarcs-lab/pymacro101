# level 1 | Chapter 12 | pm.shocks() | plot("diagram")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_words_about_a_line_in_year_2():
    g = moved(pm.shocks(e=3).plot(), {}, 2)
    says = clean(g._scene.resolve(g._picture.moves)[1]["text"])
    assert not says.startswith("the line moves up"), says     # it falls from 5 to 4 at x = 0
