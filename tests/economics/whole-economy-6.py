# level 1 | Chapter 16 | pm.economy(surprises=7) | plot("players")
import sys, re; None
from economics_harness import *
def test_no_claim_that_the_line_is_a_limit():
    g = pm.economy(surprises=7).plot('players')
    two = lambda now: [float(i) for i in re.search(r'output is ([\d.]+) percent away.*?inflation ([\d.]+) points', text(g, now)).groups()]
    lets, line = two({'pass': 1.0, 'answer': 0.35}), two({'pass': 0.0, 'answer': 0.2})
    from economics_harness import lesson
    nb = json.loads(lesson("run-the-whole-economy").read_text()); words = ' '.join(''.join(c['source']) for c in nb['cells'])
    assert not (lets[0] < line[0] and lets[1] < line[1] and 'A point on the line cannot' in words), (lets, line)
