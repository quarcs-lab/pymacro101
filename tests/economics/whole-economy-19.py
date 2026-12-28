# level 2 | Chapter 16 | pm.economy(country="South Korea", since=1998, a=-7, premium=4) | plot("path")
import sys, re; None
from economics_harness import *
def test_the_slider_reaches_the_number_of_the_notebook():
    g = pm.economy(country='South Korea', since=1998, a=-7, premium=4).plot()
    from economics_harness import lesson
    nb = json.loads(lesson("run-the-whole-economy").read_text()); s = ' '.join(''.join(c['source']) for c in nb['cells'])
    asked = re.search(r'move \*\*e\*\* to (\d+), and tick \*\*trust', s); assert not asked or sliders(g)['e'][-1] >= float(asked[1])
