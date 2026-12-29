"""Small graphs side by side: one for each country, when a topic has two or more lines."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro101._live import Graph
from pymacro101._look import INK
from pymacro101._table import Table
from pymacro101.facts._ask import What, asked
from pymacro101.facts._core import Facts, digits, once
from pymacro101.facts._countries import listed
from pymacro101.facts._lines import COLORS, Lines, short_unit
from pymacro101.facts._paper import numbers, paper
from pymacro101.facts._words import capital, the

MOST_PANELS = 6
SIMILAR = 3  # one scale for all, when the largest range is at most so many times the smallest


def places_of(n: int) -> list[tuple[str, list[float], list[float]]]:
    """The names of the axes and their place in the picture, two in a row, so that a phone can show them."""
    rows = (n + 1) // 2
    gap = 0.17 if rows > 2 else 0.15 if rows == 2 else 0
    high = (1 - gap * (rows - 1)) / rows
    out = []
    for k in range(n):
        row, column = divmod(k, 2)
        top = 1 - row * (high + gap)
        across = [0.0, 1.0] if n == 1 else [[0.0, 0.44], [0.56, 1.0]][column]
        out.append(("" if k == 0 else str(k + 1), across, [round(max(0.0, top - high), 4), round(top, 4)]))
    return out


def tall(n: int) -> int:
    return {1: 440, 2: 340}.get(n, 90 + 205 * ((n + 1) // 2))


def heading(d, panel: str, text: object, small: str = "") -> None:
    more = {"name": f"short:{small}"} if small else {}  # a phone has room for less
    d.note(0, 1, text, INK, **more, xref=f"x{panel} domain", yref=f"y{panel} domain", xanchor="left", yanchor="bottom", yshift=3, align="left", bgcolor="rgba(255,255,255,0)")


class Panels(Facts):
    """The answer for two or more lines of several countries: a small graph for each country."""

    graphs = {"over time": "_draw"}
    tables = {"years": "_years_table", "countries": "_countries_table"}

    def __init__(self, parts: dict[str, Lines], missing: list[str], typed: dict, story: str):
        one = next(iter(parts.values()))
        self.parts, self.missing, self.typed, self.function, self.story, self.model = parts, missing, typed, one.function, story, one.model
        self.topic, self.form, self.unit = one.topic, one.form, one.unit
        self.title = one.title.replace(f" in {the(next(iter(parts)))}", "", 1)
        self.data = pd.concat({i: p.path for i, p in parts.items()}, axis=1).sort_index()
        self.start, self.end = self.data.index[0], self.data.index[-1]
        self.text = self._said()

    @property
    def source(self) -> str:
        return "; ".join(dict.fromkeys(p.source for p in self.parts.values()))

    def _said(self) -> str:
        one = next(iter(self.parts.values()))
        parts = [f"{len(self.parts)} countries, {one._time(self.start)} to {one._time(self.end)}."]
        for i, p in list(self.parts.items())[:3]:
            last = {k: p.path[k].dropna() for k in p.path}
            told = [f"{k[:1].lower() + k[1:]} {p._number(s.iloc[-1])}" for k, s in last.items() if len(s)]
            parts.append(f"{capital(the(i))} in {one._time(max(s.index[-1] for s in last.values() if len(s)))}: {listed(told)}.")
        lost = f"Without data: {listed([the(i) for i in self.missing])}." if self.missing else ""
        return once(*parts, lost, *(p._notes_said() for p in self.parts.values()))

    def _sources(self) -> list[dict]:
        return [row for p in self.parts.values() for row in p._sources()]

    def _years_table(self, every: int | None = None) -> Table:
        one = next(iter(self.parts.values()))
        t = self.data.map(digits)
        t.columns = [f"{i}: {k[:1].lower() + k[1:]}" for i, k in t.columns]
        return Table(self.title, one._timed(t), self.text, every=every, note=one._note())

    def _countries_table(self) -> Table:
        rows = {(i, k): p.path[k].dropna() for i, p in self.parts.items() for k in p.path}
        t = pd.DataFrame({f"{i}: {k[:1].lower() + k[1:]}": {"first": digits(s.iloc[0]), "last": digits(s.iloc[-1]), "average": digits(s.mean()), "smallest": digits(s.min()), "largest": digits(s.max())} for (i, k), s in rows.items() if len(s)}).T
        return Table(self.title, t, note=f"{capital(self.unit)}. Data: {self.source}")

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        t = pd.DataFrame({f"average ({n})": f.data.mean().map(digits) for n, f in ((a, self), (b, other))}) if isinstance(other, Panels) else None
        if t is None:
            raise ValueError("One of the two shows several countries, and the other one a single country or single years. Compare two answers of the same kind.")
        t.index = [f"{i}: {k[:1].lower() + k[1:]}" for i, k in t.index]
        return Table(f"{self.title}: {a}, and {b}", t, note=f"{capital(self.unit)}. Data: {self.source}")

    def _draw(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend, seen = [], {}
        spans = [float(np.nanmax(p.path.to_numpy(float)) - np.nanmin(p.path.to_numpy(float))) for p in self.parts.values()]
        same = self.form != "log" and max(spans) <= SIMILAR * max(min(spans), 1e-9)
        whole = pd.concat([p.path for p in self.parts.values()], axis=1)
        for (i, p), (n, across, up) in zip(self.parts.items(), places_of(len(self.parts)), strict=True):
            x = p._x(p.path.index)
            for k in p.path:
                color = COLORS[list(dict.fromkeys(c for q in self.parts.values() for c in q.path)).index(k) % len(COLORS)]
                s = p.path[k]
                d.data.append({"type": "scatter", "mode": "lines+markers" if s.notna().sum() < 12 else "lines", "x": x, "y": p._at(s), "customdata": numbers(s), "xaxis": f"x{n}", "yaxis": f"y{n}", "line": {"color": color, "width": 2.3}, "marker": {"size": 6, "color": color}, "connectgaps": True, "hovertemplate": p._hover(f"{i}: {k[:1].lower() + k[1:]}")})
                seen.setdefault(k, (color, []))[1].append(len(d.data) - 1)
            keep, _ = paper("one", ["one"])
            p._y_axis(keep, whole if same else p.path, zero=True)
            p._x_axis(keep)
            d.layout[f"yaxis{n}"] = keep.layout["yaxis"] | {"title": {"text": ""}, "domain": up, "anchor": f"x{n}", "nticks": 5}
            d.layout[f"xaxis{n}"] = keep.layout["xaxis"] | {"title": {"text": ""}, "domain": across, "anchor": f"y{n}", "nticks": 4}
            heading(d, n, f"<b>{i}</b>")
        for k, (color, traces) in seen.items():
            d.legend.append({"mark": "line", "text": k, "color": color, "traces": traces})
        d.layout["margin"] |= {"r": 16, "t": 30, "b": 34, "l": 46}
        d.layout["meta"] = {"axes": f"In each small graph, the year on the horizontal axis and {short_unit(self.unit)} on the vertical axis"}
        d.source = f"{capital(short_unit(self.unit))}. {'All graphs have the same scale.' if same else 'The graphs have different scales.'} Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text), [], [], next(iter(self.parts.values()))._form_said(), height=tall(len(self.parts)))


def over_time(function: str, typed: dict, what: dict[str, What], usual: list[str], since: object = None, until: object = None, *, kind: type = Lines, **more) -> Facts:
    """Lines for one country, bars for years, and small graphs for two to six countries with several lines each."""
    year, by = typed.get("year"), typed.get("by")
    book = typed.get("country") is None and typed.get("countries") is None and typed.get("data") is None
    years = year is not None or book and more.get("year") is not None and typed.get("since") is None and typed.get("until") is None
    measures = typed.get("measure")
    several = measures is None and more.get("several") is not None or isinstance(measures, (list, tuple)) and len(measures) > 1
    names, group = asked(typed.get("country"), typed.get("countries"), usual)
    if typed.get("data") is not None and typed.get("countries") is None and typed.get("country") is None:
        from pymacro101.facts._own import _own

        names = list(dict.fromkeys(_own(typed["data"], None).country))
    names = list(dict.fromkeys(names))
    if years or by is not None or not several or group or not 1 < len(names) <= MOST_PANELS:
        return kind(function, typed, what, usual, since, until, **more)
    if typed.get("form") == "relative":
        raise ValueError('form="relative" compares countries with the United States in one line each, so choose one measure with measure=.')
    parts, missing, wrong = {}, [], None
    period = {"since": since, "until": until} if book and typed.get("since") is None and typed.get("until") is None else {}
    for i in names:
        try:
            parts[i] = kind(function, typed | {"countries": None, "country": i} | period, what, usual, **{k: v for k, v in more.items() if k != "year"})
        except ValueError as error:
            missing.append(i)
            wrong = wrong or error
    if not parts:
        raise wrong
    if len(parts) == 1:
        one = next(iter(parts.values()))
        one.typed = typed
        one.text += f" Without data: {listed([the(i) for i in missing])}." if missing else ""
        return one
    if missing and str(wrong).startswith(("Choose", "since", "form", "average", "There is no form", "There is no measure")):
        raise wrong
    return Panels(parts, missing, typed, more.get("story", ""))


__all__ = ["MOST_PANELS", "Panels", "heading", "over_time", "places_of", "tall"]
