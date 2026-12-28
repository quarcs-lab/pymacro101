# level 3 | Chapter 3 | pm.production(A=2, K=800, L=100) | plot("shares") and plot("markets") in the notebook
import sys; None
from economics_harness import *
def test_notebook_reason_for_the_shares():
    from economics_harness import lesson
    cells = json.loads(lesson("try-the-production-model").read_text())['cells']
    text_ = ' '.join(''.join(c['source']) for c in cells)
    assert 'the two shares never change. The next graph shows why.' not in text_
