"""What happens in the years around a crisis: the years count from the last year before it."""

from __future__ import annotations

import pandas as pd

from pymacro101._live import Graph
from pymacro101._look import INK, axis
from pymacro101._table import Table
from pymacro101.facts._core import Facts, digits, once
from pymacro101.facts._lines import COLORS
from pymacro101.facts._paper import numbers, paper
from pymacro101.facts._words import capital


class After(Facts):
    """Lines over the years before and after a crisis."""

    graphs = {"years after": "_draw"}
    tables = {"years after": "_years_table"}

    def __init__(self, function: str, typed: dict, path: pd.DataFrame, *, unit: str, what: str, source: str, topic: str, story: str, text: str, band: pd.DataFrame | None = None, bold: str | None = None, axis_name: str = "", zero: float | None = None, x: str = "Years after the last year before the crisis"):
        """path: one column for each line, and the years after the crisis as rows. band: the columns low and high of a gray area. zero: a number with a line of its own, such as 100."""
        self.function, self.typed, self.path, self.unit, self.what, self.source, self.topic, self.story = function, typed, path, unit, what, source, topic, story
        self.band, self.bold, self.axis_name, self.zero, self.x = band, bold, axis_name or capital(unit), zero, x
        self.title, self.text = topic, text
        self.path.index.name = "years after"
        self.data = path.copy() if band is None else path.join(band)

    def _sources(self) -> list[dict]:
        return [{"variable": self.what, "what it is": capital(self.what), "unit": self.unit, "years": f"{self.path.index[0]} to {self.path.index[-1]} years after", "source": self.source}]

    def _years_table(self) -> Table:
        t = self.path.copy()
        return Table(self.title, t, self.text, note=f"{capital(self.what)}: {self.unit}. Data: {self.source}", digits=4)

    def _beside(self, other: Facts) -> Table:
        if not isinstance(other, After):
            raise ValueError("One of the two follows crises, and the other one counts countries. Compare two answers of the same kind.")
        a, b = self._names_of_two(other)
        t = pd.concat([f.path.add_suffix(f" ({n})") for n, f in ((a, self), (b, other))], axis=1)
        return Table(f"{self.topic}: {a}, and {b}", t, note=f"{capital(self.what)}: {self.unit}. Data: {self.source}", digits=4)

    def _draw(self) -> Graph:
        d, _ = paper("one", ["one"])
        d.legend = []
        x = [int(i) for i in self.path.index]
        every = [self.path] + ([self.band] if self.band is not None else [])
        if self.band is not None:
            d.data.append({"type": "scatter", "mode": "lines", "x": x, "y": numbers(self.band.low), "line": {"width": 0, "color": "#d9d9d9"}, "hoverinfo": "skip"})
            d.data.append({"type": "scatter", "mode": "lines", "x": x, "y": numbers(self.band.high), "line": {"width": 0, "color": "#d9d9d9"}, "fill": "tonexty", "fillcolor": "rgba(140,140,140,0.22)", "hoverinfo": "skip"})
            d.legend.append({"mark": "square", "text": "the middle half of all crises", "color": "#d3d3d3", "traces": [0, 1]})
        for n, i in enumerate(self.path):
            color = COLORS[n % len(COLORS)]
            d.data.append({"type": "scatter", "mode": "lines+markers", "x": x, "y": numbers(self.path[i]), "line": {"color": color, "width": 3.2 if i == self.bold else 2.4}, "marker": {"size": 7, "color": color}, "hovertemplate": f"<b>{i}</b>, %{{x}} years after<br>%{{y:,.4~g}}<extra></extra>"})
            d.legend.append({"mark": "line", "text": i, "color": color, "traces": [len(d.data) - 1]})
        low, high = min(float(t.min().min()) for t in every), max(float(t.max().max()) for t in every)
        low, high = min(low, 0.0), max(high, 0.0)
        room = 0.06 * (high - low)
        d.layout["yaxis"] = axis(self.axis_name, range=[digits(low - room if low < 0 else 0), digits(high + room)], zerolinewidth=1.6)
        d.layout["xaxis"] = axis(self.x, range=[x[0] - 0.4, x[-1] + 0.4], dtick=1 if len(x) < 14 else 2, zeroline=True, zerolinecolor=INK)
        if self.zero is not None:
            d.layout["shapes"] = [{"type": "line", "xref": "paper", "x0": 0, "x1": 1, "yref": "y", "y0": self.zero, "y1": self.zero, "line": {"color": INK, "width": 1, "dash": "dot"}}]
        d.layout["margin"] |= {"r": 24}
        d.source = f"Data: {self.source}"
        return d.finish(self.title, d.story([], [], self.story, [], once(self.text)), [], [], "", height=440)


__all__ = ["After"]
