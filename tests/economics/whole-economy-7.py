# level 1 | Chapter 4 | pm.saving(), pm.learn.model(...) | plot(x="k", y="y") after a move of s or d
import sys, re; None
from economics_harness import *
def test_saving_does_not_move_the_production_curve():
    m = pm.learn.model('A = 2\ns = 0.2\nd = 0.1\nk = 1\ny = A k^(1/3)\nΔk = s y - d k')
    for g in (m.change(s=0.3).plot(x='k', y='y'), pm.saving().change(s=0.3).plot(x='k', y='y')): assert 'whole curve moves' not in g.text, g.text
