"""The production model: how tools, people, and productivity become income.

    Y = A K^(1/3) L^(2/3)      the whole economy
    y = A k^(1/3)              one person, with y = Y / L and k = K / L

Each tool earns its extra output, the rent r. Each person earns their extra output, the wage w.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from pymacro101._data import PENN, YEAR, data, find_country
from pymacro101._draw import Drawing
from pymacro101._live import THE_NAME, Graph, calc, digits, if_positive, labels, level, when, words
from pymacro101._look import ALONG, BLUE, GRAY, INK, QUIET, axis
from pymacro101._model import Model, Result
from pymacro101._words import clean, show, the, typed

EXTRA = 10  # tools in the graph of extra output


class Typed(Model):
    """The production model, written by a student."""

    keywords = ("A", "k", "K", "L")
    example = "y = A k^(1/3)"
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
    axes = (("k", "y"), ("K", "Y"), ("k", "w"), ("k", "r"), ("K", "r"), ("K", "w"), ("K", "y"), ("K", "k"))
    reach = {"k": 8.0, "K": 8.0, "L": 4.0}
    graphs = {
        "income": "_draw_income",
        "output": "_draw_output",
        "extra": "_draw_extra",
        "markets": "_draw_markets",
        "shares": "_draw_shares",
    }

    def _has(self, graph: str, *letters: str) -> None:
        missing = [i for i in letters if i not in self._values]
        if missing:
            raise ValueError(
                f'The graph "{graph}" needs the letters {", ".join(letters)}, and this model has no {missing[0]}. '
                "Add its equation, or start with pm.production(A=2, K=800, L=100)."
            )

    def _draw_income(self) -> Graph:
        """Income per person against tools per person."""
        if "k" in self._numbers and "y" in self._values:
            return self._drawing("k", "y").curve("k", "y")
        if "K" in self._numbers and "Y" in self._values:
            return self._draw_output()
        x, y = next((a, b) for a, b in self._pairs())
        return Drawing(self).curve(x, y)

    def _pairs(self):
        results = [i for i in self._values if i not in self._numbers]
        yield from ((a, b) for a, b in self.axes if a in self._numbers and b in results)
        yield self._across(results[0], []), results[0]

    def _draw_output(self) -> Graph:
        """Output of the economy against the number of tools, with the same people."""
        self._has("output", "K", "L", "Y")
        return Drawing(self).curve("K", "Y")

    def _draw_extra(self) -> Graph:
        """What each of the first ten tools adds to output, with the same people."""
        self._has("extra", "K", "L", "Y")
        d = Drawing(self)
        d.shift = ["A", "L", "equation"]
        tools = list(range(1, EXTRA + 1))

        def extra(**more):
            return calc("-", d.at("K", tools, "Y", **more), d.at("K", [t - 1 for t in tools], "Y", **more))

        new, old = extra(), extra(start=True)
        d.data += [
            {
                "type": "bar",
                "x": tools,
                "y": new,
                "marker": {"color": BLUE},
                "width": 0.7,
                "text": labels(calc("/", calc("round", calc("*", new, 10)), 10)),
                "textposition": "outside",
                "cliponaxis": False,
                "customdata": d.at("K", tools, "Y"),
                "hovertemplate": "tool %{x} adds %{y:.2f}<br>output is now %{customdata:.2f}<extra></extra>",
            },
            {
                "type": "scatter",
                "mode": "markers",
                "x": tools,
                "y": old,
                "marker": {"symbol": "line-ew", "size": 30, "line": {"color": INK, "width": 2.4}},
                "hovertemplate": "<b>start</b><br>tool %{x} added %{y:.2f}<extra></extra>",
                "visible": when(d.shift, True, False),
            },
        ]
        d.layout["xaxis"] = axis("Tool", range=[0.4, EXTRA + 0.6], tickvals=tools, showgrid=False)
        d.layout["yaxis"] = axis("Extra output", range=[0, d.range([old], [new])[1]])
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        first, last = calc("sum", extra_of(d, 1)), calc("sum", extra_of(d, EXTRA))
        still = words("The first tool adds ", first, f" to output, and tool {EXTRA} adds ", last, ".")
        old = [calc("sum", extra_of(d, t, start=True)) for t in (1, EXTRA)]
        told = words(
            "Now the first tool adds ",
            first,
            " instead of ",
            old[0],
            f", and tool {EXTRA} adds ",
            last,
            " instead of ",
            old[1],
            ". The black marks show the start.",
        )
        story = d.story([], ["A", "L"], still, [{"moved": d.shift, "text": told}])
        title = f"What does one more tool add in {self.place}?"
        return d.finish(title, story, d.sliders(["A", "L"]), [], "extra output = Y with the new tool − Y without it")

    def _draw_markets(self) -> Graph:
        """Demand and supply for tools and for people."""
        self._has("markets", "K", "L", "Y", "r", "w")
        d = Drawing(self)
        d.shift = ["A", "K", "L", "equation"]
        for panel, x, price in (("", "K", "r"), ("2", "L", "w")):
            others = [i for i in d.shift if i != x]
            high = level(2.05 * d.start_numbers[x], calc("*", d.now(x), 1.12))
            low = calc("*", high, 0.03)
            top = level(2.4 * d.number(price), calc("*", d.now(price), 1.25))
            d.line(
                d.sweep(x, low, high, x),
                d.sweep(x, low, high, price, start=True),
                GRAY,
                panel=panel,
                dash="dash",
                visible=when(others, True, False),
            )
            d.line(
                d.sweep(x, low, high, x),
                d.sweep(x, low, high, price),
                BLUE,
                f"{x} = %{{x:.3~s}}<br>extra output: %{{y:.3~g}}",
                panel,
            )
            d.line(
                [d.start(x)] * 2,
                [0, calc("*", top, 0.9)],
                GRAY,
                panel=panel,
                dash="dash",
                visible=when([x], True, False),
            )
            d.line([d.now(x)] * 2, [0, calc("*", top, 0.9)], INK, panel=panel, width=2.2)
            d.dot(
                d.start(x),
                d.start(price),
                color=QUIET,
                panel=panel,
                hollow=True,
                hover=words(f"<b>start</b><br>{price} = ", d.start(price)),
            )
            d.dot(
                d.now(x),
                d.now(price),
                words(f"{price} = ", d.now(price)),
                if_positive(calc("-", d.now(x), calc("*", high, 0.72)), "top left", "top right"),
                panel=panel,
                hover=words(f"{price} = ", d.now(price)),
            )
            d.note(d.now(x), calc("*", top, 0.9), "supply", INK, panel, yanchor="bottom")
            d.note(
                high,
                d.now(price, at={x: high}),
                "demand",
                BLUE,
                panel,
                bgcolor="rgba(255,255,255,0.85)",
                xanchor="right",
                yanchor="top",
                yshift=-6,
            )
            d.layout["xaxis" + panel] = axis(d.axis(x), range=[0, high], anchor="y" + panel)
            d.layout["yaxis" + panel] = axis(d.axis(price), range=[0, top], anchor="x" + panel)
        d.layout["xaxis"]["domain"], d.layout["xaxis2"]["domain"] = [0, 0.43], [0.57, 1]
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        notes = [
            {
                "moved": ["K"],
                "text": if_positive(
                    calc("-", d.now("K"), d.start("K")),
                    "Tools are less scarce, so each one earns less. People work with more tools, so they earn more.",
                    "Tools are scarcer, so each one earns more. People work with fewer tools, so they earn less.",
                ),
            },
            {
                "moved": ["L"],
                "text": if_positive(
                    calc("-", d.now("L"), d.start("L")),
                    "People are less scarce, so each one earns less. Each tool has more people, so it earns more.",
                    "People are scarcer, so each one earns more. Each tool has fewer people, so it earns less.",
                ),
            },
            {"moved": ["A"], "text": "Productivity moves both demand curves in the same direction."},
        ]
        story = d.story(
            [d.outcome("r"), d.outcome("w")],
            ["A", "K", "L"],
            "Move the number of tools, and watch the rent and the wage.",
            notes,
        )
        return d.finish(
            f"What do a tool and a person earn in {self.place}?",
            story,
            d.sliders(["A", "K", "L"]),
            [*d.equation("r"), *d.equation("w")],
            "r = 1/3 × Y / K &nbsp; and &nbsp; w = 2/3 × Y / L",
        )

    def _draw_shares(self) -> Graph:
        """How output is paid out: wages for the people, and rent for the tools."""
        whole = "Y" in self._values
        self._has("shares", *(("K", "L", "Y") if whole else ("k", "y")), "r", "w")
        wages, rents, all_of_it = ("w L", "r K", "Y") if whole else ("w", "r k", "y")
        d = Drawing(self)
        letters = d.needs(all_of_it)
        for source, color, what in ((wages, BLUE, "wages"), (rents, ALONG, "rent")):
            values = [d.start(source), d.now(source)]
            parts = [
                calc("round", calc("*", calc("/", d.start(source), d.start(all_of_it)), 100)),
                calc("round", calc("*", calc("/", d.now(source), d.now(all_of_it)), 100)),
            ]
            d.data.append(
                {
                    "type": "bar",
                    "orientation": "h",
                    "y": ["start", "now"],
                    "x": values,
                    "width": 0.62,
                    "marker": {"color": color, "opacity": [0.55, 1], "line": {"color": "white", "width": 2}},
                    "text": labels(parts, f"{what}: ", "%"),
                    "textposition": "inside",
                    "insidetextanchor": "middle",
                    "textangle": 0,
                    "textfont": {"color": "white"},
                    "customdata": labels(values),
                    "hovertemplate": f"{what}: %{{customdata}}<extra></extra>",
                }
            )
        d.layout |= {"barmode": "stack", "margin": d.layout["margin"] | {"r": 24}}
        d.layout["xaxis"] = axis(
            d.axis(all_of_it), range=[0, level(1.5 * d.number(all_of_it), calc("*", d.now(all_of_it), 1.03))]
        )
        d.layout["yaxis"] = axis("", autorange="reversed", showgrid=False, zeroline=False)
        still = words(
            "People earn ",
            d.now(wages),
            " and tools earn ",
            d.now(rents),
            ". Can you move a slider so that the two shares change?",
        )
        notes = [{"moved": letters, "text": "Look at the two shares: they stay at 67 and 33 percent."}]
        story = d.story([d.outcome(all_of_it)], letters, still, notes)
        equations = [f"wages = {_plain(wages)} = {_holes(wages)}", f"rent = {_plain(rents)} = {_holes(rents)}"]
        return d.finish(
            f"Who earns the output of {self.place}?",
            story,
            d.sliders(letters),
            equations if whole else [],
            f"{_plain(wages)} + {_plain(rents)} = {all_of_it}",
            height=230,
        )


def extra_of(d: Drawing, tool: int, **more) -> dict:
    return calc("-", d.at("K", [tool], "Y", **more), d.at("K", [tool - 1], "Y", **more))


def _plain(source: str) -> str:
    return " × ".join(source.split())


def _holes(source: str) -> str:
    return " × ".join(f"⟦{i}⟧" for i in source.split())


class Production(Typed):
    """An economy that turns tools and people into output. Make one with `pm.production()`."""

    only_positive = True
    graphs = Typed.graphs | {"world": "_draw_world"}
    country = False
    other: Production | None = None  # a second country in the same graph

    def _changeable(self) -> tuple[str, ...]:
        return (*self.inputs, "k") if "K" in self._numbers else self.inputs

    def change(self, *lines: str, name: str | None = None, **new: float) -> Production:
        """A copy of the economy with other numbers. The first economy stays as it is."""
        if "k" in new and "K" in self._numbers:
            if "K" in new:
                raise ValueError("Give tools per person (k) or all tools (K), but not both.")
            people = new.get("L", self.L)
            other = super().change(
                *lines,
                name=name,
                **{i: v for i, v in new.items() if i != "k"} | {"K": self._number("k", new["k"]) * people},
            )
            if name is None:
                other.name = f"{self.place}, " + ", ".join(f"{i} = {show(v)}" for i, v in new.items())
            return other
        if ("K" in new or "L" in new) and "K" not in self._numbers:
            raise ValueError(
                "This model describes one person, so it has no K and no L. "
                "Start with pm.production(A=2, K=800, L=100) to study a whole economy."
            )
        return super().change(*lines, name=name, **new)

    def _one_person(self) -> str:
        """The same economy, seen from one person."""
        return _write({"A": self.A, "k": self.k}, ["y = A k^(1/3)", "r = 1/3 × y / k", "w = 2/3 × y"])

    def _drawing(self, x: str, y: str, **more) -> Drawing:
        if x == "k" and "K" in self._numbers:
            more["text"] = Production._one_person
        return Drawing(self, **more)

    def _across(self, y: str, changed: list[str]) -> str:
        if "k" in changed or (y in ("y", "w") and "K" in self._numbers and "K" not in changed and "L" not in changed):
            return "k"
        return super()._across(y, changed)

    def solve(self) -> Result:
        return super().solve() if self.other is None or self._before is not None else self.compare(self.other)

    def _draw_income(self) -> Graph:
        if self.other is not None and self._before is None:
            return self._draw_two(self.other)
        graph = self._drawing("k", "y").curve("k", "y")
        if self.country:
            graph._picture.places, graph._picture.source = _places(), f"Data: {PENN}"
        return graph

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
        if len(others) == 1:
            gap, skill, tools = (show(v) for v in table.iloc[0])
            text = (
                f"{the(self.place)[:1].upper() + the(self.place)[1:]} has {gap} times the income per person of {the(others[0].place)}: "
                f"{skill} times from productivity, and {tools} times from tools. {gap} = {skill} × {tools}"
            )
        else:
            text = "In each row, the income gap is the part from productivity times the part from tools."
        return Result(
            f"How many times as high is income in {the(self.name)}?",
            table,
            lambda: self._draw_two(others[0]) if len(others) == 1 else self._draw_gaps(others),
            text,
        )

    def _draw_two(self, other: Production) -> Graph:
        """Two economies in one graph: along a curve, and then up to the other one."""
        d = Drawing(
            self,
            before=other,
            text=Production._one_person if "K" in self._numbers or "K" in other._numbers else None,
            named=True,
        )
        shares = words(
            "The gap in income is ", calc("/", d.now("y"), d.start("y")), " = ", calc("/", d.now("A"), d.start("A")),
            " from productivity × ", calc("/", d.now("k^(1/3)"), d.start("k^(1/3)")), " from tools.",
        )  # fmt: skip
        graph = d.curve(
            "k", "y", notes=[{"moved": ["A", "k"], "text": shares}], title=f"{self.place} and {other.place}"
        )
        graph._picture.story["notes"] = graph._picture.story["notes"][2:]
        if self.country:
            graph._picture.places, graph._picture.source = _places(), f"Data: {PENN}"
        return graph

    def _draw_gaps(self, others: tuple) -> Graph:
        """The income gap to several economies, split into two factors."""
        # each country is one number, so the sliders below move the economy that all of them are compared with
        d = Drawing(self)
        d.before, d.start_numbers, d.state.start = None, d.now_numbers, dict(d.now_numbers)
        names = [o.name for o in others]
        A, k = [o.A for o in others], [o.k for o in others]
        skill = [calc("/", d.now("A"), v) for v in A]
        tools = [calc("/", d.now("k^(1/3)"), float(np.cbrt(v))) for v in k]
        gaps = [calc("*", a, b) for a, b in zip(skill, tools)]
        # on a scale of doublings, two factors that multiply become two lengths that add up
        for values, color, what in ((skill, BLUE, "productivity"), (tools, ALONG, "tools")):
            d.data.append(
                {
                    "type": "bar",
                    "orientation": "h",
                    "y": names,
                    "x": [calc("log2", v) for v in values],
                    "name": what,
                    "width": 0.62,
                    "marker": {"color": color, "line": {"color": "white", "width": 1.5}},
                    "text": labels(digits(values), "× "),
                    "textposition": "inside",
                    "insidetextanchor": "middle",
                    "textangle": 0,
                    "textfont": {"color": "white"},
                    "customdata": labels(digits(values)),
                    "hovertemplate": f"<b>%{{y}}</b><br>{what}: %{{customdata}} times<extra></extra>",
                }
            )
        d.source = f"Data: {PENN}" if self.country else ""
        far = max(4, int(np.ceil(np.log2(max(self.y / o.y for o in others)))) + 1)
        for name, a, b, gap in zip(names, skill, tools, gaps):
            right = calc("+", calc("most", calc("log2", a), 0), calc("most", calc("log2", b), 0))
            d.note(right, name, words("<b>", digits(gap), "</b>"), xanchor="left", xshift=8)
        ticks = list(range(-2, far + 1))
        d.layout |= {
            "barmode": "relative",
            "uniformtext": {"mode": "hide", "minsize": 9},
            "showlegend": True,
            "legend": {"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom", "traceorder": "normal"},
        }
        d.layout["margin"] = d.layout["margin"] | {"r": 24, "t": 36}
        d.layout["xaxis"] = axis(
            "Times as high (each step is a doubling)",
            range=[-1.2, far],
            tickvals=ticks,
            ticktext=[_ratio(t) for t in ticks],
        )
        d.layout["yaxis"] = axis("", autorange="reversed", showgrid=False)
        letters = ["A", "k"]
        story = d.story([d.outcome("y")], letters, "income gap = part from productivity × part from tools. Which part is larger?", [
            {"moved": letters, "text": "The bars show the gaps after your change."}
        ])  # fmt: skip
        return d.finish(
            words("How many times as high is income in ", THE_NAME, "?"),
            story,
            d.sliders(letters),
            [],
            "income gap = productivity × tools",
            places=_places() if self.country else None,
            height=max(230, 120 + 44 * len(names)),
        )

    def _draw_world(self, country: str | None = None) -> Graph:
        """If every country had this productivity, how high would its income be?"""
        if country is not None:
            return production(country=country)._draw_world()
        if not self.country:
            return production(country="United States")._draw_world()
        d, table = Drawing(self), data("production")
        ticks = [1 / 64, 1 / 16, 1 / 4, 1]
        ends = [0.009, 3.2]
        d.line(ends, ends, INK, dash="dash", width=1.8)
        d.note(float(np.log10(0.05)), float(np.log10(0.04)), "prediction = actual income", xanchor="left")
        me = (table.index == self.place).tolist()
        for chosen, color, size in ((False, GRAY, 8), (True, BLUE, 13)):
            some = table[[m == chosen for m in me]]
            predicted = d.at("k", some.k.tolist(), "y")
            d.data.append(
                {
                    "type": "scatter",
                    "mode": "markers",
                    "x": some.y.tolist(),
                    "y": predicted,
                    "marker": {"color": color, "size": size, "line": {"color": "white", "width": 1}},
                    "customdata": [[name, show(a)] for name, a in zip(some.index, some.y / np.cbrt(some.k))],
                    "hovertemplate": "<b>%{customdata[0]}</b><br>actual income: %{x:.3f}<br>predicted income: %{y:.3f}"
                    "<br>its own productivity: %{customdata[1]}<extra></extra>",
                }
            )
        for name, title in (
            ("xaxis", f"Actual income per person in {YEAR}{self.unit}"),
            ("yaxis", "Predicted income per person"),
        ):
            d.layout[name] = axis(
                title,
                type="log",
                range=[float(np.log10(v)) for v in ends],
                tickvals=ticks,
                ticktext=["1/64", "1/16", "1/4", "1"],
            )
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        d.source = f"Data: {PENN}"
        above = calc("sum", calc("above", d.at("k", table.k.tolist(), "y"), table.y.tolist()))
        title = words(above, f" of {len(table)} countries are poorer than the model predicts")
        still = f"Each point is a country. The model gives all of them the productivity of {the(self.place)}, and only their tools differ."
        story = d.story(
            [],
            ["A"],
            still,
            [
                {
                    "moved": ["A"],
                    "text": words(
                        "With a productivity of ",
                        d.now("A"),
                        " everywhere, ",
                        above,
                        " countries are poorer than the model predicts.",
                    ),
                }
            ],
        )
        return d.finish(
            title,
            story,
            d.sliders(["A"]),
            [],
            "predicted income = A k<sup>1/3</sup>, with the same A everywhere",
            height=470,
        )


def _ratio(t: int) -> str:
    return str(2**t) if t >= 0 else f"1/{2**-t}"


def _places() -> dict:
    table = data("production")
    return {
        "label": "Go to a country",
        "list": [
            {"name": name, "the": the(name), "numbers": {"A": clean(row.y / np.cbrt(row.k)), "k": clean(row.k)}}
            for name, row in table.sort_index().iterrows()
        ],
    }


def _write(numbers: dict[str, float], equations: list[str]) -> str:
    return "\n".join([f"{i} = {typed(v)}" for i, v in numbers.items()] + equations)


def production(
    A: float = 2,
    k: float | None = None,
    K: float | None = None,
    L: float | None = None,
    name: str | None = None,
    country: str | None = None,
    other: str | None = None,
) -> Production:
    """The production model: tools, people, and productivity become income.

    One person:         pm.production(A=2, k=8)
    A whole economy:    pm.production(A=2, K=800, L=100)
    A real country:     pm.production(country="India")
    Two countries:      pm.production(country="United States", other="India").plot()

    A: productivity
    k: tools per person
    K: number of tools
    L: number of people
    name: the name of the economy in tables and graphs. Without a name, it is Islandia.
    country: a country of pm.data("production"). Its income and tools are shares of the United States,
        and its productivity follows from them: A = y / k^(1/3).
    other: a second country, to compare with the first one
    """
    if other is not None and country is None:
        raise ValueError('Real countries come together: pm.production(country="United States", other="India").')
    if country is not None:
        if any(v is not None for v in (k, K, L)):
            raise ValueError("The numbers of a country come from the data. Use .change() to try other numbers.")
        found, income, tools = find_country(country)
        made = Production(
            _write({"A": clean(income / np.cbrt(tools)), "k": clean(tools)}, ["y = A k^(1/3)"]), name or found
        )
        made.country, made.unit, made.place = True, " (United States = 1)", name or found
        made.reach = {"A": (0.02, max(2.0, 1.2 * made.A)), "k": (0.01, max(2.0, 1.2 * made.k))}
        if other is not None:
            made.other = production(country=other)
            if made.other.place == found:
                raise ValueError(f"Both countries are {the(found)}. Write another name for `other`.")
        return made
    name = name or "Islandia"
    given = {"A": A, "k": k, "K": K, "L": L}
    for letter, number in given.items():
        if number is not None:
            given[letter] = Production._number(_Rules, letter, number)
    if k is not None and K is not None:
        raise ValueError("Give tools per person (k) or all tools (K), but not both.")
    if K is not None and L is None:
        raise ValueError("With all tools (K), also give the number of people (L), for example K=800, L=100.")
    note = ""
    if K is None and k is None:
        given["k"] = 8.0
        note = f"You did not give k, so {name} has k = 8 tools per person."
    if L is None:
        made = Production(
            _write({"A": given["A"], "k": given["k"]}, ["y = A k^(1/3)", "r = 1/3 × y / k", "w = 2/3 × y"]), name
        )
    else:
        tools = given["K"] if K is not None else clean(given["k"] * given["L"])
        numbers = {"A": given["A"], "K": tools, "L": given["L"]}
        equations = ["Y = A K^(1/3) L^(2/3)", "r = 1/3 × Y / K", "w = 2/3 × Y / L", "k = K / L", "y = A k^(1/3)"]
        made = Production(_write(numbers, equations), name)
    made._note = note
    return made


class _Rules:
    parts, limits, switches = (), {}, {}
    meaning = Typed.meaning
    only_positive = True
