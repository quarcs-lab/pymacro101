# level 1 | Chapter 16 | pm.economy(e=3) | plot("path")
import sys, re; None
from economics_harness import *
def test_total_loss_counts_the_lower_path():
    for shock in ({'e': 3}, {'a': -4}, {'a': 4}):
        g = pm.economy(**shock).plot(); now, old = (pm.economy(**k).simulate(years=40).data['Y'] for k in (shock, {}))
        lost = 100 * sum(now / old - 1); said = re.search(r'(above|below) its old path by ([\d.]+) percentage-point', g.text)
        assert said and abs(float(said[2]) * (1 if said[1] == 'above' else -1) - lost) < 0.1, (g.text, lost)
