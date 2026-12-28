# level 3 | Chapter 10 | pm.policy() | plot("parts")
def test_title_and_question_of_the_parts_agree():
    from economics_harness import pm
    g = pm.policy(a=1, i=6).plot("parts")
    assert not ("makes room" in g.title and "fills the hole" in g.text)
    assert "fills the hole" not in pm.policy(i=5).plot("parts").text
