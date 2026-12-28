# level 3 | Chapter 10 | pm.policy() | plot("room")
def test_no_gap_to_close_without_a_shock():
    from economics_harness import pm
    assert "For a shock of 0" not in pm.policy().plot("room").text
