# level 2 | Chapter 5 | pm.ideas() | plot("share") after a change of n
from economics_harness import *
def test_growth_words_only_for_n_alone():
    def years(share, z, n, g, T):
        A, L, out = 125.0, 100.0, []
        for _ in range(T + 1): out.append(A ** g * (1 - share)); A, L = A + z * share * L, L * (1 + n)
        return out
    old = years(.05, .5, .02, 1/3, 2000)
    for change, now, p in (({"n": .025}, {"share": .01}, (.01, .5, .025, 1/3)), ({"n": .03}, {"γ": .1}, (.05, .5, .03, .1)), ({"n": .01}, {"share": .2}, (.2, .5, .01, 1/3))):
        new = years(*p, 2000); g0, g1 = old[1] / old[0], new[1] / new[0]; t = text(pm.ideas().change(**change).plot("share"), now)
        if "from now on income grows faster" in t: assert g1 > g0, f"{change} {now}: growth {100*g1-100:.2f} and not {100*g0-100:.2f} percent"
        if "from now on income grows more slowly" in t: assert g1 < g0, f"{change} {now}: growth {100*g1-100:.2f} and not {100*g0-100:.2f} percent"
