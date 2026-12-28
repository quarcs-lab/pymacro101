# level 2 | Chapter 7 | pm.budget() | plot(x="V", y="π")
def test_accounts_money_cycle_14():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.budget().plot(x="V", y="π"); v = python_values(g, [{"T": 0.0, "V": 6.0}])[0][0]["π"]
    assert not v < -100, v
    assert "no answer" in T(text(g, {"T": 0.0, "V": 6.0})) and steps(g, {"T": 0.0, "V": 6.0}) == []
    assert python_values(g, [{"T": 0.0, "V": 4.9}])[0][0]["π"] > 4000
