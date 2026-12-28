# level 3 | Chapter 16 | pm.economy(surprises=7) | plot("players"), pass on
import sys, re; None
from economics_harness import *
def test_words_know_that_cheap_fuel_passes():
    g = pm.economy(surprises=7).plot('players'); a, b = (re.search(r'cancels it\. (.*?)On average', text(g, {'pass': p}))[1] for p in (0.0, 1.0)); assert a != b, b
