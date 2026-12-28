# level 2 | Chapter 6 | pm.jobs(country="Brazil") | plot("path") with real data
import sys; None
from economics_harness import *
def test_lowest_year_of_real_unemployment():
    u = pm.data('unemployment')
    for c in ('Brazil', 'United States', 'South Africa', 'Spain', 'Japan'):
        v = u[u.country == c].set_index('year').unemployment
        assert f'was lowest in {v.idxmin()}' in str(pm.jobs(country=c).plot().text), (c, v.idxmin())
