"""The student can predict before opening an explanation, in both notebook and site sources."""

import re
import sys
from pathlib import Path

import pytest

import pymacro101 as pm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from build_notebook import NOTEBOOKS  # noqa: E402
from build_site import hide_answers  # noqa: E402
from lesson_text import OPEN, TRANSFER, answer_boxes  # noqa: E402


@pytest.mark.parametrize("name", NOTEBOOKS)
def test_answers_are_closed_and_predictions_stay_outside_them(name):
    assert name in TRANSFER
    words = [c for c in NOTEBOOKS[name] if isinstance(c, str)]
    assert any(OPEN in c for c in words)
    for cell in words:
        assert cell.count("<details") == cell.count("</details>"), name
        assert not re.search(r"<details[^>]*\bopen\b", cell)
        for answer in re.findall(r'<details class="pm-answer">(.*?)</details>', cell, re.S):
            assert "**Predict" not in answer
            assert "My prediction" not in answer
            assert not re.search(r"^## ", answer, re.M)
        visible = re.sub(r"<details.*?</details>", "", cell, flags=re.S)
        if "**Predict:" in visible:
            assert "My prediction" in visible
    assert "Explain a new case" in words[-1]
    assert 'class="pm-instructor"' in words[-1]


def test_next_question_and_code_introduction_are_not_hidden_with_the_answer():
    text = "**What happened?** First answer.\n\nMore explanation.\n\n**Predict:** A new case.\n\nThe next graph is below:"
    made = answer_boxes(text, code_follows=True, record=True)
    answer, after = made.split("</details>")
    assert "More explanation." in answer
    assert "Predict" in after and "My prediction" in after and "The next graph" in after
    assert made.count("<details") == 1


def test_site_keeps_markdown_inside_a_single_disclosure():
    notebook = answer_boxes("**What happened?** Some **important** words.\n\n**Predict:** Next?", True)
    page = hide_answers(notebook, True)
    assert page.count('<details class="pm-answer">') == 1
    assert "```{=html}\n</details>\n```" in page
    assert "Some **important** words." in page


@pytest.mark.parametrize("name", NOTEBOOKS)
def test_no_closed_answer_ends_with_the_words_for_the_next_cell(name):
    """A student who does not open the answer still reads what the next cell is about."""
    for cell in (c for c in NOTEBOOKS[name] if isinstance(c, str)):
        for answer in re.findall(r'<details class="pm-answer">(.*?)</details>', cell, re.S):
            last = answer.strip().split("\n\n")[-1]
            assert not re.search(r":$|[Ii]n the next graph|^(Here (is|are|you)|One last question|You can write|Now all)", last), last[-90:]


def test_numbers_that_the_lessons_tell_without_a_graph():
    """The lesson on prices names the middle of all changes, which is not the change of the middle."""
    from pymacro101.models.realprices import WAVE, _cycles, _wave

    rates = _wave(WAVE)
    changes = rates.loc[2023] - rates.loc[2022]
    assert (len(changes), round(changes.median(), 2)) == (117, -1.25)
    assert round(_cycles()[1].loc[2023][rates.columns].median(), 1) == -0.7
    # the exercise on net exports: the sum gives more output, and the model gives fewer new tools
    assert "410" in pm.accounts(C=240, I=80, G=72, exports=80, imports=72).change(exports=90).plot().text
    model = pm.learn.model("Y = 400 \n share = 0.6 \n G = 72 \n NX = 8 \n C = share Y \n I = Y - C - G - NX")
    assert (model["I"], model.change(NX=18)["I"]) == (80, 70)
