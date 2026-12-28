# level 1 | Chapter 16 | pm.economy(e=3) | plot("path")
import sys, re; None
from economics_harness import *
def test_the_path_does_not_stay():
    for k in ({'e': 3}, {'e': -4}, {'a': 4}):
        now, old = (pm.economy(**z).simulate(years=40).data['path'] for z in (k, {}))
        assert max(abs(now / old - 1)) < 1e-4 or 'the path stays' not in pm.economy(**k).plot().text
