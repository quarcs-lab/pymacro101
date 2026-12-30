"""Points for two variables: one for each country, or one for each year of a country."""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro101._live import NAME, Graph, pick, words
from pymacro101._look import ALONG, BLUE, GRAY, INK, axis
from pymacro101._table import Table
from pymacro101._words import figures, near
from pymacro101.facts._ask import What, who
from pymacro101.facts._core import Facts, digits, once
from pymacro101.facts._countries import find, listed, world
from pymacro101.facts._lines import short_unit
from pymacro101.facts._paper import broken, first_of, numbers, paper, ratio_ticks, sides_of
from pymacro101.facts._study import said
from pymacro101.facts._words import capital, clean, many, named, the

LEAST = 5  # points for a line
FEW = 15  # points that all have their name in the graph
NO_CAUSE = "The line shows how the two go together. It does not prove that one is the cause of the other."


class Points(Facts):
    """The answer of a function with two variables. x and y are columns of `points`, with one row for each country or year."""

    graphs = {"points": "_draw"}
    tables = {"points": "_points_table"}

    def __init__(self, function: str, typed: dict, points: pd.DataFrame, x: What, y: What, *, usual: list[str], when: str = "", years_of: str = "", log: tuple[bool, bool] = (False, False), topic: str = "", story: str = "", source: str = "", note: str = "", below: str = "", line: bool = True, equal: bool = False, meaning: tuple[str, str] = ("", ""), also: dict[str, str] | None = None):
        """also: one more sentence about a country. years_of: the country whose years are the points. log: ratio scales for x and for y."""
        self.function, self.typed, self.x, self.y, self.when, self.years_of, self.log = function, typed, x, y, when, years_of, log
        self.topic, self.story, self.source, self.note, self.usual, self.equal = topic, story, source, note, usual, equal
        self.below, self.also = f"{below} " if below else "", also or {}
        self.same = meaning[0] or "both numbers are equal"  # what the line of equal numbers means
        self.above = meaning[1]  # what a point above this line means
        t = points.rename(columns={x.column: "x", y.column: "y"})[["x", "y"]].replace([np.inf, -np.inf], np.nan)
        self.asked, self.words, self.marked = [], "years", None
        if not years_of:
            if typed.get("data") is not None:  # all countries of the table of a student
                usual = [str(i) for i in t.dropna().index]
            w = who(typed.get("country"), typed.get("countries"), usual, t.reset_index())
            if typed.get("countries") is None:  # country= marks one of the usual countries
                w.names = list(dict.fromkeys([*usual, *w.names]))
            self.asked, self.words, self.marked = w.asked, w.words or "countries", w.marked
            t = t.reindex([i for i in w.names if i in t.index])
        t = t.dropna()
        self.missing = [i for i in self.asked if i not in t.index] if typed.get("countries") is not None or typed.get("country") is not None else []
        self.missing = [i for i in self.missing if typed.get("countries") is not None or i == self.marked]
        if self.marked and self.marked not in t.index:
            raise ValueError(f"The data have no complete numbers of {the(self.marked)} for this graph. Choose other years, or another country.")
        if len(t) < 2:
            raise ValueError(f"The data have too few {'years' if years_of else 'countries'} for this choice: {len(t)}. Choose more {'years' if years_of else 'countries'}.")
        self.points = t
        self.slope = self._slope() if line and len(t) >= LEAST else None
        self.data = t.rename(columns={"x": x.column, "y": y.column})
        self.worlds = ("points",) if not years_of else ()
        self.text = self._said()

    def _places(self) -> tuple[np.ndarray, np.ndarray]:
        return tuple(np.log2(self.points[i].to_numpy(dtype=float)) if log else self.points[i].to_numpy(dtype=float) for i, log in zip("xy", self.log, strict=True))

    def _slope(self) -> tuple[float, float]:
        """The line that lies closest to all points: its slope, and its height at zero."""
        x, y = self._places()
        if np.ptp(x) == 0:
            return None
        b, a = np.polyfit(x, y, 1)
        return float(b), float(a)

    @property
    def title(self) -> str:
        return self.topic + (f" in {the(self.years_of)}" if self.years_of else "")

    def _number(self, w: What, v: float) -> str:
        if w.money:
            return f"${near(v):,.0f}"
        return said(v, 2 if 0 < abs(v) < 1 and w.unit.startswith("for ") else 1) + (" percent" if w.unit.startswith("percent") and w.unit != "percentage points" else " points" if w.unit.startswith(("percentage points", "points")) else "" if " for " not in f" {w.unit}" else f" {w.unit}")

    def _pair(self, i: object) -> str:
        return f"{self.x.short} {self._number(self.x, self.points.x[i])}, {self.y.short} {self._number(self.y, self.points.y[i])}"

    def _count(self) -> str:
        return f"{len(self.points)} {self.words}"

    def _slope_said(self) -> str:
        if self.slope is None:
            return ""
        b = self.slope[0]
        where = "Where" if not self.years_of else "In years in which"
        verb = "are" if many(self.x.short) else "is"
        step = f"{verb} twice as {'many' if many(self.x.short) else 'large'}" if self.log[0] else f"{verb} 1 point higher"
        size = f"{said(100 * (2 ** abs(b) - 1))} percent" if self.log[1] else f"{figures(abs(b), 2):g} points"
        return f"{where} {named(self.x.short)} {step}, {named(self.y.short)} is on average {size} {'higher' if b >= 0 else 'lower'}."

    def _said(self) -> str:
        first = f"{self._count()}{', ' + self.when if self.when else ''}."
        mine = f"{capital(the(self.marked))}: {self._pair(self.marked)}." if self.marked else ""
        also = self.also.get(self.marked, "")
        lost = f"Without data: {listed([the(i) for i in self.missing[:8]])}." if self.missing else ""
        up = int((self.points.y > self.points.x * (1 + 1e-9)).sum()) if self.equal else 0
        over = f"{up} of them lie above the line of equal numbers{f': {self.above}' if self.above else ''}." if self.equal else ""
        notes = "" if self.typed.get("data") is not None else once(self.x.note, self.y.note, *(f.note for f in dict.fromkeys((*self.x.files, *self.y.files))))
        return once(first, self._slope_said(), over, mine, also, lost, self.note, notes, NO_CAUSE if self.slope else "")

    def _sources(self) -> list[dict]:
        return [{"variable": w.short, "what it is": capital(w.name), "unit": w.unit, "years": self.when, "source": self.source} for w in (self.x, self.y)]

    def _points_table(self, every: int | None = None) -> Table:
        t = self.points.rename(columns={"x": self.x.short, "y": self.y.short})
        t.index.name = "year" if self.years_of else "country"
        note = f"{capital(self.x.name)}: {self.x.unit}. {capital(self.y.name)}: {self.y.unit}. Data: {self.source}"
        if not self.years_of and every is None and len(t) > 12:
            return Table(self.title, t.head(12), self.text, note=f"The first 12 of {len(t)} countries. With every=1, the table shows all of them. {note}", digits=4)
        return Table(self.title, t, self.text, every=every, note=note, digits=4)

    def _beside(self, other: Facts) -> Table:
        a, b = self._names_of_two(other)
        rows = {n: {"points": len(f.points), f"average of {self.x.short}": f.points.x.mean(), f"average of {self.y.short}": f.points.y.mean(), "slope of the line": f.slope[0] if f.slope else float("nan")} for n, f in ((a, self), (b, other))}
        return Table(self.topic, pd.DataFrame(rows).T, note=f"Data: {self.source}", digits=4)

    def _axis(self, w: What, at: np.ndarray, log: bool, up: bool = False) -> dict:
        room = 0.06 * float(np.ptp(at)) or 1.0
        low, high = float(at.min()) - room, float(at.max()) + room
        name = f"{capital(w.short)} ({short_unit(w.unit)}{', ratio scale' if log else ''})"
        name = broken(name, 46 if up else 50)
        if log:
            places, names = ratio_ticks(2**low, 2**high, w.money)
            return axis(name, range=[clean(round(low, 4)), clean(round(high, 4))], tickvals=places, ticktext=names, zeroline=False)
        return axis(name, range=[digits(low), digits(high)], zerolinewidth=1.6)

    def _draw(self, country: str | None = None) -> Graph:
        t = self.points
        names = [str(i) for i in t.index]
        me_ = names[-1] if self.years_of else self.marked or first_of(names)
        if country is not None:
            me_ = country if country in names else find(country, world(), names)
        d, places = paper(me_, names, "Find a year" if self.years_of else "Find a country")
        if self.years_of:
            places["list"] = [i | {"the": i["name"]} for i in places["list"]]
        me = d.now("me")
        px, py = self._places()
        xs, ys = d.table("x", numbers(px, 5)), d.table("y", numbers(py, 5))
        told = [f"{capital(self.x.short)}: {self._number(self.x, a)}<br>{capital(self.y.short)}: {self._number(self.y, b)}" for a, b in zip(t.x, t.y, strict=True)]
        d.legend = []
        if self.slope:
            b, a = self.slope
            ends = [float(px.min()), float(px.max())]
            d.data.append({"type": "scatter", "mode": "lines", "x": numbers(ends, 5), "y": numbers([a + b * v for v in ends], 5), "line": {"color": INK, "width": 2}, "hoverinfo": "skip"})
            d.legend.append({"mark": "line", "text": "the line closest to all points", "color": INK, "traces": [0]})
        if self.equal:
            both = [max(float(px.min()), float(py.min())), min(float(px.max()), float(py.max()))]
            ends = [min(float(px.min()), float(py.min())), max(float(px.max()), float(py.max()))] if both[0] > both[1] else both
            d.data.append({"type": "scatter", "mode": "lines", "x": numbers(ends, 5), "y": numbers(ends, 5), "line": {"color": INK, "width": 1.6, "dash": "dash"}, "hoverinfo": "skip"})
            d.legend.append({"mark": "dash", "text": self.same, "color": INK, "traces": [len(d.data) - 1]})
        few = len(names) <= FEW and not self.years_of
        sides = sides_of(names, px, py) if few else "top center"
        dots = {"color": GRAY if not self.years_of else BLUE, "size": 8, "opacity": 0.75, "line": {"color": "white", "width": 1}}
        d.data.append({"type": "scatter", "mode": "markers+text" if few else "markers", "x": xs, "y": ys, "text": names, "textposition": sides, "textfont": {"size": 12}, "cliponaxis": False, "customdata": told, "marker": dots, "hovertemplate": "<b>%{text}</b><br>%{customdata}<extra></extra>"})
        x, y = pick(me, xs), pick(me, ys)
        d.dot(x, y, "", "top center", BLUE if not self.years_of else ALONG, words("<b>", NAME, "</b><br>", pick(me, d.table("told", told))), cliponaxis=True)
        d.data[-1]["marker"]["size"] = 13
        if not few:
            d.note(x, y, words("<b>", NAME, "</b>"), BLUE if not self.years_of else ALONG, yanchor="bottom", yshift=9)
        d.layout["xaxis"], d.layout["yaxis"] = self._axis(self.x, px, self.log[0]), self._axis(self.y, py, self.log[1], up=True)
        d.layout["margin"] |= {"r": 24}
        each = [f"{capital(the(i)) if not self.years_of else i}: {self._pair(k)}.{' ' + self.also[i] if i in self.also else ''}" for i, k in zip(names, t.index, strict=True)]
        first = words(self._slope_said() + " " if self.slope else "", pick(me, d.table("each", each)))
        d.source = f"{self._count()}{', ' + self.when if self.when else ''}. {self.below}Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], first), [], [], "", places=places, height=480)


__all__ = ["Points"]
