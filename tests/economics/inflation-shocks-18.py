# level 2 | Chapter 12 | pm.shocks(m=-0.5) | plot("diagram"), plot("path"), plot("banks")
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_runaway_inflation_has_its_own_words():
    try: says = clean(pm.shocks(m=-0.5, e=3).plot().text)
    except ValueError: return
    assert "still 3,145,730" not in says and "gains 6,291,450" not in says, says
