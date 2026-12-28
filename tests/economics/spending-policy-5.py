# level 2 | Chapter 9 | pm.spending() | plot("parts"), plot("saving"), plot("projects")
import sys; None; from economics_harness import *; import pymacro101 as pm
def test_questions_fit_the_numbers():
    m = pm.spending(b=3); g = m.plot('parts')
    if 'The output gap is the same' in g.text:
        R = float(re.search(r'Move R to (\d+(?:\.\d+)?)', g.text)[1]); f = -float(re.search(r'families to −(\d+(?:\.\d+)?)', g.text)[1])
        a, b = (python_values(g, [n])[0][0]['x'] for n in ({'R': R}, {'families': f}))
        assert abs(a - b) < 1e-9, (a, b)
    assert 'Move R to 3: firms want fewer' not in pm.spending(R=4, r=4).plot('saving').text
