# level 1 | Chapter 3 | pm.production() | plot("world"), page of the website
import sys; None
from economics_harness import *
def test_world_page_says_above():
    d = pm.data('production'); above = int((d.k ** (1 / 3) > d.y + 1e-9).sum()); assert above > len(d) / 2
    text = (REPO / 'tools/site_content.py').read_text()
    assert 'Most real countries lie below the line' not in text
