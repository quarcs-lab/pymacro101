# level 1 | Chapter 4 | pm.saving(), pm.learn.model(...) | plot(x="k", y="y"), first step
import sys, re; None
from economics_harness import *
def test_first_step_names_only_letters_that_move_the_curve():
    for g in (pm.saving().plot(x='k', y='y'), pm.learn.model('A = 2\ns = 0.2\nd = 0.1\nk = 1\ny = A k^(1/3)\nΔk = s y - d k').plot(x='k', y='y')):
        said = re.search(r'A change of ([^.]*) moves the whole', g.steps[0]['text']); assert said and set(re.findall(r'\w+', said[1])) <= {'A'}, g.steps[0]['text']
