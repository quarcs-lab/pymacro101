# level 2 | Chapter 16 | pm.economy(country="Sweden") | plot("path")
import sys, re; None
from economics_harness import *
def test_the_subtitle_tells_which_bank_it_is():
    g = pm.economy(country='Sweden', since=2009).plot(); x = python_values(g, [{'a': -4.0}], 2)[0][1]['x']
    assert abs(x) > 0.01 or 'cancels' in str(g._picture.subtitle), g._picture.subtitle
