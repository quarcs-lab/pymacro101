"""What all answers of `pm.facts` share."""

from __future__ import annotations

import inspect
import re
import sys

import pandas as pd

from pymacro101._table import Table
from pymacro101._words import figures, show
from pymacro101.facts._study import Study, said
from pymacro101.facts._words import suggest

NO_MODEL = {
    "simulate": "Data have already happened, so there is nothing to simulate", "predict": "A prediction needs a model", "check": "There is no equation of yours to check here",
    "equations": "Data have no equations", "steps": "Data have no equations to solve step by step", "solve": "Data have no equations to solve", "values": "Data have no equations, so there are no letters with values",
}  # fmt: skip


def digits(v: float) -> float:
    """Four digits, as in every table."""
    return float("nan") if pd.isna(v) else figures(float(v), 4)


def fine(v: float) -> str:
    """A number inside a sentence. A small one keeps two digits, because 0.04 is not 0."""
    text = said(v)
    if v == v and v != 0 and abs(v) < 0.0005:
        return "almost 0"
    return text if v != v or v == 0 or abs(v) >= 0.95 or text != "0" and abs(v) >= 0.1 else show(figures(v, 2)).replace("-", "−")


def once(*notes: str) -> str:
    """Several notes as one text, where each sentence stands only once."""
    return " ".join(dict.fromkeys(i for note in notes for i in re.split(r"(?<=[.?]) (?=[A-Z])", note) if i))


# topics beside the figures of the book: their first graph is our own choice
NOT_IN_THE_BOOK = {"real_output", "population", "capital_per_person", "productivity", "labor_share", "investment_and_income", "employment_rate", "money_growth", "countries_with_high_inflation", "output_gap", "real_interest_rate", "big_mac_index"}


class Facts(Study):
    """The answer of a function of `pm.facts`.

    .plot()        the graph
    .table()       the same numbers as a table, and .table("name") another one. .tables has their names.
    .change()      the same topic with other countries, years, or another form
    .compare()     two answers side by side
    .sources()     where the numbers come from
    .python()      the call, and how to go on with pandas
    .data          the numbers for pandas, with all decimals
    .text          what the numbers say, in sentences
    """

    function = ""
    model = ""  # the model of the book for this topic, with its arguments: solow(country="Bolivia")
    typed: dict

    @classmethod
    def _call(cls, name: str):
        return getattr(sys.modules["pymacro101.facts"], name)

    def change(self, **new: object):
        """The same topic with other countries, years, or another form. What you do not write stays as it is."""
        call = self._call(self.function)
        known = list(inspect.signature(call).parameters)
        for i in new:
            if i not in known:
                raise ValueError(f"There is no argument {i!r} here.{suggest(i, known)} You can change: {', '.join(known)}.")
        old = dict(self.typed)
        if new.get("year") is not None:
            old |= {i: None for i in ("since", "until") if i in old}
        elif any(new.get(i) is not None for i in ("since", "until")) and "year" in old:
            old["year"] = None
        return call(**(old | new))

    def python(self):
        """The same call, and how to go on with the numbers in pandas."""
        from pymacro101._model import Code

        usual = {k: v.default for k, v in inspect.signature(self._call(self.function)).parameters.items()}
        parts = [f"{k}=my_table" if k == "data" else f"{v!r}" if k == "countries" else f"{k}={v!r}" for k, v in self.typed.items() if k in usual and v is not None and v is not usual[k] and not (isinstance(v, (str, int, float)) and v == usual[k])]
        return Code(f"import pymacro101 as pm\n\nfacts = pm.facts.{self.function}({', '.join(parts)})\nnumbers = facts.data        # a table of pandas\nnumbers.to_csv(\"{self.function}.csv\")\nfacts.plot()")

    def compare(self, other: object) -> Table:
        """Two answers of the same function, side by side."""
        if not isinstance(other, Facts) or other.function != self.function:
            what = f"pm.facts.{other.function}()" if isinstance(other, Facts) else type(other).__name__
            raise ValueError(f'Compare two answers of the same function, such as facts.compare(facts.change(since=1990)), and not {what}.')
        return self._beside(other)

    def _beside(self, other: Facts) -> Table:
        raise NotImplementedError

    def _names_of_two(self, other: Facts) -> tuple[str, str]:
        """What differs between two calls: since=1990 beside since=1950."""
        differ = [k for k in self.typed if k != "data" and str(self.typed[k]) != str(other.typed.get(k))]
        usual = {k: v.default for k, v in inspect.signature(self._call(self.function)).parameters.items()}

        def told(f: Facts) -> str:
            if all(v is None or str(v) == str(usual.get(k)) for k, v in f.typed.items()):
                return "as at the start" if self.function in NOT_IN_THE_BOOK else "as in the book"
            parts = []
            for k in differ:
                v = f.typed.get(k)
                if k in ("countries", "country"):
                    parts += [] if v is None else [", ".join(map(str, v)) if isinstance(v, (list, tuple)) else str(v)]
                elif v is None:
                    parts += [] if k in ("since", "until", "year") else [f"without {k}="]
                else:
                    parts.append(f"{k}={v}")
            years = [k for k in ("since", "until", "year") if k in differ]
            if years and all(f.typed.get(k) is None for k in ("since", "until", "year")):
                parts.append("all years")
            if not parts and all(f.typed.get(k) is None for k in ("countries", "country")):
                parts.append("the usual countries" if self.function in NOT_IN_THE_BOOK else "countries of the book")
            return ", ".join(parts) or "the first one"

        a, b = told(self), told(other)
        return (a, b) if a != b else ("first", "second")

    def __getattr__(self, word: str):
        if word in NO_MODEL:
            hint = f" The model of this topic can: pm.{self.model}.{word}()" if self.model else ""
            raise AttributeError(f"{NO_MODEL[word]}.{hint} Here you have .plot(), .table(), .change(), .compare(), .sources(), .python(), .data, and .text.")
        if word.startswith("_"):
            raise AttributeError(word)
        known = ["plot", "table", "change", "compare", "sources", "python", "data", "text", "graphs", "tables"]
        raise AttributeError(f"There is no command {word!r} here.{suggest(word, known)} You have .plot(), .table(), .change(), .compare(), .sources(), and .python(). Without brackets, there are .data, .text, .graphs, and .tables.")


__all__ = ["Facts", "digits", "fine", "once"]
