# level 2 | Chapter 6 | pm.labor() | plot("market"), step "Movement along both lines"
import sys; None
from economics_harness import *
def test_floor_arrow_stays_on_the_demand_line():
    h = moved(pm.labor().plot(), {'demand': 110, 'floor': 9.6})
    assert h.model['L'] == 0 if hasattr(h, 'model') else True
    for one in h._walk():
        if one['step']['kind'] == 'along' and 'both lines' in str(one['name']):
            t = one['scene'].resolve(one['step']['add'][0])
            assert abs(t['x'][-1] - (110 - 20 * t['y'][-1])) < 0.5, (t['x'], t['y'])
    assert not any('People with a job earn' in str(s['text']) for s in h.steps)
