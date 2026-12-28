# level 2 | Chapter 16 | pm.economy(e=3) | table(), solve(), steps(), compare() with a shock
import sys, re; None
from economics_harness import *
def test_the_table_shows_a_year_that_exists():
    m = pm.economy(e=3); years = m.simulate(years=3).data['Y']; shown = float(m.table('Y').data['now'].iloc[0]) if hasattr(m.table('Y'), 'data') else m.solve().data['now']['Y']
    assert min(abs(shown - y) for y in years) < 0.01, (shown, list(years))
