"""The production model: how tools, people, and productivity become income.

    Y = A K^(1/3) L^(2/3)      the whole economy
    y = A k^(1/3)              one person, with y = Y / L and k = K / L

Each tool earns its extra output, the rent r. Each person earns their extra output, the wage w.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from plotly.subplots import make_subplots

from pymacro101._data import PENN, YEAR, data, find_country
from pymacro101._look import BLUE, GRAY, INK, QUIET, dot, figure, line
from pymacro101._model import Model, Result, clean, show, suggest, the


class Production(Model):
    """An economy that turns tools and people into output. Make one with `pm.production()`."""

    inputs = ("A", "k", "K", "L")
    meaning = {
        "A": "productivity",
        "K": "number of tools",
        "L": "number of people",
        "Y": "output",
        "k": "tools per person",
        "y": "income per person",
        "r": "rent of a tool",
        "w": "wage of a person",
    }
    graphs = {
        "income": "_draw_income",
        "output": "_draw_output",
        "extra": "_draw_extra",
        "markets": "_draw_markets",
        "shares": "_draw_shares",
        "world": "_draw_world",
    }
    sliders = {"A": [1, 1.5, 2, 2.5, 3, 4, 5, 6], "k": [1, 2, 4, 8, 16, 27, 40, 64]}

    def __init__(self, name: str, A: float, k: float, L: float | None = None, country: bool = False):
        self.name, self.country = name, country
        self.unit = " (United States = 1)" if country else ""
        self._whole = L is not None  # False: the model describes one person
        self.A, self.L = self._number("A", A), self._number("L", 1 if L is None else L)
        self.K = clean(self._number("k", k) * self.L)

    # The economics ---------------------------------------------------------------------

    @property
    def Y(self) -> float:
        """Output of the economy: the production function."""
        return clean(self.A * np.cbrt(self.K) * np.cbrt(self.L) ** 2)

    @property
    def k(self) -> float:
        """Tools per person."""
        return clean(self.K / self.L)

    @property
    def y(self) -> float:
        """Income per person."""
        return clean(self.A * np.cbrt(self.k))

    @property
    def r(self) -> float:
        """The rent of a tool: what one more tool adds to output."""
        return clean(self.Y / self.K / 3)

    @property
    def w(self) -> float:
        """The wage: what one more person adds to output."""
        return clean(2 * self.Y / self.L / 3)

    def _letters(self) -> list[str]:
        return ["A", "K", "L", "Y", "k", "y", "r", "w"] if self._whole else ["A", "k", "y", "r", "w"]

    def _set(self, new: dict[str, float]) -> None:
        if "k" in new and "K" in new:
            raise ValueError("Give tools per person (k) or all tools (K), but not both.")
        if ("K" in new or "L" in new) and not self._whole:
            raise ValueError(
                "This model describes one person, so it has no K and no L. "
                "Start with pm.production(A=2, K=800, L=100) to study a whole economy."
            )
        self.A, self.L = new.get("A", self.A), new.get("L", self.L)
        if "K" in new:
            self.K = new["K"]
        elif "k" in new:
            self.K = clean(new["k"] * self.L)

    def _text(self) -> str:
        """The same model as a student writes it."""
        rows = [f"A = {self.A:.12g}"]
        if self._whole:
            rows += [
                f"K = {self.K:.12g}",
                f"L = {self.L:.12g}",
                "Y = A K^(1/3) L^(2/3)",
                "r = 1/3 × Y / K",
                "w = 2/3 × Y / L",
                "k = K / L",
                "y = A k^(1/3)",
            ]
        else:
            rows += [f"k = {self.k:.12g}", "y = A k^(1/3)", "r = 1/3 × y / k", "w = 2/3 × y"]
        return "\n".join(rows)

    def _along(self, x: str, values: np.ndarray, y: str) -> np.ndarray:
        if (x, y) == ("k", "y"):
            return self.A * np.cbrt(values)
        if (x, y) == ("K", "Y"):
            return self.A * np.cbrt(values) * np.cbrt(self.L) ** 2
        return super()._along(x, values, y)

    def plot(self, graph: str | None = None, slider: str | dict[str, list[float]] | None = None):
        """Draw a key graph of the model.

        graph: "income" (the main graph), "output", "extra", "markets", "shares", or "world" for a real country.
        slider: a letter that you want to move with the mouse, such as slider="A".
        """
        graph = graph or "income"
        if graph not in self.graphs:
            raise ValueError(
                f"There is no graph {graph!r}.{suggest(graph, self.graphs)} You can draw: {', '.join(self.graphs)}."
            )
        draw = getattr(type(self), self.graphs[graph])
        return draw(self) if slider is None else self._with_slider(draw, slider)

    def compare(self, *others) -> Result:
        """How many times as high is this income, and why?

        The gap in income is the gap in productivity times the part that comes from tools:
        y1 / y2 = (A1 / A2) × (k1 / k2)^(1/3)

        For a country, you can write names: usa.compare("India", "Brazil").
        """
        if not others:
            raise ValueError("Compare with at least one other economy, for example mainland.compare(islandia).")
        others = tuple(production(country=o) if isinstance(o, str) else o for o in others)
        for o in others:
            if not isinstance(o, Production):
                raise ValueError(f"{o!r} is not a production model.")
            if o.country != self.country:
                raise ValueError(
                    "A real country counts in shares of the United States, so compare it with other countries."
                )
        table = pd.DataFrame(
            {
                "income gap": [clean(self.y / o.y) for o in others],
                "from productivity": [clean(self.A / o.A) for o in others],
                "from tools": [clean(np.cbrt(self.k / o.k)) for o in others],
            },
            index=pd.Index([o.name for o in others]),
        )

        def draw() -> object:
            return self._draw_two(others[0]) if len(others) == 1 else self._draw_gaps(table)

        return Result(f"{self.name} compared with", table, draw)

    # The graphs ------------------------------------------------------------------------

    def _curve(self, fig, to: float, color: str, name: bool = True) -> None:
        # equal steps of the cube root give a smooth curve near zero, where it is steep
        k = np.linspace(0, np.cbrt(to), 200) ** 3
        line(
            fig,
            k,
            self.A * np.cbrt(k),
            color,
            f"{self.name}<br>A = {show(self.A)}" if name else f"A = {show(self.A)}",
            f"<b>{self.name}</b><br>tools per person: %{{x:.3~g}}<br>income per person: %{{y:.3~g}}",
        )

    def _draw_income(self):
        """Income per person against tools per person."""
        return self._draw_curve("k", "y", max(2.5 * self.k, 1.6) if self.country else None)

    def _draw_two(self, other: Production):
        """Two economies on one graph: walk along a curve, then jump to the other one."""
        to = 1.12 * max(self.k, other.k)
        gap, tools, skill = self.y / other.y, np.cbrt(self.k / other.k), self.A / other.A
        middle = other.A * np.cbrt(self.k)
        fig = figure(
            f"{self.name}: {show(gap)} times the income of {the(other.name)}",
            f"{show(gap)} = {show(skill)} from productivity × {show(tools)} from tools",
            "Tools per person, k" + self.unit,
            "Income per person, y" + self.unit,
            xaxis_range=[0, to],
            yaxis_range=[0, 1.12 * max(self.A, other.A) * np.cbrt(to)],
        )
        two_curves = clean(self.A) != clean(other.A)
        if two_curves:
            other._curve(fig, to, GRAY)
        self._curve(fig, to, BLUE, name=two_curves)
        for x, y in (([other.k, self.k], [other.y, other.y]), ([self.k, self.k], [other.y, self.y])):
            line(fig, x, y, INK, dash="dot")
        if two_curves and clean(self.k) != clean(other.k):
            dot(
                fig,
                self.k,
                middle,
                "",
                hover=f"{other.name} with k = {show(self.k)}<br>y = {show(middle)}",
                color=QUIET,
            )
        for m, side in (
            (other, "top left" if other.k > 0.3 * to else "bottom right"),
            (self, "top left" if self.k > 0.3 * to else "top right"),
        ):
            dot(fig, m.k, m.y, f"y = {show(m.y)}", side, hover=f"<b>{m.name}</b><br>k = {show(m.k)}<br>y = {show(m.y)}")
        return fig

    def _draw_gaps(self, table: pd.DataFrame):
        """The income gap to several economies, split into two factors."""
        names = list(table.index)[::-1]
        d = table.loc[names]
        fig = figure(
            f"How many times as high is income in {the(self.name)}?",
            "income gap = productivity × tools",
            "Times the income of each economy (each doubling has the same width)",
            "",
            showlegend=True,
            barmode="stack",
            height=max(300, 150 + 44 * len(names)),
            legend=dict(orientation="h", x=0, y=1, yanchor="bottom", traceorder="normal"),
            margin_l=110,
            margin_t=110,
        )
        # on a scale of doublings, two factors that multiply become two lengths that add up
        for column, color, words in (("from tools", GRAY, "Tools"), ("from productivity", BLUE, "Productivity")):
            fig.add_bar(
                y=names,
                x=np.log2(d[column]),
                orientation="h",
                name=words,
                marker_color=color,
                marker_line=dict(color="white", width=1.5),
                width=0.62,
                customdata=d[column],
                hovertemplate=f"<b>%{{y}}</b><br>{words}: %{{customdata:.2f}} times<extra></extra>",
            )
        for name, row in d.iterrows():
            right = max(0, np.log2(row["from tools"])) + max(0, np.log2(row["from productivity"]))
            fig.add_annotation(
                x=right,
                y=name,
                showarrow=False,
                xanchor="left",
                xshift=8,
                text=f"{show(row['income gap'])} = {show(row['from productivity'])} × {show(row['from tools'])}",
            )
        most = max(1, int(np.ceil(np.log2(d["income gap"].max()))))
        fig.update_xaxes(tickvals=list(range(most + 1)), ticktext=[str(2**i) for i in range(most + 1)])
        return fig

    def _draw_output(self):
        """Output of the economy against the number of tools, with the same people."""
        return self._draw_curve("K", "Y")

    def _draw_extra(self):
        """What each of the first ten tools adds to output, with the same people."""
        K = np.arange(0, 11)
        total = self.A * np.cbrt(K) * np.cbrt(self.L) ** 2
        extra = np.diff(total)
        fig = figure(
            f"The first ten tools of {self.name}, with {show(self.L)} people",
            "extra output = Y with the new tool − Y without it",
            "Tool",
            "Extra output",
            xaxis_range=[0.4, 10.6],
            yaxis_range=[0, 1.15 * extra[0]],
        )
        fig.add_bar(
            x=K[1:],
            y=extra,
            marker_color=BLUE,
            width=0.7,
            text=[f"{v:.1f}" for v in extra],
            textposition="outside",
            customdata=total[1:],
            hovertemplate="tool %{x} adds %{y:.2f}<br>output is now %{customdata:.2f}<extra></extra>",
        )
        fig.update_xaxes(tickvals=K[1:], showgrid=False)
        return fig

    def _draw_markets(self):
        """Demand and supply for tools and for people."""
        fig = make_subplots(1, 2, horizontal_spacing=0.16)
        base = figure(
            f"The rent and the wage in {self.name}",
            "r = 1/3 × Y / K &nbsp; and &nbsp; w = 2/3 × Y / L",
            "",
            "",
            margin_r=30,
            height=430,
        )
        look = base.layout.to_plotly_json()
        fig.update_layout({key: value for key, value in look.items() if key not in ("xaxis", "yaxis")})
        for column, (have, price, letter, what, unit) in enumerate(
            (
                (self.K, self.r, "r", "Rent of a tool, r", "Number of tools, K"),
                (self.L, self.w, "w", "Wage of a person, w", "Number of people, L"),
            ),
            start=1,
        ):
            x = np.linspace(0.35, 2, 200) * have
            # the exponents: a tool adds less as K^(-2/3), and a person as L^(-1/3)
            demand = price * (x / have) ** (-2 / 3 if letter == "r" else -1 / 3)
            fig.add_scatter(
                x=x,
                y=demand,
                mode="lines",
                line=dict(color=BLUE, width=2.6),
                row=1,
                col=column,
                hovertemplate="quantity: %{x:.3~s}<br>extra output: %{y:.3~g}<extra>Demand</extra>",
            )
            top = 1.05 * demand[0]
            fig.add_scatter(
                x=[have, have],
                y=[0, top],
                mode="lines",
                line=dict(color=GRAY, width=2.6),
                row=1,
                col=column,
                hovertemplate=f"supply: {show(have)}<extra>Supply</extra>",
            )
            fig.add_scatter(
                x=[have],
                y=[price],
                mode="markers+text",
                text=[f"{letter} = {show(price)}"],
                textposition="top right",
                marker=dict(color=INK, size=10, line=dict(color="white", width=1.5)),
                row=1,
                col=column,
                hovertemplate=f"{letter} = {show(price)}<extra></extra>",
            )
            fig.add_annotation(x=have, y=top, text="Supply", showarrow=False, yshift=10, row=1, col=column)
            fig.add_annotation(
                x=x[-1], y=demand[-1], text="Demand", showarrow=False, yshift=24, xanchor="right", row=1, col=column
            )
            fig.update_xaxes(
                title=unit, range=[0, 2.05 * have], gridcolor="#e4e4e4", linecolor=QUIET, row=1, col=column
            )
            fig.update_yaxes(title=what, range=[0, 1.12 * top], gridcolor="#e4e4e4", linecolor=QUIET, row=1, col=column)
        return fig

    def _draw_shares(self):
        """How output is paid out: wages for the people, and rent for the tools."""
        wages, rents = self.w * self.L, self.r * self.K
        fig = figure(
            f"Who earns the output of {self.name}?",
            "w × L + r × K = Y",
            "Output, Y",
            "",
            barmode="stack",
            height=300,
            margin_l=30,
            margin_r=30,
            yaxis_visible=False,
            xaxis_range=[0, 1.02 * self.Y],
        )
        for value, color, words in ((wages, BLUE, "Wages"), (rents, QUIET, "Rent")):
            share = f"{100 * value / self.Y:.0f}"
            fig.add_bar(
                y=[""],
                x=[value],
                orientation="h",
                marker_color=color,
                marker_line=dict(color="white", width=2),
                width=0.5,
                text=[f"{words}: {value:,.0f}<br>{share}% of output"],
                textposition="inside",
                insidetextanchor="middle",
                textfont_color="white",
                hovertemplate=f"{words}: {show(value)}<extra></extra>",
            )
        return fig

    def _draw_world(self):
        """If every country had this productivity, how high would its income be?"""
        if not self.country:
            raise ValueError(
                'The graph "world" needs a real country, such as pm.production(country="Japan").plot("world").'
            )
        d = data("production")
        predicted = self.A * np.cbrt(d.k)
        above = int((predicted > d.y * (1 + 1e-9)).sum())
        ticks = [1 / 64, 1 / 16, 1 / 4, 1]
        fig = figure(
            f"{above} of {len(d)} countries are poorer than the model predicts",
            f"predicted income = A k<sup>1/3</sup>, with the productivity of {the(self.name)}, A = {show(self.A)}",
            f"Actual income per person in {YEAR}{self.unit}",
            "Predicted income per person",
            height=540,
            margin_r=30,
            margin_b=95,
        )
        line(fig, [0.009, 2.5], [0.009, 2.5], INK, dash="dash")
        fig.add_annotation(
            x=np.log10(0.05), y=np.log10(0.04), text="prediction = actual income", showarrow=False, xanchor="left"
        )
        me = d.index == self.name
        for chosen, color, size in ((~me, GRAY, 8), (me, BLUE, 12)):
            fig.add_scatter(
                x=d.y[chosen],
                y=predicted[chosen],
                mode="markers",
                marker=dict(color=color, size=size, line=dict(color="white", width=1)),
                customdata=np.column_stack([d.index[chosen], (d.y / np.cbrt(d.k))[chosen]]),
                hovertemplate="<b>%{customdata[0]}</b><br>actual income: %{x:.3f}<br>predicted income: %{y:.3f}"
                "<br>productivity: %{customdata[1]:.3f}<extra></extra>",
            )
        fig.add_annotation(
            x=np.log10(d.y[self.name]),
            y=np.log10(predicted[self.name]),
            text=f"<b>{self.name}</b>",
            showarrow=False,
            xanchor="left",
            xshift=10,
            yshift=-10,
        )
        for axis in (fig.layout.xaxis, fig.layout.yaxis):
            axis.update(
                type="log",
                range=[np.log10(0.009), np.log10(2.5)],
                tickvals=ticks,
                ticktext=["1/64", "1/16", "1/4", "1"],
                rangemode=None,
            )
        fig.add_annotation(
            text=f"Data: {PENN}",
            xref="paper",
            yref="paper",
            x=0,
            y=-0.22,
            xanchor="left",
            showarrow=False,
            font=dict(size=11, color=QUIET),
        )
        return fig


def production(
    A: float = 2,
    k: float | None = None,
    K: float | None = None,
    L: float | None = None,
    name: str | None = None,
    country: str | None = None,
) -> Production:
    """The production model: tools, people, and productivity become income.

    One person:         pm.production(A=2, k=8)
    A whole economy:    pm.production(A=2, K=800, L=100)
    A real country:     pm.production(country="India")

    A: productivity
    k: tools per person
    K: number of tools
    L: number of people
    name: the name of the economy in tables and graphs. Without a name, it is Islandia.
    country: a country of pm.data("production"). Its income and tools are shares of the United States,
        and its productivity follows from them: A = y / k^(1/3).
    """
    if country is not None:
        if any(v is not None for v in (k, K, L)):
            raise ValueError("The numbers of a country come from the data. Use .change() to try other numbers.")
        found, income, tools = find_country(country)
        return Production(name or found, A=income / np.cbrt(tools), k=tools, country=True)
    name = name or "Islandia"
    if k is not None and K is not None:
        raise ValueError("Give tools per person (k) or all tools (K), but not both.")
    if K is not None and L is None:
        raise ValueError("With all tools (K), also give the number of people (L), for example K=800, L=100.")
    if K is not None:
        model = Production(name, A=A, k=1, L=L)
        return model.change(name=name, K=K)
    return Production(name, A=A, k=8 if k is None else k, L=L)
