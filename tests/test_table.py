"""Tables: one look on the screen, in print, and as text."""

import pandas as pd
import pytest

import pymacro101 as pm
from pymacro101._table import _aligned, _latex, _letter
from pymacro101._words import show

ISLAND = "M = 342   # coins\nV = 4   # speed\nY = 684   # output\nP = ?   # price of one unit\nM V = P Y"


def test_table_and_plot_stand_beside_each_other():
    island = pm.saving(k=1)
    path = island.simulate(years=5)
    assert repr(path) == repr(path.table()) == repr(island.table(years=5))
    assert repr(island) == repr(island.table())
    assert repr(island.table(k=[1, 8])) == repr(island.simulate(k=[1, 8]))
    assert isinstance(path.data, pd.DataFrame) and path.data["y"].iloc[0] == 2
    assert "<table" in path._repr_html_()


def test_numbers_below_each_other_have_the_same_decimals():
    assert _aligned([1, 1.3, 1.608]) == ["1.00", "1.30", "1.61"]
    assert _aligned([0.3, 0.3076]) == ["0.300", "0.308"]
    assert _aligned([2, 4]) == ["2", "4"]
    assert _aligned([12, 53311.4]) == ["12", "53,311"]
    assert _aligned([-1, 0.5]) == ["−1.0", "0.5"]
    assert _aligned([1.5, float("nan")]) == ["1.5", ""]
    assert _aligned([0.3, 0.0000942]) == ["0.300", "0.000"]


def test_a_long_table_shows_some_years_and_says_so():
    path = pm.saving(k=1).simulate(years=50)
    assert len(path.data) == 51
    text = repr(path)
    assert "every fifth year" in text and "\n50 " in text and "\n3 " not in text
    assert "\n3 " in repr(path.table(every=1)) and "fifth" not in repr(path.table(every=1))
    assert [row.split()[0] for row in repr(path.table("y", every=20)).splitlines()[2:6]] == ["0", "20", "40", "50"]
    real = repr(pm.jobs(country="Spain"))
    assert "1991" in real and "1995" in real and "2025" in real and "1992" not in real
    with pytest.raises(ValueError, match="every="):
        path.table(every=0)
    with pytest.raises(ValueError, match="Did you mean 'y'"):
        path.table("Y")


def test_a_change_marks_its_rows():
    table = pm.learn.money(ISLAND).change(M=684).table()
    assert table._changed() == [True, False, False, True]
    assert table.latex().count(r"\textbf") == 2 * 4
    assert "font-weight: 700" in table._repr_html_()


def test_letters_look_like_a_book():
    assert "Δ<i>k</i>" in _letter("Δk") and "<i>k</i>*" in _letter("k*")
    assert _letter("without a job") == "Without a job" and _letter("self_employed") == "Self employed"
    assert _latex("Δk") == r"$\Delta k$" and _latex("k*") == "$k^*$" and _latex("π") == r"$\pi$"
    assert _latex("expected π") == r"Expected $\pi$"


def test_the_table_of_a_printed_book(tmp_path):
    path = pm.learn.ideas(
        "share = 0.05, z = 0.5, n = 0.02, L = 100, A = 125\nΔA = z × share × L\nΔL = n L\ny = A^(1/3) (1 - share)"
    ).simulate(years=5)
    latex = pm.save(path, tmp_path / "ideas.tex").read_text(encoding="utf-8")
    assert latex.startswith(r"\begin{tabular}") and latex.rstrip().endswith(r"\end{tabular}")
    assert all(latex.count(rule) == 1 for rule in (r"\toprule", r"\midrule", r"\bottomrule"))
    rows = [r for r in latex.splitlines() if r.endswith(r"\\")]
    assert {r.replace(r" \\ \footnotesize", "").count("&") for r in rows} == {5} and len(rows) == 8
    assert not set("Δπγ−×") & set(latex)
    assert "<table" in pm.save(path, tmp_path / "ideas.html").read_text(encoding="utf-8")
    assert pm.save(pm.saving(), tmp_path / "all.tex").exists()
    with pytest.raises(ValueError, match="printed book"):
        pm.save(path, tmp_path / "ideas.xlsx")


def test_real_data_shows_itself_as_a_table_and_as_a_graph():
    jobs = pm.data("jobs")
    assert "The first 12 of 144 rows" in repr(jobs.table()) and "ALB" not in repr(jobs.table())
    low = jobs.sort_values("unemployment").head(10)
    assert "South Korea" not in repr(low.table()) and "Data: World Development" in low._repr_html_()
    graph = low.plot("unemployment", "self_employed")
    assert [t["name"] for t in graph.figure.to_dict()["data"]] == ["unemployment", "self employed"]
    assert len(pm.data("unemployment").plot("unemployment").figure.data) == 5
    assert "What it holds" in repr(pm.data().table()) or "what it holds" in repr(pm.data().table())
    for wrong, say in (
        (lambda: jobs.plot("income"), "up to 40 countries"),
        (lambda: jobs.head(3).plot("country"), "no numbers in 'country'"),
        (lambda: pm.data("income").plot(), "up to 7 countries"),
    ):
        with pytest.raises(ValueError, match=say):
            wrong()


def test_economies_side_by_side_have_a_graph():
    moves = pm.labor(name="The wage moves").change(demand=170)
    stays = pm.labor(floor=6, name="The wage stays").change(demand=170)
    graph = moves.compare(stays).plot()
    assert "the wage is 5, and 70 people have a job" in graph.text
    assert "50 people have a job. 30 more want a job" in graph.text
    assert [s["letter"] for s in graph._picture.sliders] == ["demand", "supply"]
    loans = pm.loan(name="calm").compare(pm.loan(inflation=7, name="surprise")).plot()
    assert loans._scene.resolve(loans._picture.data[0]["y"]) == [2, -3]
    three = pm.saving().compare(pm.saving(s=0.3, name="Savers"), pm.saving(A=3, name="Makers"))
    assert "after 60 years" in three.plot().title
    assert "Two countries" not in repr(three)
    both = pm.production(country="United States", other="India")
    assert both.plot().title == "United States and India" and "8.15" in repr(both)
    with pytest.raises(ValueError, match="different kind of model"):
        pm.saving().compare(pm.jobs())
    with pytest.raises(ValueError, match="at least one other"):
        pm.saving().compare()


def test_a_letter_in_a_row_looks_as_students_type_it():
    made = pm.ideas().table()
    assert ">share<" in made._repr_html_() and "Share<" not in made._repr_html_()
    assert r"$\gamma$ & how much ideas matter for output" in made.latex()
    assert "\nshare & share of researchers" in made.latex()


def test_a_table_of_own_numbers():
    made = pm.table({"your equation": 4.0, "plain Python": 4}, title="Income per person", decimals=4)
    assert str(made).split("\n")[0] == "Income per person"
    assert "your equation & 4.0000" in made.latex()


def test_labels_beside_each_other_have_the_same_decimals():
    graph = pm.production(country="United States").compare("Poland", "Brazil", "India").plot()
    bars = [list(trace.text) for trace in graph.figure.data[:2]]
    assert bars == [["× 1.40", "× 2.74", "× 4.36"], ["× 1.33", "× 1.43", "× 1.87"]]
    assert [show(v, 2) for v in (1.4, 0.3, 1234, -2)] == ["1.40", "0.30", "1,234.00", "−2.00"]


def test_the_meanings_in_print_begin_at_the_same_height():
    made = pm.saving(k=1).simulate(years=5).table().latex()
    meaning = r"\begin{tabular}[t]{@{}r@{}}\footnotesize tools per \\ \footnotesize person\end{tabular}"
    assert meaning in made and "shortstack" not in made


def test_a_table_of_dictionaries():
    """A loop in plain Python often fills one dictionary for each letter."""
    made = pm.table({"gap": {1: -2, 2: 2 / 3}, "inflation": {1: 1, 2: 4 / 3}}, title="Two years")
    shown = made._repr_html_().lower()
    assert [i for i in ("−2", "0.67", "inflation", "two years") if i not in shown] == []
