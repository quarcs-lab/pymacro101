# level 2 | Chapter 7 | pm.budget() | plot("inflation"), step by step
def test_accounts_money_cycle_10():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    for start, now in ((dict(T=25), 8.0), (dict(loans=5), 8.0)):
        s = " ".join(T(s["text"]) for s in steps(pm.budget(**start).plot(), {"V": now})[1:])
        assert not ("larger part of all coins" in s and "higher everywhere else" in s and ("Inflation falls" in s or "Inflation stays" in s)), s[-90:]
