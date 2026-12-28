# level 2 | Chapter 16 | pm.economy() | .table() of an island that is not a change of another one
from economics_harness import *
def test_table_is_a_year_of_the_island():
    for new in ({"start": 5}, {"A": 1.1}):
        i = pm.economy(**new); y = i.table().data["value"]["Y"]
        years = list(i.simulate(years=2).data["Y"])
        assert min(abs(y - w) for w in years) < 0.01, (new, y, years)
