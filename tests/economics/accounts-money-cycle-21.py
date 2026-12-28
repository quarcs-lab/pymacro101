# level 2 | Chapter 7 | pm.money(money=3) | plot("path")
def test_accounts_money_cycle_21():
    import sys, re, warnings; warnings.filterwarnings('ignore'); None
    from economics_harness import pm, moved, drawn, steps, text, python_values, REPO
    T = lambda s: re.sub('<[^>]+>', '', str(s))
    g = pm.money(money=3).plot(); t = T(g.text)
    assert "fall by 0 percent" not in t
    assert "stand still" in t and "Which growth of money keeps prices still" not in t
    for now in ({"money growth": 0.0, "output growth": -5.0}, {"money growth": -5.0, "output growth": 0.0}):  # no new money, or no new goods
        first = T(steps(pm.money(money=now["money growth"], output=now["output growth"]).plot(), {})[0]["text"]); assert "new money" not in first and "new goods" not in first
