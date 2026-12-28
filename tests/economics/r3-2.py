# level 3 | Chapter 16 | pm.economy() | island["Y"] beside .table()
from economics_harness import *
def test_one_output_for_one_island():
    for m in (pm.economy(start=5), pm.economy(A=1.1), pm.economy().change(e=3)):
        d = m.table().data; shown = d.loc["Y"].iloc[-1]
        assert abs(m["Y"] - shown) < 1e-6 * shown, (m["Y"], shown)
