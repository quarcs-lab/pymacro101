# level 1 | Chapter 11 | pm.data("prices") | notebook, Section 14
import sys, re, warnings
warnings.filterwarnings('ignore')
None
from economics_harness import *
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>', '', str(s)))

def test_number_of_countries_in_the_notebook():
    p = pm.data("prices").pivot(index="year", columns="country", values="inflation").loc[[2021, 2022]].dropna(axis=1)
    told = f"{int((p.loc[2022] > p.loc[2021]).sum())} of {p.shape[1]}"
    from economics_harness import lesson
    cells = json.load(open(lesson("when-prices-speed-up")))["cells"]
    assert any("It is " + told in "".join(c["source"]) for c in cells), told
