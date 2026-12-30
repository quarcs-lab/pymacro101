"""Two variables of the same country: one point for each year, and the same numbers over time."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd

from pymacro101._live import Graph
from pymacro101._look import ALONG, BLUE, INK, axis
from pymacro101._table import Table
from pymacro101._words import figures, near
from pymacro101.facts._ask import What, asked, when, who, year_of, years_of
from pymacro101.facts._core import Facts, digits, once
from pymacro101.facts._countries import listed
from pymacro101.facts._lines import Lines, short_unit
from pymacro101.facts._own import own_table
from pymacro101.facts._panels import MOST_PANELS, heading, places_of, tall
from pymacro101.facts._paper import numbers, paper, ratio_ticks
from pymacro101.facts._points import LEAST, NO_CAUSE, Points
from pymacro101.facts._study import said
from pymacro101.facts._words import capital, clean, named, small_start, the


def amount(w: What, v: float) -> str:
    """A number of this variable inside a sentence."""
    if w.money:
        return f"${near(v):,.0f}"
    text = said(v, 2 if 0 < abs(v) < 1 else 1)
    if w.unit == "percentage points":
        return text + (" point" if text in ("1", "−1") else " points")
    return text + (" percent" if w.unit.startswith("percent") else "")


def table_of(what: tuple[What, ...], typed: dict) -> tuple[pd.DataFrame, str]:
    """The numbers of the library, or the ones of the student, and where they come from."""
    if typed.get("data") is not None:
        t = own_table(typed["data"], typed.get("country"), list(what))
        return t, "your table"
    f = what[0].files[0]
    return f.table()[["country", "time", *(w.column for w in what)]], f.source


def people_of(typed: dict, usual: list[str], table: pd.DataFrame):
    own = typed.get("data") is not None
    return who(typed.get("country"), typed.get("countries"), list(dict.fromkeys(table.country)) if own else usual, table)


def is_group(typed: dict, usual: list[str]) -> bool:
    names, group = asked(typed.get("country"), typed.get("countries"), usual)
    return bool(group) or len(set(names)) > MOST_PANELS


class Years(Facts):
    """Points for the years of one to six countries, and the two lines behind them."""

    tables = {"years": "_years_table", "countries": "_countries_table"}

    def __init__(self, function: str, typed: dict, x: What, y: What, usual: list[str], since: int | None = None, until: int | None = None, *, over: tuple[What, ...] | None = None, first: str = "points", topic: str = "", story: str = "", ratio: bool = False):
        """over: the variables of the lines over time, when they are not the ones of the points. first: the graph that comes first. ratio: the lines can have a ratio scale, when a few years are very large."""
        self.function, self.typed, self.x, self.y, self.topic, self.story, self.ratio = function, typed, x, y, topic, story, ratio
        self.over = over or (x, y)
        when(typed.get("since"), typed.get("until"))
        table, self.source = table_of(tuple(dict.fromkeys((x, y, *(self.over if typed.get("data") is None else ())))), typed)
        if typed.get("data") is not None:
            self.over = (x, y)
        self.people = people_of(typed, usual, table)
        book = typed.get("country") is None and typed.get("countries") is None and typed.get("data") is None
        own_years = typed.get("since") is None and typed.get("until") is None
        a = since if book and own_years else year_of("since", typed.get("since"))
        b = until if book and own_years else year_of("until", typed.get("until"), True)
        t = table[table.country.isin(self.people.names)].set_index("time").sort_index()
        t = t.loc[a:b] if a is not None or b is not None else t
        self.frames, self.lines, self.missing = {}, {}, []
        for i in self.people.names:
            one = t[t.country == i]
            points = one[[x.column, y.column]].dropna().set_axis(["x", "y"], axis=1)
            if len(points) < 2:
                self.missing.append(i)
                continue
            self.frames[i], self.lines[i] = points, one[[w.column for w in self.over]].dropna(how="all")
        if not self.frames:
            raise ValueError(f"The data have no years with both {named(x.name)} and {named(y.name)} for {listed([the(i) for i in self.people.names[:3]])}{' in this period' if a or b else ''}. They have {listed(sorted(table.dropna().country.unique())[:12]) if table.dropna().country.nunique() <= 12 else f'{table.dropna().country.nunique()} other countries'}.")
        self.slopes = {i: self._line(f) for i, f in self.frames.items()}
        self.start, self.end = min(f.index[0] for f in self.frames.values()), max(f.index[-1] for f in self.frames.values())
        self.data = pd.concat({i: f.set_axis([x.column, y.column], axis=1) for i, f in self.frames.items()}, names=["country", "year"])
        if len(self.frames) == 1:
            self.data = self.data.droplevel(0)
        names = ("points", "over time") if first == "points" else ("over time", "points")
        self.graphs = {i: {"points": "_draw_points", "over time": "_draw_lines"}[i] for i in names}
        self.text = self._said()

    @staticmethod
    def _line(f: pd.DataFrame) -> tuple[float, float] | None:
        """The line that lies closest to all points: its slope, and its height at zero."""
        if len(f) < LEAST or np.ptp(f.x) == 0:
            return None
        b, a = np.polyfit(f.x, f.y, 1)
        return float(b), float(a)

    @property
    def title(self) -> str:
        return self.topic + (f" in {the(next(iter(self.frames)))}" if len(self.frames) == 1 else "")

    def _slope_said(self, i: str) -> str:
        b = self.slopes[i]
        if b is None:
            return ""
        size = figures(abs(b[0]), 2)
        return f"{capital(the(i))}: where {named(self.x.name)} is 1 point higher, {named(self.y.name)} is on average {size:g} points {'higher' if b[0] >= 0 else 'lower'}."

    def _said(self) -> str:
        one = len(self.frames) == 1
        first = f"{capital(the(next(iter(self.frames))))}, {self.start} to {self.end}." if one else f"{len(self.frames)} countries, {self.start} to {self.end}. Each point is one year."
        lost = f"Without data: {listed([the(i) for i in self.missing])}." if self.missing else ""
        last = []
        if one and next(iter(self.graphs)) == "over time":
            t = next(iter(self.lines.values()))
            last = [f"{capital(w.short)}: from {amount(w, s.iloc[0])} in {s.index[0]} to {amount(w, s.iloc[-1])} in {s.index[-1]}{f', and at most {amount(w, s.max())} in {s.idxmax()}' if s.max() > max(s.iloc[0], s.iloc[-1]) else ''}." for w in self.over if len(s := t[w.column].dropna())]
        return once(first, *last, *([] if next(iter(self.graphs)) == "over time" else [self._slope_said(i) for i in self.frames]), lost, self.x.note, self.y.note, "" if self.typed.get("data") is not None else self.x.files[0].note, NO_CAUSE if any(self.slopes.values()) and next(iter(self.graphs)) == "points" else "")

    def _sources(self) -> list[dict]:
        return [{"variable": w.short, "what it is": capital(w.name), "unit": w.unit, "years": f"{self.start} to {self.end}", "source": self.source} for w in dict.fromkeys((self.x, self.y, *self.over))]

    def _units(self) -> str:
        return f"{capital(self.x.name)}: {self.x.unit}. {capital(self.y.name)}: {self.y.unit}. Data: {self.source}"

    def _years_table(self, every: int | None = None) -> Table:
        t = pd.concat(dict(self.frames), axis=1).sort_index()
        one = len(self.frames) == 1
        t.columns = [({"x": self.x.short, "y": self.y.short}[k] if one else f"{i}: {({'x': self.x.short, 'y': self.y.short})[k]}") for i, k in t.columns]
        t.index.name = "year"
        return Table(self.title, t, self.text, every=every, note=self._units(), digits=4)

    def _countries_table(self) -> Table:
        rows = {i: {"years": str(len(f)), f"average of {self.x.short}": f.x.mean(), f"average of {self.y.short}": f.y.mean(), "slope of the line": self.slopes[i][0] if self.slopes[i] else float("nan")} for i, f in self.frames.items()}
        t = pd.DataFrame(rows).T
        for c in list(t)[1:]:
            t[c] = t[c].astype(float)
        t.index.name = "country"
        return Table(self.title, t, note=self._units(), digits=4)

    def _beside(self, other: Facts) -> Table:
        if not isinstance(other, Years):
            raise ValueError("One of the two shows the years of a country, and the other one many countries. Compare two answers of the same kind.")
        a, b = self._names_of_two(other)
        t = pd.concat([f._countries_table().data.add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1) if hasattr(self._countries_table(), "data") else None
        if t is None:
            t = pd.DataFrame({f"slope of the line ({n})": {i: s[0] if s else float("nan") for i, s in f.slopes.items()} for n, f in ((a, self), (b, other))})
        return Table(f"{self.topic}: {a}, and {b}", t, note=self._units(), digits=4)

    def _draw_points(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        every = pd.concat(self.frames.values())
        ends = []
        for v in (every.x, every.y):
            low, high = min(0.0, float(v.min())), max(0.0, float(v.max()))
            room = 0.06 * (high - low)
            ends.append([digits(low - room), digits(high + room)])
        n_ = len(self.frames)
        for (i, f), (n, across, up) in zip(self.frames.items(), places_of(n_), strict=True):
            told = [f"{t}<br>{capital(self.x.short)}: {amount(self.x, a)}<br>{capital(self.y.short)}: {amount(self.y, b)}" for t, a, b in zip(f.index, f.x, f.y, strict=True)]
            if line := self.slopes[i]:
                ab = [float(f.x.min()), float(f.x.max())]
                d.data.append({"type": "scatter", "mode": "lines", "x": numbers(ab), "y": numbers([line[1] + line[0] * v for v in ab]), "xaxis": f"x{n}", "yaxis": f"y{n}", "line": {"color": INK, "width": 2}, "hoverinfo": "skip"})
            d.data.append({"type": "scatter", "mode": "markers", "x": numbers(f.x), "y": numbers(f.y), "customdata": told, "xaxis": f"x{n}", "yaxis": f"y{n}", "marker": {"size": 8 if n_ == 1 else 6, "color": BLUE, "opacity": 0.75, "line": {"color": "white", "width": 0.8}}, "hovertemplate": f"<b>{i}</b>, %{{customdata}}<extra></extra>"})
            names = [f"{capital(w.short)} ({short_unit(w.unit)})" for w in (self.x, self.y)] if n_ == 1 else ["", ""]
            d.layout[f"xaxis{n}"] = axis(names[0], range=ends[0], zerolinewidth=1.4, domain=across, anchor=f"y{n}", nticks=8 if n_ == 1 else 5)
            d.layout[f"yaxis{n}"] = axis(names[1], range=ends[1], zerolinewidth=1.4, domain=up, anchor=f"x{n}", nticks=8 if n_ == 1 else 5)
            if n_ > 1:
                slope = f"  slope {said(self.slopes[i][0], 2)}" if self.slopes[i] else ""
                heading(d, n, f"<b>{i}</b>{slope}", f"<b>{i}</b><br>{slope.strip()}" if slope else "")
        if any(self.slopes.values()):
            d.legend.append({"mark": "line", "text": "the line closest to all points", "color": INK, "traces": [k for k, t in enumerate(d.data) if t["mode"] == "lines"]})
        d.legend.append({"mark": "point", "text": "one year", "color": BLUE, "traces": [k for k, t in enumerate(d.data) if t["mode"] == "markers"]})
        d.layout["margin"] |= {"r": 16} | ({"t": 44, "b": 34, "l": 46} if n_ > 1 else {})
        if n_ > 1:
            d.layout["meta"] = {"axes": f"In each small graph, {self.x.name} ({short_unit(self.x.unit)}) on the horizontal axis and {self.y.name} ({short_unit(self.y.unit)}) on the vertical axis"}
        d.source = f"Left to right: {self.x.name}, {short_unit(self.x.unit)}. Bottom to top: {self.y.name}, {short_unit(self.y.unit)}. {'All graphs have the same scale. ' if n_ > 1 else ''}Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self._short()), [], [], "", height=tall(n_) + (20 if n_ == 1 else 0))

    def _short(self) -> str:
        """In small graphs, the slopes stand above them."""
        return self.text if len(self.frames) == 1 else once(f"{len(self.frames)} countries, {self.start} to {self.end}. Each point is one year, and the slope says how many points {named(self.y.name)} differs where {named(self.x.name)} is 1 point higher.", NO_CAUSE)

    def _draw_lines(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        colors, traces = (BLUE, ALONG), {0: [], 1: []}
        n_ = len(self.frames)
        spans, logs = [], {}
        for i, t in self.lines.items():
            v = t.to_numpy(float).ravel()
            v = v[~np.isnan(v)]
            logs[i] = self.ratio and v.min() > 0 and v.max() > 20 * np.quantile(v, 0.6)
            spans.append(v.max() - min(v.min(), 0))
        same = max(spans) <= 3 * min(spans) and not any(logs.values())
        whole = np.concatenate([t.to_numpy(float).ravel() for t in self.lines.values()])
        for (i, t), (n, across, up) in zip(self.lines.items(), places_of(n_), strict=True):
            for k, w in enumerate(self.over):
                s = t[w.column]
                y = np.log2(s) if logs[i] else s
                d.data.append({"type": "scatter", "mode": "lines+markers" if len(s) < 25 else "lines", "x": [int(v) for v in t.index], "y": numbers(y, 5), "customdata": [amount(w, v) if v == v else None for v in s], "xaxis": f"x{n}", "yaxis": f"y{n}", "connectgaps": False, "line": {"color": colors[k], "width": 2.4}, "marker": {"size": 6, "color": colors[k]}, "hovertemplate": f"<b>{i}</b>, %{{x}}<br>{capital(w.short)}: %{{customdata}}<extra></extra>"})
                traces[k].append(len(d.data) - 1)
            v = whole if same else t.to_numpy(float).ravel()
            low, high = float(np.nanmin(v)), float(np.nanmax(v))
            name = capital(short_unit(self.over[0].unit)) if n_ == 1 else ""
            if logs[i]:
                places, texts = ratio_ticks(low / 1.1, high * 1.15)
                d.layout[f"yaxis{n}"] = axis(f"{name}, ratio scale" if name else "", range=[clean(round(float(np.log2(low / 1.1)), 4)), clean(round(float(np.log2(high * 1.15)), 4))], tickvals=places, ticktext=texts, zeroline=False)
            else:
                room = 0.05 * (max(high, 0) - min(low, 0))
                d.layout[f"yaxis{n}"] = axis(name, range=[digits(min(low - room, 0)), digits(max(high + room, 0))], zerolinewidth=1.4, nticks=8 if n_ == 1 else 5)
            d.layout[f"yaxis{n}"] |= {"domain": up, "anchor": f"x{n}"}
            d.layout[f"xaxis{n}"] = axis("Year" if n_ == 1 else "", range=[int(t.index[0]) - 0.6, int(t.index[-1]) + 0.6], zeroline=False, domain=across, anchor=f"y{n}", nticks=8 if n_ == 1 else 4, tickformat="d")
            if n_ > 1:
                heading(d, n, f"<b>{i}</b>")
        d.legend = [{"mark": "line", "text": w.short, "color": colors[k], "traces": traces[k]} for k, w in enumerate(self.over)]
        d.layout["margin"] |= {"r": 16} | ({"t": 30, "b": 34, "l": 46} if n_ > 1 else {})
        if n_ > 1:
            d.layout["meta"] = {"axes": f"In each small graph, the year on the horizontal axis and {short_unit(self.over[0].unit)} on the vertical axis"}
        units = f"{capital(short_unit(self.over[0].unit))}. " if n_ > 1 else ""
        scales = ("All graphs have the same scale. " if same else "The graphs have different scales. ") if n_ > 1 else ""
        d.source = f"{units}{scales}Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], self.text if n_ == 1 else self._last_said()), [], [], "on a ratio scale, equal distances are equal changes in percent" if any(logs.values()) else "", height=tall(n_))

    def _last_said(self) -> str:
        parts = [f"{len(self.lines)} countries, {self.start} to {self.end}."]
        for i, t in list(self.lines.items())[:3]:
            s = t.dropna()
            if len(s):
                parts.append(f"{capital(the(i))} in {s.index[-1]}: {listed([f'{small_start(w.short)} {amount(w, s[w.column].iloc[-1])}' for w in self.over])}.")
        return " ".join(parts)


class Bars(Lines):
    """Bars for numbers that belong to a whole period, such as the cut of an interest rate in a crisis."""

    def __init__(self, function: str, typed: dict, frame: pd.DataFrame, whats: dict[str, What], usual: list[str], period: str, *, source: str, note: str = "", inside: str = "", sample: str = "", **more):
        """frame: one row for each country, and one column for each measure. period: the words that take the place of a year. inside: the same in a sentence."""
        from dataclasses import replace

        from pymacro101.facts._files import File

        long = frame.rename_axis("country").reset_index().assign(year=1)
        f = File(lambda: long, {w.column: w.column for w in whats.values()}, source, note=note)
        whats = {k: replace(w, files=(f,)) for k, w in whats.items()}
        self.period, self.inside = period, inside or f"in {period}"
        fake = {k: typed.get(k) for k in ("countries", "country", "by", "measure", "form")} | {"year": 1}
        self.real = typed
        super().__init__(function, fake, whats if len(whats) > 1 else next(iter(whats.values())), usual, year=1, several=list(whats) if len(whats) > 1 and typed.get("measure") is None else None, **more)
        self.typed = typed
        self.data = self.path.copy()

    def _bars(self, wide: pd.DataFrame, names: list[str], as_book: bool) -> None:
        super()._bars(wide, names, as_book)
        self.path = self.path.rename(columns={"1": self.period})

    def _in_years(self, key: str) -> str:
        return capital(self.inside)

    def _sources(self) -> list[dict]:
        return [row | {"years": self.period} for row in super()._sources()]

    def _beside(self, other: Facts) -> Table:
        if not isinstance(other, Bars):
            raise ValueError("One of the two shows many countries, and the other one the years of a country. Compare two answers of the same kind.")
        a, b = self._names_of_two(other)
        t = pd.concat([f.path.set_axis([f"{c} ({n})" if len(f.path.columns) > 1 else n for c in f.path], axis=1) for n, f in ((a, self), (b, other))], axis=1)
        return Table(f"{self.title}: {a}, and {b}", t, note=self._note(), digits=4)


def slopes(function: str, typed: dict, x: What, y: What, usual: list[str], *, least: int = 15, keep: Callable[[pd.DataFrame], pd.Series] | None = None, topic: str, story: str) -> Bars:
    """For a group of countries: the slope of the line of each country, because its years have little to do with the years of another one."""
    table, source = table_of((x, y), typed)
    people = people_of(typed, usual, table)
    a, b = year_of("since", typed.get("since")), year_of("until", typed.get("until"), True)
    t = table[table.country.isin(people.names)].dropna()
    t = t[(t.time >= (a or -9999)) & (t.time <= (b or 9999))]
    if keep is not None and typed.get("data") is None:
        t = t[keep(t)]
    rows = {}
    for i, f in t.groupby("country"):
        f = f.rename(columns={x.column: "x", y.column: "y"})
        line = Years._line(f) if len(f) >= least else None
        if line:
            rows[i] = line[0]
    if not rows:
        raise ValueError(f"No country of this choice has {least} years with both variables. Choose more years, or other countries.")
    period = f"{t.time.min()} to {t.time.max()}"
    what = {"slope": What("slope", f"slope: {small_start(topic)}", f"points for each point of {x.name}", (), note=f"The slope says how many points {named(y.name)} differs where {named(x.name)} is 1 point higher. Each country has at least {least} years. {NO_CAUSE}")}
    return Bars(function, typed, pd.DataFrame({"slope": rows}), what, people.names, period, source=source, inside=f"from {period}", topic=topic, story=story)


def cross(function: str, typed: dict, x: What, y: What, usual: list[str], *, since: int | None = None, until: int | None = None, year: object = None, mean: str = "average", keep: Callable[[pd.DataFrame], pd.Series] | None = None, full: bool | Callable[[int, int], set[str]] = True, gaps: str = "", **more) -> Points:
    """One point for each country: one year, or an average of some years.

    mean: "average", or "rate" for the steady rate that gives the same result over all years.
    full: a country needs a number for every year of the period. A function gives the countries for a period. keep: which rows count.
    gaps: why some countries have fewer years. Then a sentence below the graph names them."""
    table, source = table_of((x, y), typed)
    if typed.get("data") is not None and year is not None:  # the last year of the table of a student
        year = int(table.time.max())
    typed_year = typed.get("year") if typed.get("year") is not None else year
    if typed_year is not None and (typed.get("since") is not None or typed.get("until") is not None):
        if typed.get("year") is not None:
            raise ValueError("Choose years with year=, or a period with since= and until=, and not both.")
        typed_year = None
    if typed_year is not None:
        chosen = years_of(typed_year)
        if len(chosen) != 1:
            raise ValueError("This graph has one point for each country, so it shows one year, such as year=2020, or the average of a period, such as year=(2010, 2019).")
        a, b = chosen[0]
    else:
        when(typed.get("since"), typed.get("until"))
        a = year_of("since", typed.get("since")) if typed.get("since") is not None else since
        b = year_of("until", typed.get("until"), True) if typed.get("until") is not None else until
        a, b = a if a is not None else int(table.time.min()), b if b is not None else int(table.time.max())
    have = table.dropna()
    if a > have.time.max() or b < have.time.min() or a == b and a not in set(have.time):
        raise ValueError(f"The data have both numbers from {have.time.min()} to {have.time.max()}. Choose years from them.")
    t = have[have.time.between(a, b)]
    if keep is not None and typed.get("data") is None:
        t = t[keep(t)]
    if callable(full) and typed.get("data") is None:
        t = t[t.country.isin(full(a, b))]
    elif full:
        n = t.groupby("country").time.nunique()
        t = t[t.country.isin(n[n == n.max()].index)]
    if mean == "rate" and a != b:
        points = t.assign(**{w.column: np.log1p(t[w.column] / 100) for w in (x, y)}).groupby("country")[[x.column, y.column]].mean()
        points = 100 * (np.exp(points) - 1)
    else:
        points = t.groupby("country")[[x.column, y.column]].mean()
    years = t.groupby("country").time.nunique()
    short = years[years < years.max()] if gaps else years[:0]
    fewer = [f"{listed([the(i) for i in f.index])} {'have' if len(f) > 1 else 'has'} {k} years and not {years.max()}" for k, f in short.groupby(short)]
    note = f"{capital(', and '.join(fewer))}, because {gaps}." if fewer else ""
    period = str(a) if a == b else f"average of {t.time.min()} to {t.time.max()}"
    return Points(function, typed, points, x, y, usual=usual, when=period, source=source, below=note, **more)


__all__ = ["Bars", "Years", "amount", "cross", "is_group", "people_of", "slopes", "table_of"]
