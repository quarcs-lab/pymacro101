# level 3 | Chapter 6 | pm.jobs() | plot("world")
import sys; None
from economics_harness import *
def test_world_of_jobs_names_its_line():
    g = pm.jobs().plot('world'); lines = [t for t in drawn(g)[0] if t.get('mode') == 'lines']
    assert lines and (all(t.get('hovertemplate') for t in lines) or 'line' in str(g.text))
