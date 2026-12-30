"""How many countries of a group had something in common in each year, such as falling output."""

from __future__ import annotations

from collections.abc import Callable

import pandas as pd

from pymacro101._table import Table
from pymacro101._words import near
from pymacro101.facts._ask import What, by_of
from pymacro101.facts._countries import groups
from pymacro101.facts._lines import FEWEST, Lines
from pymacro101.facts._words import capital


class Shares(Lines):
    """The share of countries that pass a test, in each year."""

    tables = {"years": "_years_table", "countries": "_countries_table"}

    def __init__(self, function: str, typed: dict, what: What, usual: list[str], since: int, until: int, *, test: Callable[[pd.DataFrame], pd.DataFrame], words: str, worst: str, topic: str, story: str, lowest: bool = False):
        """test: True for a country and a year. words: with inflation above 25 percent. worst: the name of the most extreme number. lowest: the most extreme number is the smallest one."""
        if by_of(typed.get("by")) == "decade":
            raise ValueError('by is "region" or "income" here, and not "decade".')
        self.test, self.words, self.worst, self.lowest, self.tested = test, words, worst, lowest, what
        super().__init__(function, typed | {"by": typed.get("by")}, what, usual, since, until, shade=False, topic=topic, story=story)
        self.typed = typed
        self.topic = topic
        self.data = pd.concat([self.path, self.many.add_suffix(", number of countries")], axis=1)

    def _read(self, table: pd.DataFrame, start: object, end: object, as_book: bool) -> None:
        by, self.by = self.by, None
        super()._read(table, start, end, as_book)
        self.by, w = by, self.path
        if w.shape[1] < FEWEST:
            raise ValueError('This is a share of countries, so it needs at least three of them. Choose a group, such as "Latin America and Caribbean".')
        self.rates = w
        column = groups().set_index("country")["region" if by == "region" else "income"]
        order = ["high", "upper middle", "lower middle", "low"] if by == "income" else sorted(column.dropna().unique())
        parts = {"share of countries": list(w)} if by is None else {f"{i.capitalize()} income" if by == "income" else i: [k for k in w if column.get(k) == i] for i in order}
        parts = {i: v for i, v in parts.items() if len(v) >= FEWEST}
        if not parts:
            raise ValueError("No group has three countries with data. Choose more countries.")
        self.many = pd.DataFrame({i: w[v].notna().sum(axis=1) for i, v in parts.items()})
        yes = self.test(w) & w.notna()
        self.path = pd.DataFrame({i: 100 * yes[v].sum(axis=1) / self.many[i].where(self.many[i] > 0) for i, v in parts.items()})
        self.yes = yes
        self.path.index.name = self.many.index.name = "year"
        self.what = What("share", f"share of countries {self.words}", "percent of countries", ())
        self.whats = [self.what]

    @property
    def _crowd(self) -> bool:
        return False

    @property
    def lines_country(self) -> str | None:
        return None

    @property
    def title(self) -> str:
        return capital(self.what.name) + {"region": " by region", "income": " by income group"}.get(self.by or "", "")

    @property
    def _axis_name(self) -> str:
        return "Countries, of every 100"

    def _countries_said(self) -> str:
        return f"{len(self.levels_of)} {self.people.words or 'countries'}"

    @property
    def _below(self) -> str:
        return f"{capital(self._countries_said())}."

    def _said(self) -> str:
        a, b = self.path.index[0], self.path.index[-1]
        parts = [f"{capital(self._countries_said())}, {a} to {b}."]
        for i in self.path:
            s = self.path[i].dropna()
            k = s.idxmax()
            front = "Of every 100 countries" if self.by is None else i
            parts.append(f"{front}: {near(s.iloc[-1]):.0f} in {s.index[-1]}, and at most {near(s[k]):.0f} in {k}.".replace(f", and at most {near(s[k]):.0f} in {s.index[-1]}.", "."))
        n = self.many.sum(axis=1)
        parts.append(f"Not every country has data in every year: {n.iloc[0]} in {a}, and {n.iloc[-1]} in {b}." if n.nunique() > 1 else "All of them have data in every year.")
        parts.append(self.tested.note)
        return " ".join(i for i in parts if i)

    def _countries_table(self, every: int | None = None) -> Table:
        """The countries behind the share: how many such years each one had, and when."""
        n = self.yes.sum()
        rates = self.rates.where(self.yes)
        rows = {}
        for i in n[n > 0].index:
            s = rates[i].dropna()
            k = s.idxmin() if self.lowest else s.idxmax()
            rows[i] = {"years": int(n[i]), "years with data": int(self.rates[i].notna().sum()), "first": str(s.index[0]), "last": str(s.index[-1]), self.worst: s[k], "in": str(k)}
        if not rows:
            raise ValueError("No country of this choice had such a year.")
        t = pd.DataFrame(rows).T.astype({"years": int, "years with data": int, self.worst: float})
        t = t.sort_values(["years", self.worst], ascending=[False, self.lowest])
        t.index.name = "country"
        return Table(f"Countries {self.words}", t, every=every, note=f"{len(t)} of {len(self.levels_of)} countries had at least one such year. Data: {self.source}", digits=4)

    def _sources(self) -> list[dict]:
        return [{"variable": "share of countries", "what it is": capital(self.what.name), "unit": self.what.unit, "years": f"{self.start} to {self.end}", "source": self.source}]


__all__ = ["Shares"]
