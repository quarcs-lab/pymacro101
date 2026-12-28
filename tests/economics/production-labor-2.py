# level 1 | Chapter 6 | pm.labor() | plot("market"), page of the website
import sys; None
from economics_harness import *
def test_labor_page_jobs_fall():
    assert pm.labor().change(demand=170)['L'] < pm.labor()['L']  # 70 and 80
    assert 'everybody keeps a job at a lower wage' not in (REPO / 'tools/site_content.py').read_text()
