# level 3 | Chapter 9 | pm.spending(R=[...]) | plot("years")
def test_a_visitor_without_shocks():
    from economics_harness import pm
    assert "the shocks do not go together" not in pm.spending(R=[2, 3, 1]).plot().text
