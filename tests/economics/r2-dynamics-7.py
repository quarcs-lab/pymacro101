# level 2 | Chapter 16 | pm.economy() | plot(x="s", y="Y") and every curve of Y, new tools
from economics_harness import *
def test_curve_and_table_agree():
    i = pm.economy().change(e=3); g = i.plot(x="s", y="Y"); y = i.table().data["now"]["Y"]
    said = text(g) + str(g._picture.source) + str(g._picture.subtitle)
    assert f"{y:.2f}" in said or "tools of year 0" in said, (y, said)
