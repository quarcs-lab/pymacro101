# level 3 | Chapter 6 | pm.jobs(u=5) | plot("path"), step "Start"
import sys; None
from economics_harness import *
def test_jobs_path_at_rest():
    assert 'comes closer' not in str(pm.jobs(u=5).plot().steps[0]['text'])
