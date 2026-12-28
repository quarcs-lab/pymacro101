# level 3 | Chapter 13 | website, page debt | caption of plot("lenders")
from economics_harness import *
def test_caption_of_nervous_lenders():
    s = (REPO / "tools/site_content.py").read_text()
    assert "tipping point is" not in text(pm.debt().plot("lenders"))
    assert "Now there is a tipping point." not in s
