# level 2 | Chapter 6 | pm.jobs() | plot("diagram"), last step
import sys; None
from economics_harness import *
def test_jobs_diagram_only_comes_closer():
    g = pm.jobs().plot('diagram')
    u = 10.0
    for _ in range(36): u += 0.01 * (100 - u) - 0.02 * u
    assert abs(u - 100 / 3) > 5  # far from the rest after 36 months
    assert 'arrives at' not in str(steps(g, {'f': 0.02})[-1]['text'])
