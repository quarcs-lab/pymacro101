"""One kind of answer for every data analysis: graphs, tables, the data behind them, and their sources.

A model has equations, and a study has none. `pm.country_profile`, `pm.business_cycle`, and `pm.relationship` give a study.
It has the same look and the same list of countries as the graphs of the models.
"""

from __future__ import annotations

import inspect

import pandas as pd

from pymacro101._live import Graph
from pymacro101._model import no_such_command
from pymacro101._table import Table, _round
from pymacro101.facts._words import show, suggest

COMMANDS = ["plot", "table", "sources"]


class Study:
    """The answer of a data analysis. A notebook shows its main table.

    .plot()        the first graph, and .plot("name") another one. .graphs has their names.
    .table()       the first table, and .table("name") another one. .tables has their names.
    .data          the numbers for pandas, with all decimals
    .text          what the numbers say, in sentences
    .sources()     each variable, its unit, its years, and where it comes from
    """

    graphs: dict[str, str] = {}  # the name of a graph, and the method that draws it
    tables: dict[str, str] = {}
    worlds: tuple[str, ...] = ()  # the graphs that can start with another country
    title = ""
    text = ""
    data: pd.DataFrame

    def plot(self, graph: str | None = None, *, country: str | None = None) -> Graph:
        """An interactive graph.

        graph: the name of a graph. Without a name, you get the first one.
        country: start with another country, in a graph with a list of countries.
        """
        name = self._name(graph, self.graphs, "graph")
        if country is None:
            return getattr(self, self.graphs[name])()
        if name not in self.worlds:
            raise ValueError(f"The graph {name!r} belongs to the country of the function, so name the country there.")
        return getattr(self, self.graphs[name])(country)

    def table(self, name: str | None = None, *, every: int | None = None) -> Table:
        """The numbers as a table.

        name: the name of a table. Without a name, you get the first one.
        every: every=1 shows all rows of a long table, and every=10 every tenth one.
        """
        made = getattr(self, self.tables[self._name(name, self.tables, "table")])
        if "every" in inspect.signature(made).parameters:
            return made(every=every)
        if every is not None:
            raise ValueError("This table is short, so it always shows all of its rows. Leave out every=.")
        return made()

    def sources(self) -> Table:
        """Each variable: what it is, its unit, its years, and where it comes from."""
        rows = self._sources()
        t = pd.DataFrame(rows).drop_duplicates(ignore_index=True)
        return Table(f"The sources of {self.title[:1].lower() + self.title[1:] if self.title.startswith(('The ', 'A ')) else self.title}", t.set_index("variable"))

    def _sources(self) -> list[dict]:
        raise NotImplementedError

    @staticmethod
    def _name(name: str | None, known: dict[str, str], kind: str) -> str:
        if not known:
            raise ValueError(f"There is no {kind} here, because your data have only one year. A line needs at least two.")
        if name is None:
            return next(iter(known))
        found = name.replace("_", " ") if isinstance(name, str) else name
        if found not in known:
            hint = suggest(found, known) if isinstance(name, str) else ""
            raise ValueError(f"There is no {kind} {name!r} here.{hint} It has: {', '.join(known)}.")
        return found

    def __getattr__(self, word: str):
        if word.startswith("_"):
            raise AttributeError(word)
        told = str(no_such_command("study", word, COMMANDS, []))
        known = ["data", "text", "graphs", "tables"]
        raise AttributeError(told if "Did you mean" in told else told.split(" Its ")[0] + (suggest(word, known) or f" Its commands are {', '.join(f'.{c}()' for c in COMMANDS)}. Without brackets, it has .data, .text, .graphs, and .tables."))

    def __repr__(self) -> str:
        return repr(self.table())

    def _repr_html_(self) -> str:
        return self.table()._repr_html_()


def rounded(value: float, places: int = 1) -> float:
    """17.95 becomes 18.0, as in every table and sentence of the library."""
    return float("nan") if value != value else float(_round(float(value), places))


def said(value: float, places: int = 1) -> str:
    """A number inside a sentence: −3.6, or 18"""
    return show(rounded(value, places)).replace("-", "−")


__all__ = ["Study", "rounded", "said"]
