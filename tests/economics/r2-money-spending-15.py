# level 3 | Chapter 7 | pm.loan(), pm.policy() | the first question under the graph
def test_first_questions_fit_the_numbers():
    from economics_harness import pm
    assert "by surprise: move π to 7" not in pm.loan(expected=7).plot().text
    assert "brings output back to normal" not in pm.policy(b=0).plot().text
    assert "brings output back to normal" not in pm.policy(inflation=-3).plot().text  # this needs a rate below zero
    assert "largest bad shock that the bank can undo" not in pm.policy(inflation=-3).plot("room").text
