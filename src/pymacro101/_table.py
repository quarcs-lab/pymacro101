"""One look for every table: on the screen, and in print. Great Tables draws the table for the screen."""

from __future__ import annotations

import html
import re
import textwrap
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

from pymacro101 import _data
from pymacro101._look import BLUE, FONT, INK, QUIET
from pymacro101._words import capital, clean, figures, near, show, written

RULE, LINE, TINT = "#191919", "#e8e8e8", "#eef4fc"
ROWS = 12  # a longer table shows only some of its years
STEPS = (1, 2, 5, 10, 20, 50, 100, 200, 500)


class Table:
    """A table for people. A notebook shows it, and `print()` writes it as text.

    pm.save(table, "table.tex")    the table for a printed book
    table.data                     the numbers for pandas, with all decimals
    table.gt                       the table of the package Great Tables, for your own colors
    """

    def __init__(
        self,
        title: str,
        data: pd.DataFrame,
        text: str = "",
        *,
        meaning: dict[str, str] | None = None,
        main: str | None = None,
        every: int | None = None,
        note: str = "",
        decimals: int | None = None,
        digits: int | None = None,
    ):
        self._decimals, self._digits = decimals, digits  # real data have four digits: 40,230 and not 40,234
        self.title, self.text, self.data = title, text, data
        self._meaning, self._main = meaning or {}, main
        self._rows, self._note = _some(data, every)
        self._note = self._note or note
        self._in_rows = "meaning" in data  # one row for each letter, and not one column

    # The parts that every form of the table shares --------------------------------------------------------

    def _numbers(self) -> pd.DataFrame:
        """Every number as a person writes it, with the same decimals below each other."""
        t = self._rows
        if not self._in_rows:
            return pd.DataFrame({c: _aligned(t[c], self._decimals, self._digits) for c in t}, index=t.index)
        letters = [c for c in t if c != "meaning"]
        found = pd.DataFrame(
            [_aligned(row) for row in t[letters].itertuples(index=False)], index=t.index, columns=letters
        )
        found.insert(0, "meaning", t["meaning"])
        return found

    def _changed(self) -> list[bool]:
        """The rows whose number is not the same as at the start."""
        t = self._rows
        if not {"start", "now"} <= set(t):
            return [False] * len(t)
        return [show(a) != show(b) for a, b in zip(t["start"], t["now"])]

    def _first(self) -> str:
        """The name of the first column."""
        return "" if self._in_rows or self._rows.index.name is None else str(self._rows.index.name)

    # The table as text ------------------------------------------------------------------------------------

    def __repr__(self) -> str:
        t = self._numbers()
        t.index = [_name(i) for i in t.index]
        t.index.name = None
        return "\n".join(x for x in (self.title, t.to_string(max_colwidth=None), self.text, self._note) if x)

    # The table on the screen ------------------------------------------------------------------------------

    @property
    def gt(self):
        """The same table as an object of Great Tables."""
        from great_tables import GT, loc, style
        from great_tables import html as raw

        t, first = self._numbers(), self._first()
        changed, letters = self._changed(), [c for c in t if c != "meaning"]
        rows = pd.DataFrame(
            {"row": [_letter(i, head=False) if self._in_rows else html.escape(_name(i)) for i in t.index]}
        )
        for n, c in enumerate(t):
            rows[f"c{n}"] = [html.escape(v) for v in t[c]]
        heads = {"row": raw(self._head(first))}
        heads |= {f"c{n}": raw("" if c == "meaning" else self._head(c)) for n, c in enumerate(t)}
        numbers = [f"c{n}" for n, c in enumerate(t) if c in letters and not _is_text(self._rows[c])]
        made = (
            GT(rows)
            .fmt(lambda x: x, columns=list(rows))
            .cols_label(cases=heads)
            .cols_align("left")
            .cols_align("right", columns=numbers)
            .tab_options(**OPTIONS)
            .opt_css(CSS)
        )
        if self.title:
            made = made.tab_header(title=raw(html.escape(capital(self.title))))
        for note, kind in ((self.text, "said"), (self._note, "small")):
            if note:
                made = made.tab_source_note(raw(f'<span class="{kind}">{html.escape(note)}</span>'))
        quiet = ["row"] if not self._in_rows and not _is_name(self._rows.index) else []
        quiet += [f"c{n}" for n, c in enumerate(t) if c in ("meaning", "start")]
        if quiet:
            made = made.tab_style(style.text(color=QUIET), loc.body(columns=quiet))
        if self._main in letters:
            here = f"c{list(t).index(self._main)}"
            made = made.tab_style([style.text(weight="600"), style.fill(TINT)], loc.body(columns=here))
        if any(changed):
            which = [n for n, c in enumerate(changed) if c]
            made = made.tab_style(style.fill(TINT), loc.body(rows=which))
            made = made.tab_style(
                style.text(weight="700", color=BLUE), loc.body(columns=f"c{list(t).index('now')}", rows=which)
            )
        return made

    def _head(self, name: str) -> str:
        """The name of a column, and below it what the letter means."""
        small = self._meaning.get(name, "")
        return _letter(name) + (f'<br><span class="small">{html.escape(small)}</span>' if small else "")

    def _repr_html_(self) -> str:
        return self.gt.as_raw_html()

    def page(self) -> str:
        """The table as a web page."""
        return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(self.title)}</title></head><body style="margin:12px">{self._repr_html_()}</body></html>'  # fmt: skip

    # The table in a printed book --------------------------------------------------------------------------

    def latex(self) -> str:
        """The table for LaTeX, with the package booktabs. It has no title, because the caption of the book holds it."""
        t, changed = self._numbers(), self._changed()
        words = {c for c in t if c == "meaning" or _is_text(self._rows[c])}
        head = [[_latex(self._first()), *("" if c == "meaning" else _latex(c) for c in t)]]
        if any(self._meaning.get(c) for c in (self._first(), *t)):
            head.append([_small(self._meaning.get(c, "")) for c in (self._first(), *t)])
        rows = []
        for (i, row), new in zip(t.iterrows(), changed):
            cells = [_latex(i, head=False) if self._in_rows else _safe(_name(i))]
            cells += [_safe(v) if c in words else _number(v) for c, v in row.items()]
            rows.append([_bold(c) for c in cells] if new else cells)
        long = max((len(v) for v in t["meaning"]), default=0) > 44 if self._in_rows else False
        columns = "l" + "".join(("p{7cm}" if long else "l") if c in words else "r" for c in t)
        head, rows = ([" & ".join(r) + r" \\" for r in part] for part in (head, rows))
        return "\n".join([
            rf"\begin{{tabular}}{{@{{}}{columns}@{{}}}}", r"\toprule", *head, r"\midrule", *rows, r"\bottomrule", r"\end{tabular}", ""
        ])  # fmt: skip

    def _repr_latex_(self) -> None:
        return None  # a notebook shows the table of the screen


class Data(pd.DataFrame):
    """A table of real data. It is a table of pandas that also has `.table()` and a `.plot()` of this library."""

    @property
    def _constructor(self):
        return Data

    def table(self, every: int | None = None) -> Table:
        """The rows as a table for people. A long table shows only its first 12 rows.

        every: every=1 shows all rows, and every=10 every tenth one. `.head(20).table(every=1)` shows the first 20.
        """
        if every is not None and (int(every) != every or every < 1):
            raise ValueError(f"every= needs a number of rows, such as every=10, not {every!r}.")
        t = self.reset_index() if self.index.name else self
        t = t.drop(columns=["code"]) if {"country", "code"} <= set(t) else t
        some = pd.DataFrame(t.head(ROWS) if every is None else t.iloc[:: int(every)])
        some.index = [""] * len(some)
        note = f"{'The first ' if every is None else ''}{len(some):,} of {len(t):,} rows." if len(some) < len(t) else ""
        source = f"Data: {self.attrs['source']}" if self.attrs.get("source") else ""
        return _Rows(
            self.attrs.get("title", ""),
            some,
            note=" ".join(x for x in (note, source) if x),
            meaning=self.attrs.get("columns"),
        )

    def plot(self, *columns: str):
        """The rows as an interactive graph: bars for countries, or lines over the years.

        pm.data("jobs").head(10).plot("unemployment", "self_employed")
        pm.data("unemployment").plot("unemployment")

        Point at a bar or a line to read its number.
        """
        from pymacro101.models.countries import data_graph

        return data_graph(self, columns)

    def _repr_html_(self) -> str:
        return self.table()._repr_html_()


class _Rows(Table):
    """Rows of real data. The names of the columns stay as you type them in Python."""

    @property
    def gt(self):
        return super().gt.cols_hide("row")


def table(numbers: object, title: str = "", decimals: int | None = None) -> Table:
    """A table of your own numbers, in the look of the library.

    pm.table({"Japan": 2.6, "Niger": 0.4}, title="Unemployment")
    pm.table({"year": [1, 2, 3], "income": [100, 103, 107]})
    pm.table({"gap": {1: -2, 2: 0.7}, "inflation": {1: 1, 2: 1.3}})

    numbers: names with one number each, names with a list each, names with a dictionary each, or a table of pandas
    decimals: how many places after the decimal point. Without it, the table chooses.
    """
    if hasattr(numbers, "table") and not isinstance(numbers, pd.DataFrame):
        return numbers.table()
    if isinstance(numbers, pd.Series):
        numbers = numbers.to_dict()
    if isinstance(numbers, dict) and numbers and all(isinstance(v, (dict, pd.Series)) for v in numbers.values()):
        numbers = pd.DataFrame({i: pd.Series(v) for i, v in numbers.items()})
        numbers.index = numbers.index.map(str)
    if (
        isinstance(numbers, dict)
        and numbers
        and not any(isinstance(v, (list, tuple, np.ndarray, pd.Series)) for v in numbers.values())
    ):
        numbers = pd.DataFrame({"value": list(numbers.values())}, index=pd.Index([str(i) for i in numbers]))
    try:
        rows = pd.DataFrame(numbers)
    except (ValueError, TypeError):
        raise ValueError('Write names and numbers, for example pm.table({"Japan": 2.6, "Niger": 0.4}).') from None
    if "year" in rows:
        rows = rows.set_index("year")
    elif isinstance(rows.index, pd.RangeIndex) and len(rows.columns):
        first = rows.columns[0]
        rows = rows.set_index(first)
        rows.index = rows.index.map(str) if _is_text(pd.Series(rows.index)) else rows.index
    return Table(title, rows, decimals=decimals)


def data(name: str | None = None) -> Data:
    found = _data.data(name)
    made = Data(found)
    made.attrs = {"title": "Tables of real data"} | found.attrs
    return made


data.__doc__ = _data.data.__doc__


# Numbers and letters ------------------------------------------------------------------------------------------


def _some(t: pd.DataFrame, every: int | None) -> tuple[pd.DataFrame, str]:
    """All rows of a short table. Of many years, only some, with the first one and the last one."""
    if every is not None and (int(every) != every or every < 1):
        raise ValueError(f"every= needs a number of rows, such as every=10, not {every!r}.")
    unit = t.index.name if t.index.name in ("year", "month") else None
    if every is None:
        if unit is None or len(t) <= ROWS + 1:
            return t, ""
        every = next(s for s in STEPS if len(t) / s <= ROWS)
    if every == 1 or len(t) <= every:
        return t, ""
    try:
        count = [int(i) for i in t.index]
    except ValueError:
        count = list(range(len(t)))
    here = [n for n, i in enumerate(count) if i % every == 0 or n in (0, len(t) - 1)]
    if len(here) > 2 and count[here[1]] - count[here[0]] < every / 2:  # 1995 and then 2000, but not 1999 and 2000
        here.pop(1) if len(here) > 3 else None
    word = {2: "second", 5: "fifth", 10: "tenth", 20: "twentieth"}.get(every)
    each = f"every {word} {unit or 'row'}" if word else f"one {unit or 'row'} of {every}"
    return t.iloc[here], f"The table shows {each}. With every=1, it shows all of them."


def _is_text(column: pd.Series) -> bool:
    return not pd.api.types.is_numeric_dtype(column)


def _is_name(index: pd.Index) -> bool:
    return index.name not in ("year", "month") and not pd.api.types.is_numeric_dtype(index)


def _aligned(values, decimals: int | None = None, digits: int | None = None) -> list[str]:
    """Numbers below each other, with the same decimals: 1.00, 1.30, 1.61. With digits=4, 40234 becomes 40,230."""
    if getattr(values, "name", None) == "year":
        return [str(v) for v in values]
    values = list(values)
    if any(isinstance(v, str) for v in values):
        return [v if isinstance(v, str) else show(_once(v, 2, digits) if abs(v) >= 1 else v) for v in values]
    numbers = [clean(v) if digits is None else figures(v, digits) for v in values if v == v]
    needed = max((len(show(v).partition(".")[2]) for v in numbers), default=0)
    largest = max((abs(v) for v in numbers), default=0)
    room = 2 if largest == 0 else max(0, min(6, 2 - int(np.floor(np.log10(largest)) if largest < 1 else 0)))
    places = min(needed, 0 if largest >= 1000 else room) if decimals is None else decimals
    return ["" if v != v else f"{_round(_once(v, places, digits), places):,}".replace("-", "−") for v in values]


def _once(value: float, places: int, digits: int | None) -> float:
    """A number with so many digits and so many decimals, rounded only once: 1.38492 is 1.38, and not first 1.385 and then 1.39."""
    if digits is None or not value or value != value:
        return value
    size = int(np.floor(np.log10(abs(value))))
    return figures(value, digits) if digits - 1 - size <= places else near(value, places)


def _round(value: float, places: int) -> Decimal:
    """The same rounding as in every sentence and graph: 1.125 becomes 1.13, and 18.65 becomes 18.7."""
    found = written(value).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)
    return found if found else abs(found)


def rounded(t: pd.DataFrame, places: int) -> pd.DataFrame:
    """All numbers of a table with so many decimals. The rounding of pandas would turn 18.85 into 18.8."""
    return t.apply(lambda c: c if _is_text(c) else c.map(lambda v: near(v, places)))


def _name(i: object) -> str:
    """The name of a row: a year, a value, or a country."""
    return i if isinstance(i, str) else show(i).replace(",", "").replace("-", "−")


LETTER = re.compile(r"(Δ?)([A-Za-zα-ωπ])(\d?)(\*?)")


def _letter(name: str, head: bool = True) -> str:
    """Δk becomes Δ and an italic k, as in a book. A word stays as it is."""

    def one(word: str) -> str:
        found = LETTER.fullmatch(word)
        if not found or word in ("a",) and " " in name:
            return html.escape(word)
        change, letter, number, star = found.groups()
        return f'<span class="letter">{change}<i>{letter}</i>{f"<sub>{number}</sub>" if number else ""}{star}</span>'

    return " ".join(one(w) for w in capital_word(name, head).split(" "))


def capital_word(name: str, head: bool = True) -> str:
    """The name of a column starts with a capital letter. In a row, a letter looks as students type it."""
    name = name.replace("_", " ")
    return capital(name) if head and not LETTER.fullmatch(name.split(" ")[0]) else name


GREEK = {"π": r"\pi", "γ": r"\gamma", "α": r"\alpha", "β": r"\beta", "δ": r"\delta", "Δ": r"\Delta "}


def _latex(name: str, head: bool = True) -> str:
    def one(word: str) -> str:
        found = LETTER.fullmatch(word)
        if not found or word in ("a",) and " " in name:
            return _safe(word)
        change, letter, number, star = found.groups()
        change = r"\Delta " if change else ""
        return f"${change}{GREEK.get(letter, letter)}{f'_{number}' if number else ''}{'^*' if star else ''}$"

    return " ".join(one(w) for w in capital_word(name, head).split(" "))


def _safe(text: str) -> str:
    return re.sub(r"([%$#&_{}])", r"\\\1", text)


def _small(text: str, wide: int = 15) -> str:
    """The meaning of a letter below its column, in short lines, so that six columns fit on a page."""
    lines = [r"\footnotesize " + _safe(x) for x in textwrap.wrap(text, wide)]
    return r"\begin{tabular}[t]{@{}r@{}}" + r" \\ ".join(lines) + r"\end{tabular}" if lines else ""


def _bold(cell: str) -> str:
    """Print can be gray, so a row that changed is bold."""
    if not cell:
        return ""
    return rf"{{\boldmath\textbf{{{cell}}}}}"


def _number(text: str) -> str:
    return f"${text.replace('−', '-').replace(',', '{,}')}$" if text.startswith("−") else text


# The look ---------------------------------------------------------------------------------------------------

OPTIONS = {
    "table_font_names": [x.strip() for x in FONT.split(",")],
    "table_font_size": "15px",
    "table_font_color": INK,
    "table_background_color": "white",
    "table_margin_left": "0",
    "table_margin_right": "auto",
    "table_border_top_style": "none",
    "table_border_bottom_style": "none",
    "heading_align": "left",
    "heading_title_font_size": "18px",
    "heading_title_font_weight": "bold",
    "heading_border_bottom_style": "solid",
    "heading_border_bottom_width": "2px",
    "heading_border_bottom_color": RULE,
    "column_labels_border_top_style": "solid",
    "column_labels_border_top_width": "2px",
    "column_labels_border_top_color": RULE,
    "column_labels_border_bottom_style": "solid",
    "column_labels_border_bottom_width": "1px",
    "column_labels_border_bottom_color": RULE,
    "column_labels_font_weight": "bold",
    "table_body_border_top_style": "none",
    "table_body_border_bottom_style": "solid",
    "table_body_border_bottom_width": "2px",
    "table_body_border_bottom_color": RULE,
    "table_body_hlines_color": LINE,
    "data_row_padding": "7px",
    "data_row_padding_horizontal": "12px",
    "column_labels_padding_horizontal": "12px",
    "source_notes_font_size": "15px",
    "source_notes_padding": "6px",
    "source_notes_padding_horizontal": "12px",
    "heading_padding_horizontal": "12px",
    "quarto_disable_processing": True,
}
CSS = """
.gt_table { max-width: 100%; }
.gt_col_heading { vertical-align: bottom !important; }
.gt_row { font-variant-numeric: tabular-nums; vertical-align: top !important; }
.letter { white-space: nowrap; }
.gt_row:first-child { white-space: nowrap; }
.small { font-weight: normal; font-size: 12.5px; line-height: 1.25; color: #595959; max-width: 9.5em; }
th .small { display: inline-block; }
.gt_title { font-weight: 700 !important; padding-top: 10px !important; }
.gt_sourcenote { max-width: 34em; line-height: 1.45; }
"""


def write(table: Table, file: Path) -> Path:
    """Save a table as LaTeX for a book, or as a web page."""
    if file.suffix not in (".tex", ".html"):
        raise ValueError(
            f"Save a table as .tex for a printed book, or as .html, not as {file.suffix or 'a name without an ending'}."
        )
    file.write_text(table.latex() if file.suffix == ".tex" else table.page(), encoding="utf-8")
    return file
