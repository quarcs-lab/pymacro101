"""The functions of pm.facts: what a student writes, what comes back, and what a wrong word says."""

from __future__ import annotations

import inspect
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import pymacro101 as pm
from pymacro101 import facts
from pymacro101._live import Graph
from pymacro101._table import Table

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from facts_pages import FACTS  # noqa: E402
from facts_site import calls, first_call, wide  # noqa: E402

GUIDE = (ROOT / "docs" / "choose-data.qmd").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
ONLINE = {n for n in facts.__all__ if n.startswith("central_bank")}  # their owner does not allow a copy
KEPT = [n for n in facts.__all__ if n not in ONLINE]


@pytest.fixture(autouse=True)
def rates(monkeypatch):
    """The rates of central banks come from the internet. Here they are made up."""
    from pymacro101 import _data
    from pymacro101.facts import _files

    months = pd.date_range("2000-01-01", "2026-06-01", freq="MS")
    codes = [(r.code, r.country) for r in pd.read_csv(ROOT / "src/pymacro101/datasets/groups.csv").itertuples() if r.country in {"Brazil", "Mexico", "Peru", "Chile", "Colombia", "Japan", "Türkiye", "United States", "Switzerland", "Thailand", "Poland", "Philippines", "Indonesia", "South Africa"}]
    codes.append(("EMU", "Euro area"))
    t = pd.concat([pd.DataFrame({"iso3": c, "country": n, "month": months.strftime("%Y-%m"), "date": months.strftime("%Y-%m-%d"), "policy_rate": [2 + k / 4 + (m.year % 5) - (m.year == 2020) for m in months]}) for k, (c, n) in enumerate(codes)])
    monkeypatch.setattr(_data, "_monthly_rates", lambda: t)
    _data._central_banks.cache_clear()
    yield
    _data._central_banks.cache_clear()
    for f in list(vars(_files).values()):
        if isinstance(f, _files.File) and not f.kept:
            _files._shaped.cache_clear()


def test_there_are_49_functions_and_each_one_has_a_place():
    assert len(facts.__all__) == len(set(facts.__all__)) == 49 == len(FACTS)
    assert [n for names in facts.TOPICS.values() for n in names] == facts.__all__
    assert not [n for n in facts.__all__ if f"`{n}`" not in README]
    assert dir(facts) == sorted(facts.__all__)


@pytest.mark.parametrize("name", facts.__all__)
def test_every_answer_has_a_graph_a_table_words_and_a_source(name):
    f = eval(first_call(name).removesuffix(".plot()"), {"pm": pm})  # noqa: S307
    assert isinstance(f.plot(), Graph) and "<script>" in f.plot().page()
    assert isinstance(f.table(), Table) and f._repr_html_()
    assert len(f.data) and f.text.endswith((".", "?")) and "nan" not in f.text and "  " not in f.text
    assert isinstance(f.sources(), Table)
    assert f"pm.facts.{name}(" in f.python().text
    assert not re.search(r"—|–", f.text)
    for word, command in ((f.graphs, f.plot), (f.tables, f.table)):
        for i in word:
            assert command(i) is not None


@pytest.mark.parametrize("name", facts.__all__)
def test_every_line_of_the_help_runs(name):
    told = inspect.getdoc(getattr(facts, name))
    lines = re.findall(r"^pm\.facts\..+$", told, re.M)
    assert len(lines) == 3 and all(f"pm.facts.{name}(" in i for i in lines)
    for line in lines:
        answer = eval(line, {"pm": pm})  # noqa: S307
        assert answer._repr_html_()


@pytest.mark.parametrize("name", facts.__all__)
def test_every_argument_is_explained(name):
    told = inspect.getdoc(getattr(facts, name))
    for i in inspect.signature(getattr(facts, name)).parameters:
        if i in ("form", "measure", "data", "above", "fall"):
            assert re.search(rf"^{i}: ", told, re.M), (name, i)
        else:
            assert f"{i}=" in GUIDE or i == "countries"


@pytest.mark.parametrize("name", facts.__all__)
def test_every_code_box_of_a_page_runs(name):
    page = FACTS[name]
    assert page.question.endswith("?") and len(page.care) >= 2 and page.yours and len(page.graphs) >= 3
    assert "Predict:" in "".join(words for _, words, _ in page.graphs)
    words = "\n".join([page.title, page.idea, page.question, page.yours, page.own_words, *page.care, *(w for g in page.graphs for w in g[:2])])
    assert not re.search(r"—|–|n't\b|Figure \d|Chapter \d", words) and not re.search(r"\w's\b", words.replace("McDonald's", ""))
    boxes = [wide(source) for _, _, source in calls(name)] + ([page.table(name)] if page.own else [])
    assert ("data" in inspect.signature(getattr(facts, name)).parameters) == bool(page.own)
    for source in boxes:
        *before, last = source.rsplit("\npm.", 1)
        names = {"pm": pm}
        if before:
            exec(before[0], names)  # noqa: S102
        assert eval("pm." + last if before else last, names) is not None  # noqa: S307


# What a student can choose ---------------------------------------------------------------------------------


def test_countries():
    assert list(facts.inflation("Bolivia").data) == ["Bolivia"]
    assert list(facts.inflation(["japan", "Vietnam"], since=2000).data) == ["Japan", "Viet Nam"]
    assert len(facts.inflation("OECD").data.columns) > 30
    assert len(facts.inflation("all").data.columns) > 150
    assert set(facts.inflation("South Asia", year=2015).data.index) >= {"India", "Bangladesh"}


def test_years():
    d = facts.inflation("Bolivia", since=1990, until=2010).data
    assert (d.index[0], d.index[-1]) == (1990, 2010)
    one, two = facts.inflation(["Bolivia", "Japan"], year=2020).data, facts.inflation(["Bolivia", "Japan"], year=[2010, 2020]).data
    assert one.shape == (2, 1) and two.shape == (2, 2)
    mean = facts.inflation(["Bolivia", "Japan"], year=(2011, 2020)).data.iloc[:, 0]["Bolivia"]
    assert mean == pytest.approx(facts.inflation("Bolivia", since=2011, until=2020).data["Bolivia"].mean(), rel=1e-3)
    assert facts.inflation("Bolivia", start=1990, end=2010).data.equals(d)  # the words of pymacro102


def test_forms():
    level = facts.income_per_person("Japan", since=1990).data["Japan"]
    index = facts.income_per_person("Japan", since=1990, form="index").data["Japan"]
    assert index.iloc[0] == 100 and index.iloc[-1] == pytest.approx(100 * level.iloc[-1] / level.iloc[0])
    change = facts.unemployment_rate("Spain", form="change").data["Spain"]
    rate = facts.unemployment_rate("Spain").data["Spain"]
    assert change[2009] == pytest.approx(rate[2009] - rate[2008])
    assert facts.income_per_person("Japan", form="growth", by="decade").data.shape[0] >= 7


def test_change_and_compare():
    f = facts.inflation("Bolivia", since=2000)
    g = f.change(since=2010)
    assert g.data.index[0] == 2010 and list(g.data) == ["Bolivia"]
    assert "2010" in f.compare(g)._repr_html_()
    with pytest.raises(ValueError, match="same function"):
        f.compare(facts.population("Bolivia"))


@pytest.mark.parametrize(
    "call, words",
    [
        ('inflation("Boliva")', "Did you mean 'Bolivia'"),
        ('inflation("OECDs")', "Did you mean 'OECD'"),
        ('inflation("Asia")', "South Asia"),
        ('inflation("Bolivia", form="growht")', "form"),
        ('inflation("Bolivia", form="growth")', "form"),
        ('inflation("Bolivia", sinse=1990)', "since"),
        ('inflation("Bolivia", since=2020, until=2000)', "earlier"),
        ('inflation("Bolivia", year=1700)', "year"),
        ('exports_and_imports("Bolivia", measure="export")', "exports"),
        ("inflation([])", "empty"),
        ('unemployment_rate("Tuvalu")', "Tuvalu"),
        ('inflation(data={"country": ["A"], "year": [2000]})', "column|number"),
    ],
)
def test_a_wrong_word_gets_a_helpful_answer(call, words):
    with pytest.raises((ValueError, TypeError), match=words):
        eval(f"facts.{call}", {"facts": facts})  # noqa: S307


def test_the_table_of_a_student(tmp_path):
    mine = pd.DataFrame({"country": ["Red Island"] * 3 + ["Blue Island"] * 3, "year": [2019, 2020, 2021] * 2, "inflation": [2, 3, 4, 5, 6, 7]})
    assert set(facts.inflation(data=mine).data) == {"Red Island", "Blue Island"}
    mine.to_csv(tmp_path / "mine.csv", index=False)
    f = facts.inflation("Red Island", data=str(tmp_path / "mine.csv"))
    assert list(f.data["Red Island"]) == [2, 3, 4]
    assert "your table" in f.sources()._repr_html_().lower()


def test_the_words_for_the_other_direction_stand_on_the_axis():
    def name(call) -> str:
        return call.plot().figure.layout.yaxis.title.text

    assert "up = stronger" in name(facts.currency_value()) and "up = weaker" in name(facts.currency_value("Kenya", measure="price of a dollar", form="level"))
    assert "1960" in facts.growth_and_income().plot().figure.layout.xaxis.title.text


def test_the_guide_names_every_group_and_form():
    from pymacro101.facts._countries import group_names

    for word in (*(f'"{i}"' for i in ("level", "growth", "change", "log", "index", "relative", "region", "income", "decade", *group_names())),):
        assert word in GUIDE, word


def test_the_models_and_the_data_have_their_own_functions():
    assert pm.inflation is not facts.inflation and hasattr(pm.inflation(), "simulate") and not hasattr(facts.inflation(), "simulate")


def test_the_words_say_which_countries_have_fewer_years():
    """A year with a new definition of money is left out, so the average of a country can hold fewer years."""
    page = facts.money_growth_and_inflation("all", since=1994, until=2023).plot().page()
    assert "Bolivia and Japan have 29 years and not 30, because years with a new definition of money are left out." in page
    assert "years and not" not in facts.money_growth_and_inflation("all", year=2023).plot().page()


def test_groups_over_the_years_have_the_same_countries():
    lines, one = facts.government_debt_ratio(by="income"), facts.government_debt_ratio(by="income", year=2024)
    assert lines.text.startswith("173 countries") and "The lines follow the same countries in all years." in lines.text
    assert one.text.startswith("189 countries") and "The lines follow" not in one.text


def test_only_figures_of_the_book_are_called_so():
    book, own = facts.inflation(), facts.money_growth()
    assert "as in the book" in book.compare(book.change(since=1990)).title
    title = own.compare(own.change(since=1990)).title
    assert "as at the start" in title and "book" not in title
    from pymacro101.facts._core import NOT_IN_THE_BOOK

    assert set(facts.__all__) >= NOT_IN_THE_BOOK and len(NOT_IN_THE_BOOK) == 12


def test_a_table_rounds_only_once():
    """The number is 1.38492. The table once made 1.385 of it, and then 1.39, and the sentence said 1.38."""
    answer = pm.facts.sources_of_income_gaps(country="South Korea", year=2023)
    assert "From productivity: 1.38 in 2023" in answer.text and answer.table()._numbers().loc["From productivity", "2023"] == "1.38"


@pytest.mark.parametrize("name", facts.__all__)
def test_every_number_of_a_table_is_the_nearest_one(name):
    """With its four digits and its decimals, no other number is closer to the data."""
    answer = getattr(pm.facts, name)()
    for one in answer.tables:
        table = answer.table(one)
        shown = table._numbers()
        for column in shown:
            for text, exact in zip(shown[column], table._rows[column], strict=True):
                if isinstance(exact, str) or not text:
                    continue
                number = float(text.replace("−", "-").replace(",", ""))
                size = 0 if exact == 0 else int(np.floor(np.log10(abs(exact))))
                step = 10.0 ** -min(len(text.partition(".")[2]), 3 - size)
                assert abs(number - exact) <= 0.5 * step * (1 + 1e-9), (one, column, exact, text)
