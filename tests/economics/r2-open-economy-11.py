# level 3 | Chapter 13 | pm.debt() | plot("path"), question at the start
from economics_harness import *
def test_question_can_be_done():
    assert "Move i above g" not in text(pm.debt(debt=1.2, i=0.05, g=0.04).plot())
    assert "Move i above g" in text(pm.debt().plot())
    assert "Move i below g" in text(pm.debt(i=0.1).plot())
