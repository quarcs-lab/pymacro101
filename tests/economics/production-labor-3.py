# level 1 | Chapter 3 | pm.production(A=2, K=800, L=100) | plot("markets")
import sys; None
from economics_harness import *
def test_markets_notes_agree_with_numbers():
    say = lambda t: re.sub('<[^>]+>', '', str(t))
    g = pm.production(A=2, K=800, L=100).plot('markets')
    for now in ({'K': 1650, 'L': 400}, {'K': 1600, 'L': 200}, {'A': 4, 'K': 1600}):
        n = g._state.now | now; r = n['A'] * (n['L'] / n['K']) ** (2 / 3) / 3
        assert r > 0.1666  # the rent does not fall
        assert 'Tools are less scarce, so each one earns less' not in say(text(g, now)), now
    fewer = say(text(g, {'K': 1650, 'L': 400})); more = say(text(g, {'K': 800, 'L': 50})), say(text(g, {'K': 1600, 'L': 100}))
    assert 'Each person now has fewer tools' in fewer and all('Tools are less scarce' in t or 'People are scarcer' in t for t in more)
