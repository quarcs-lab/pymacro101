"""The kinds of graphs that every model can use: a curve, several curves, a path over the years, and bars."""

from __future__ import annotations

import math
from collections.abc import Callable

from pymacro101 import _equations as eq
from pymacro101._live import (
    CLOCK,
    NAME,
    START_NAME,
    THE_NAME,
    Engine,
    Graph,
    Picture,
    State,
    calc,
    if_positive,
    labels,
    level,
    pick,
    said,
    when,
    words,
)
from pymacro101._look import ALONG, BLUE, GRAY, GUESS, INK, QUIET, SHIFT, axis, look
from pymacro101._words import capital, clean, many, show, the, with_article

UNNAMED = "My model"  # the name of a typed model when the student writes none


def positions(value: float, start: float, reach: tuple[float, float] | float | None) -> list[float]:
    """The numbers where a slider can stop. Its start and its present value are always among them."""
    if isinstance(reach, tuple):
        low, high = reach
        room = (high - low) / 2  # a start at the end of the slider also gets some room
        low, high = start - room if start < low else low, start + room if start >= high else high
    elif start > 0:
        low, high = 0, start * (reach or 3)
    else:
        size = max(5, 2 * abs(start))
        low, high = -size, size
    low, high = min(low, value, start), max(high, value, start)
    raw = (high - low) / 90
    ten = 10 ** math.floor(math.log10(raw))
    step = next(f * ten for f in (1, 2, 5, 10) if f * ten >= raw * 0.999)
    if float(start).is_integer() and high - low >= 20:
        step = max(step, 1)
        # whole numbers get finer steps while there is room, so that 96 is on the way from 72 to 100
        step = next(f for f in (1, 2, 5, 10, 20, 50, step) if step % f == 0 and (f == step or high - low <= 300 * f))
    count = range(math.ceil(low / step - 1e-9), math.floor(high / step + 1e-9) + 1)
    grid = {clean(i * step) for i in count} | {clean(value), clean(start)}
    if start > 0 and not isinstance(reach, tuple):
        grid.discard(0.0)
    return sorted(grid)


def _name(meaning: str | None) -> str:
    """A comment such as "notes in the box, in units" is a name and a unit. A sentence needs only the name."""
    return (meaning or "").split(", ")[0]


class Drawing:
    """Collects the parts of one graph. Every part is described for the start and for now."""

    def __init__(self, model, before=None, text: Callable | None = None, named: bool = False, plan=None, year=None):
        named = named or model._two
        text = text or (lambda m: m._text())
        before = before or model._before or model
        self.model, self.named, self.year = model, named, year
        self.lines, old = eq.read(text(model)), eq.read(text(before))
        now, start = ({i: clean(v) for i, v in eq.numbers_of(x).items()} for x in (self.lines, old))
        typed = [[eq.text(x) for x in rows if not x.is_number] for rows in (self.lines, old)]
        self.other = typed[0] != typed[1] or now.keys() != start.keys()
        if now.keys() != start.keys():  # a number became an equation, so there is nothing to compare
            start, old, self.other = now, self.lines, False
        self.now_numbers, self.start_numbers = now, start
        self.engine = Engine(self.lines, now, plan)
        self.shock = bool(plan) and all("years" in p for p in plan.values())
        self.before = Engine(old, start, None if self.shock else plan) if self.other or self.shock else None
        self.planned = set(plan) if self.shock else set()
        self.names = {x.name for x in self.lines if x.name}
        self.meaning = {x.name: x.meaning or model.meaning.get(x.name, "") for x in self.lines if x.name}
        self.data: list[dict] = []
        self.source = ""
        self.layout = look(annotations=[])
        longest = max(len(model.place), len(before.place)) if named else 0
        self.layout["margin"]["r"] = max(64, 16 + 8 * longest)
        self.state = State(now, start, model.place, before.place, named, year)
        self.shift: list[str] = []
        self.own = type(model).__name__ == "Model"  # a model with letters of the student

    # Numbers of the picture -------------------------------------------------------------------

    def tree(self, source: str, free: tuple[str, ...] = ()) -> object:
        where = f"I cannot read  {source}\n"
        return eq.plain(eq.Reader(eq.split(source.translate(eq.TYPED), where), self.names | set(free), where).whole())

    def now(self, source: str, **more) -> dict:
        return {"$": "value", "of": self.tree(source, tuple(more.get("at", ()))), **more}

    def start(self, source: str, **more) -> dict:
        return self.now(source, start=True, **more)

    def sweep(self, x: str, low: object, high: object, source: str, n: int = 100, **more) -> dict:
        return {"$": "sweep", "x": x, "from": low, "to": high, "n": n, "of": self.tree(source, (x,)), **more}

    def at(self, x: str, values: list[float], source: str, **more) -> dict:
        return {"$": "sweep", "x": x, "in": [float(v) for v in values], "of": self.tree(source, (x,)), **more}

    def years(self, n: object, source: str, **more) -> dict:
        return {"$": "years", "n": n, "of": self.tree(source), **more}

    def table(self, name: str, rows: list) -> dict:
        """Real data, written once in the page."""
        self.state.tables[name] = rows
        return {"$": "table", "of": name}

    def number(self, source: str) -> float:
        """The value at the start, to choose the first size of an axis."""
        from pymacro101._live import Scene

        return Scene(self.engine, self.before, self.state).resolve(self.start(source))

    def start_values(self, source: str) -> float:
        value = self.value_of(self.start(source))
        return value if math.isfinite(value) else 0.0

    def value_of(self, recipe: object):
        from pymacro101._live import Scene

        return Scene(self.engine, self.before, self.state).resolve(recipe)

    # Parts --------------------------------------------------------------------------------------

    def line(self, x, y, color=BLUE, hover="", panel="", width=2.6, dash=None, **more) -> None:
        self.data.append(
            {
                "type": "scatter",
                "mode": "lines",
                "x": x,
                "y": y,
                "xaxis": "x" + panel,
                "yaxis": "y" + panel,
                "line": {"color": color, "width": width} | ({"dash": dash} if dash else {}),
                "hovertemplate": (
                    words(hover, "<extra></extra>") if isinstance(hover, dict) else hover + "<extra></extra>"
                )
                if hover
                else None,
                "hoverinfo": None if hover else "skip",
                **more,
            }
        )
        if not hover:
            del self.data[-1]["hovertemplate"]
        else:
            del self.data[-1]["hoverinfo"]

    def arrow(self, x, y, color: str, n: int, panel="", short: float = 0.03, **more) -> None:
        """A line with an arrow at its end. An arrow without a length stays hidden."""
        if n == 1:
            long = calc("+", calc("size", calc("-", x[1], x[0])), calc("size", calc("-", y[1], y[0])))
            more["visible"] = if_positive(calc("-", long, short), more.get("visible", True), False)
        self.data.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": x,
                "y": y,
                "xaxis": "x" + panel,
                "yaxis": "y" + panel,
                "line": {"color": color, "width": 4},
                "marker": {
                    "symbol": "arrow",
                    "angleref": "previous",
                    "color": color,
                    "size": [0] * n + [19],
                    "opacity": 1,
                    "standoff": [0] * n + [5],
                },
                "hoverinfo": "skip",
                **more,
            }
        )

    def dot(self, x, y, text="", side="top left", color=INK, hover="", panel="", hollow=False, symbol="circle", **more):
        self.data.append(
            {
                "type": "scatter",
                "mode": "markers+text",
                "x": [x],
                "y": [y],
                "text": [text],
                "textposition": side,
                "textfont": {"color": INK if color == INK else color},
                "cliponaxis": False,
                "xaxis": "x" + panel,
                "yaxis": "y" + panel,
                "marker": {
                    "symbol": symbol,
                    "size": 11,
                    "color": "white" if hollow else color,
                    "line": {"color": color if hollow else "white", "width": 2.4 if hollow else 1.5},
                },
                "hovertemplate": words(hover, "<extra></extra>"),
                **more,
            }
        )

    def note(self, x, y, text, color=INK, panel="", **more) -> None:
        self.layout["annotations"].append(
            {
                "x": x,
                "y": y,
                "xref": "x" + panel,
                "yref": "y" + panel,
                "text": text,
                "showarrow": False,
                "font": {"color": color},
                "bgcolor": "rgba(255,255,255,0.75)",
                "borderpad": 0,
                **more,
            }
        )

    def ends(self, x, now_y, start_y, panel="", now_text=None, start_text=None) -> None:
        """Names at the right end of the curve of the start and of the curve of now."""
        apart = calc("side", now_y, start_y)
        moved = [*self.shift]
        self.note(
            x,
            now_y,
            when(moved, now_text or (NAME if self.named else "now"), now_text or ""),
            BLUE,
            panel,
            xanchor="left",
            xshift=6,
            yshift=calc("*", apart, 7),
        )
        self.note(
            x,
            start_y,
            when(moved, start_text or (START_NAME if self.named else "start"), ""),
            QUIET,
            panel,
            xanchor="left",
            xshift=6,
            yshift=calc("*", apart, -7),
        )

    def axis(self, name: str) -> str:
        meaning = self.meaning.get(name)
        return (f"{capital(meaning)}, {name}" if meaning else name) + self.model.unit

    def range(self, starts: list, nows: list, room: float = 1.25) -> list:
        """An axis that holds the curves of the start with some room, and grows for the curves of now."""
        values = [v for s in starts for v in _flat(self.value_of(s))]
        high, low = max([0, *values]), min([0, *values])
        size = max(high, -low) or 1

        def end(sign: int):
            tops = [calc("max" if sign > 0 else "min", n) if _is_list(n) else n for n in nows]
            most = tops[0]
            for t in tops[1:]:
                most = calc("most" if sign > 0 else "least", most, t)
            return calc("*", most, sign * 1.06)

        top = level(room * high, end(1)) if high > 0 else if_positive(end(1), level(size / 4, end(1)), 0)
        if low < 0:
            bottom = calc("*", level(room * -low, end(-1)), -1)
        else:
            bottom = if_positive(end(-1), calc("*", level(size / 4, end(-1)), -1), 0)
        return [bottom, top]

    # Words ----------------------------------------------------------------------------------------

    def needs(self, *sources: str) -> list[str]:
        """The numbers on which these letters depend, in the order in which they were typed."""
        found, todo = set(), {i for s in sources for i in _letters(self.tree(s))}
        by_name: dict[str, set[str]] = {}
        for x in self.lines:
            inside = eq.letters_in(x.left) | (eq.letters_in(x.right) if x.right is not None else set())
            for i in [x.name] if x.name and x.right is not None else inside:
                by_name.setdefault(i, set()).update(inside)
        for step in self.engine.steps:  # i = ? is found together with others, so it depends on all their numbers
            for i in step.get("names", ()):
                if by_name.get(i, set()) <= {i}:
                    by_name.setdefault(i, set()).update(*(_letters(side) for pair in step["equal"] for side in pair))
        time = eq.moves(self.lines)
        while todo:
            i = todo.pop()
            found.add(i)
            more = by_name.get(i, set()) if i not in self.now_numbers else set()
            if i in time:
                more = more | {time[i][1]}
            todo |= more - found
        return [i for i in self.now_numbers if i in found]

    def equation(self, name: str) -> list[str]:
        """The equation of a letter, and the same equation with its numbers. The page fills in ⟦A⟧."""
        rows = []
        for x in self.lines:
            if x.name == name and x.right is not None and not x.is_number:
                holes = {i: f"⟦{i}⟧" for i in self.names}
                rows.append(f"{eq.write(x, 'html')} = {eq.write(x.right, 'html', holes)} = ⟦!{name}⟧")
        return rows

    def story(
        self, outcomes: list[dict], letters: list[str], still: object, notes: list[dict], first: object = None, tell=()
    ):
        speak = "times" if self.model.speak == "times" else "level"
        if letters:
            letters = [*letters, *(i for i in self.others(letters) if i not in self.model.dates)]
        inputs = [{"letter": i, "words": self.meaning.get(i) or i} for i in letters]
        if speak == "times":
            inputs = [
                i | {"words": i["words"] if self.meaning.get(i["letter"]) else f"value of {i['letter']}"}
                for i in inputs
            ]
        inputs = [i | ({"said": list(on)} if (on := self.model.switches.get(i["letter"])) else {}) for i in inputs]
        return {
            "inputs": inputs,
            "outcomes": outcomes,
            "speak": speak,
            "still": still,
            "notes": notes,
            "first": first,
            "tell": list(tell),
        }

    def outcome(self, source: str, after: str = "", name: str | None = None, **more) -> dict:
        meaning = name or self.meaning.get(source)
        what, plain = meaning or f"value of {source}", with_article(meaning) if meaning else source
        more_than_one = {"many": True} if meaning and many(meaning) else {}
        ends = {"now": self.now(source, **more), "start": self.start(source, **more)}
        return {"words": what + after, "plain": plain + after} | more_than_one | ends

    def sliders(self, letters: list[str], along: tuple[str, ...] = ()) -> list[dict]:
        found = []
        for i in letters:
            now, start = self.now_numbers[i], self.start_numbers[i]
            reach = self.model.reach.get(i)
            values = positions(now, start, reach)
            if i in self.model.switches:
                values = [0.0, 1.0]
            elif i in self.model.whole:
                values = [float(v) for v in range(math.ceil(values[0]), math.floor(values[-1]) + 1)]
            if i in self.model.parts:
                values = [v for v in values if abs(v) < 1]
            if limit := self.model.share_limit(i):
                values = [v for v in positions(now, start, (0.0, limit)) if 0 <= v <= limit]
            if i in self.model.limits:
                low, high = self.model.limits[i][:2]
                values = [v for v in values if (low is None or v >= low) and (high is None or v <= high)]
            found.append(
                {
                    "letter": i,
                    "words": self.meaning.get(i, ""),
                    "values": values,
                    "positive": bool(values[0] > 0),
                    "kind": "" if not along else "along" if i in along else "shift",
                }
                | self._ends_of(i)
            )
        return found

    def _ends_of(self, i: str) -> dict:
        """What a student can type beside a slider, and the shock that the slider waits for."""
        low, high = (-0.999, 0.999) if i in self.model.parts else (None, None)
        if limit := self.model.share_limit(i):
            low, high = 0, limit
        if i in self.model.limits:
            low, high = self.model.limits[i][:2]
        ends = {
            "switch": i in self.model.switches or None,
            "whole": i in self.model.whole or None,
            "date": i in self.model.dates or None,
            "least": low,
            "most": high,
            "needs": self.model.waits.get(i),
        }
        return {k: v for k, v in ends.items() if v is not None}

    def others(self, letters: list[str]) -> list[str]:
        """Numbers that the student changed in the command, although the graph has no slider for them."""
        now, start = self.now_numbers, self.start_numbers
        return [
            i for i in now if i not in letters and i in start and abs(now[i] - start[i]) > 1e-9 * abs(start[i] or 1)
        ]

    def finish(self, title, story, sliders, equations=(), subtitle="", **more) -> Graph:
        if sliders and story["inputs"]:
            kind = "shift" if sliders[0]["kind"] else ""
            for one in self.sliders(self.others([s["letter"] for s in sliders])):
                sliders = [*sliders, one | {"kind": kind, "extra": True}]
        picture = Picture(
            title, self.data, self.layout, story, sliders, list(equations), subtitle, source=self.source, **more
        )
        return Graph(self.engine, self.before, self.state, picture)

    # Whole graphs -----------------------------------------------------------------------------------

    def curve(self, x: str, y: str, guess=None, first=None, notes=None, title=None, values=None, flip=False) -> Graph:
        """One letter against another one: a move along the curve, or a move of the whole curve."""
        letters = [i for i in self.needs(y) if i != x]
        self.shift = [*letters, "equation"]
        x0 = self.start_numbers[x]
        low, high = (
            0,
            level(2.5 * x0, calc("*", self.now(x), 1.06))
            if x0 > 0
            else level(max(5, 2.5 * abs(x0)), calc("size", self.now(x))),
        )
        if values:
            high = level(1.06 * max(values), calc("*", self.now(x), 1.06))
        if x0 <= 0:
            low = calc("*", high, -1)
        if limit := self.model.share_limit(x):  # a part of a whole, from nobody to everybody
            low, high = 0, 1 if limit == 1 else calc("most", 0.9, self.now(x))
        old, new = self.sweep(x, low, high, y, start=True), self.sweep(x, low, high, y)
        hover = f"{x} = %{{x:.3~g}}<br>{y} = %{{y:.3~g}}"
        self.line(
            self.sweep(x, low, high, x),
            old,
            GRAY,
            f"<b>start</b><br>{hover}",
            dash="dash",
            visible=when(self.shift, True, False),
        )
        self.line(self.sweep(x, low, high, x), new, BLUE, hover)
        if values:
            ys = self.at(x, values, y)
            points = {"mode": "markers+text", "marker": {"size": 9, "color": BLUE}, "textposition": "bottom right"}
            self.line(values, ys, BLUE, hover, text=labels(ys), textfont={"color": BLUE}, cliponaxis=False, **points)
        path = (self.start(x), self.now(x))
        bridge = self.now(y, start=self.shift)
        self.arrow(
            self.sweep(x, *path, x, 30, even=True),
            self.sweep(x, *path, y, 30, even=True, start=True),
            ALONG,
            30,
            visible=when([x], True, False),
        )
        self.arrow([self.now(x), self.now(x)], [bridge, self.now(y)], SHIFT, 1, visible=when(self.shift, True, False))
        any_move = [x, *self.shift]
        rises = calc(
            "-",
            self.now(y, at={x: high}),
            self.now(y, at={x: low}) if x0 <= 0 else self.now(y, at={x: calc("*", high, 0.05)}),
        )
        self.dot(
            self.start(x),
            self.start(y),
            when(any_move, words(f"{y} = ", self.start(y)), ""),
            if_positive(rises, "bottom right", "top right"),  # the side without the arrow
            QUIET,
            words(
                "<b>",
                START_NAME if self.named else "start",
                f"</b><br>{x} = ",
                self.start(x),
                f"<br>{y} = ",
                self.start(y),
            ),
            hollow=True,
        )
        right = calc("-", self.now(x), calc("*", high, 0.22))
        self.dot(
            self.now(x),
            self.now(y),
            words(f"{y} = ", self.now(y)),
            if_positive(rises, if_positive(right, "top left", "bottom right"), "top right"),
            hover=words("<b>", NAME, f"</b><br>{x} = ", self.now(x), f"<br>{y} = ", self.now(y)),
        )
        if guess is not None:
            self.dot(
                self.now_numbers[x],
                guess,
                "your prediction",
                if_positive(right, "bottom left", "bottom right"),
                GUESS,
                f"your prediction<br>{y} = {show(guess)}",
                symbol="diamond",
            )
        tail = {"at": {x: high}}
        self.ends(high, self.now(y, **tail), self.start(y, **tail))
        nows = [new, old, self.now(y)] + ([guess] if guess is not None else [])
        self.layout["xaxis"] = axis(self.axis(x), range=[low, high])
        height, y0 = self.range([old], nows), self.start_values(y)
        if y0 > 0 and low == 0 and not math.isfinite(self.value_of(self.now(y, at={x: 0}))):
            # a curve such as 200 / P has no end near zero, so the axis shows the part around the start
            tallest = calc("most", self.now(y), guess if guess is not None else 0)
            height = [0, level(3 * y0, calc("*", tallest, 1.15))]
        self.layout["yaxis"] = axis(self.axis(y), range=height)
        if flip:
            self.flip()
        # economists say curve, also for a straight one. In the own model of a student, the picture decides.
        shape = "line" if self.model.keywords == () and self._straight(x, y) else self.model.shape
        about = [
            {
                "moved": [x],
                "text": when(
                    self.shift,
                    f"The point moves along the {shape}, and the whole {shape} moves too.",
                    f"The point moves along the {shape}.",
                ),
            },
            {"moved": self.shift, "text": when([x], "", f"The whole {shape} moves.")},
        ]
        what = self.meaning.get(y) or y
        still = f"Which slider moves the point along the {shape}, and which one moves the whole {shape}?"
        if len(letters) == 0:
            still = f"Move {x}, and watch {y}."
        if values:
            at = [said(self.value_of(self.now(y, at={x: float(v)}))) for v in values]
            still = f"{x} = {_and(said(float(v)) for v in values)} give {y} = {_and(at)}. What do you notice?"
        letters = [i for i in self.now_numbers if i == x or i in letters]
        return self.finish(
            title or self.title_of(what),
            self.story([self.outcome(y)], letters, still, about + (notes or []), first),
            self.sliders(letters, (x,)),
            self.equation(y),
            next((eq.write(row, "html") for row in self.lines if row.name == y), ""),
        )

    def _straight(self, x: str, y: str) -> bool:
        """Is the graph a straight line, before a change and after it?"""
        x0 = abs(self.start_numbers[x]) or 1
        for start in (True, False):
            a, b, c = (self.value_of((self.start if start else self.now)(y, at={x: t * x0})) for t in (0.5, 1, 2))
            if not math.isfinite(a + b + c) or abs((c - b) - 2 * (b - a)) > 1e-7 * (abs(a) + abs(b) + abs(c)):
                return False
        return True

    def flip(self) -> None:
        """Change the two axes: economists put a price or an interest rate on the vertical axis."""
        sides = {"top left": "top right", "bottom right": "bottom left", "top right": "top right"}
        for t in self.data:
            t["x"], t["y"] = t["y"], t["x"]
            for side in ("textposition",):
                if isinstance(t.get(side), str):
                    t[side] = sides.get(t[side], t[side])
                elif side in t:
                    t[side] = "bottom left" if t[side].get("then") == "bottom right" else "top right"
        for a in self.layout["annotations"]:
            a["x"], a["y"] = a["y"], a["x"]
            a |= {"xanchor": "center", "yanchor": "bottom", "xshift": calc("*", a["yshift"], 2.4), "yshift": 2}
        self.layout["xaxis"], self.layout["yaxis"] = self.layout["yaxis"], self.layout["xaxis"]
        self.layout["margin"] = self.layout["margin"] | {"t": 26, "r": 30}

    def place(self) -> object:
        return the(self.model.place) if not self.named else THE_NAME

    def title_of(self, what: str) -> object:
        """Output gap in Islandia. A model without a name of its own needs only the first part."""
        what = what if len(what) == 1 else capital(what)  # y and Y are two different names
        if self.model.place == UNNAMED and not self.named:
            return what
        return words(f"{what} in ", self.place())

    def curves(self, x: str, sources: list[str], notes=None, title=None) -> Graph:
        """Several typed expressions in one graph, such as saving and wear."""
        colors = (BLUE, INK, SHIFT, GUESS)
        letters = self.needs(x, *sources)
        x0 = self.start_numbers[x]
        self.shift = [i for i in letters if i != x] + ["equation"]
        high = level(2.2 * x0 if x0 > 0 else 5, calc("*", calc("size", self.now(x)), 1.06))
        low = 0 if x0 > 0 else calc("*", high, -1)
        olds, news = [], []
        for source, color in zip(sources, colors, strict=False):
            said = eq.write(eq.Reader(eq.split(source.translate(eq.TYPED), ""), self.names, "").whole(), "html")
            mine = [i for i in self.needs(source) if i != x] + ["equation"]
            old, new = self.sweep(x, low, high, source, start=True), self.sweep(x, low, high, source)
            self.line(
                self.sweep(x, low, high, x),
                old,
                color,
                width=1.6,
                dash="dash",
                opacity=0.55,
                visible=when(mine, True, False),
            )
            self.line(self.sweep(x, low, high, x), new, color, f"{x} = %{{x:.3~g}}<br>{said} = %{{y:.3~g}}")
            self.dot(
                self.now(x),
                self.now(source),
                color=color,
                hover=words(f"{x} = ", self.now(x), f"<br>{said} = ", self.now(source)),
            )
            self.note(high, self.now(source, at={x: high}), said, color, xanchor="left", xshift=6)
            olds.append(old)
            news.append(new)
        self.layout["xaxis"] = axis(self.axis(x), range=[low, high])
        height, y0 = self.range(olds, news), max(self.start_values(s) for s in sources)
        if x0 > 0 and y0 > 0 and any(not math.isfinite(self.value_of(self.now(s, at={x: 0}))) for s in sources):
            tallest = 0  # a curve such as 200 / P has no end near zero, so the axis shows the part around the start
            for s in sources:
                tallest = calc("most", tallest, self.now(s))
            height = [0, level(3 * y0, calc("*", tallest, 1.15))]
        self.layout["yaxis"] = axis("", range=height)
        self.layout["margin"]["r"] = max(64, 20 + 8 * max(len(s) for s in sources))
        still = "Move a slider, and see which curve moves."
        names = [
            i for i in self.names if any(i in _letters(self.tree(s)) for s in sources) and i not in self.now_numbers
        ]
        return self.finish(
            title or words(self.place()),
            self.story([self.outcome(s) for s in sources if s in self.names], letters, still, notes or []),
            self.sliders(letters, (x,)),
            [row for i in sorted(names) for row in self.equation(i)],
        )

    def path(
        self,
        y: str | list[str],
        years: int,
        unit="year",
        rest=None,
        notes=None,
        title=None,
        first=None,
        more=(),
        ratio="",
        panel="",
        still=None,
        label=None,
        also=(),
        tell=(),
        room=1.15,
    ) -> Graph:
        """One or more letters over the years: the path of the start, and the path of now."""
        ys = [y] if isinstance(y, str) else y
        letters = [i for i in self.now_numbers if i in {*self.needs(*ys), *more} and i not in self.planned]
        self.shift = [*letters, "equation"]
        self.time(ys, years, unit, rest=rest, panel=panel, label=label, also=also, room=room)
        y = ys[0]
        what = _name(self.meaning.get(y)) or y
        if still is None:
            does, it = ("Do", "do they") if many(what) else ("Does", "does it")
            still = f"{does} {with_article(what)} keep changing, or {it} come to rest? Move a slider and compare."
        if first is None and self.own and len(ys) == 1:
            first = self._ends(y, years, unit, what)
        if self.shock:
            still = "The dashed line shows the years without the shock. " + still
        ends = []
        for one in ys:
            new, old = self.years(years, one), self.years(years, one, start=True)
            said = f"{_name(self.meaning.get(one)) or f'value of {one}'} after {years} {unit}s"
            ends.append(
                {"now": calc("last", new), "start": calc("last", old), "words": said, "plain": with_article(said)}
                | ({"many": True} if many(said) else {})
            )
        return self.finish(
            title or self.title_of(what),
            self.story(ends, letters, still, notes or [], first, tell),
            self.sliders(letters),
            [],
            ratio=ratio,
        )

    def _ends(self, y: str, years: int, unit: str, what: str) -> dict:
        """A stock that starts above zero can fall below it. Notes in a box or fish in the sea cannot."""
        path = self.years(years, y)
        below = calc("walk", calc("above", 0, path))  # 0 until the first year below zero
        first = calc("sum", calc("above", 0.5, below))
        falls = if_positive(pick(0, path), calc("-", years + 0.5, first), 0)
        verb = "fall" if many(what) else "falls"
        return if_positive(
            falls,
            words(
                f"In {unit} ",
                first,
                f", {with_article(what)} {verb} below zero. A box cannot hold less than nothing, so for such a thing the story ends there.",
            ),
            "",
        )

    def time(
        self,
        ys: list[str],
        years: int,
        unit: str = "year",
        rest=None,
        panel="",
        clock=False,
        room=1.15,
        label=None,
        also=(),
        colors=(BLUE, INK, SHIFT),
    ) -> None:
        """The part of a graph that shows letters over the years."""
        time = list(range(years + 1))
        olds, news = [], []
        for y, color in zip(ys, colors, strict=False):
            old, new = self.years(years, y, start=True), self.years(years, y)
            hover = f"{unit} %{{x}}<br>{self.meaning.get(y) or y}: %{{y:.3~g}}"
            self.line(
                time,
                old,
                GRAY if len(ys) == 1 else color,
                f"<b>start</b><br>{hover}",
                panel,
                width=2,
                dash="dash",
                opacity=0.7,
                visible=when(self.shift, True, False),
            )
            points = {"mode": "lines+markers", "marker": {"size": 6}} if years <= 20 else {}
            self.line(time, new, color, hover, panel, **points)
            olds.append(old)
            news.append(new)
            if len(ys) > 1:
                self.note(years, calc("last", new), y, color, panel, xanchor="left", xshift=6)
            elif not panel:
                self.ends(years, calc("last", new), calc("last", old), start_text="no shock" if self.shock else None)
            if clock:
                self.dot(
                    CLOCK,
                    self.now(y, year=CLOCK),
                    color=color,
                    panel=panel,
                    hover=words(f"{unit} ", CLOCK, f"<br>{y} = ", self.now(y, year=CLOCK)),
                )
        extra = []
        if rest is not None:
            self.line([0, years], [rest, rest], INK, panel=panel, width=1.4, dash="dot")
            falls = calc("-", self.now(ys[0], year=0), rest)  # the name stands on the side without the path
            self.note(
                0, rest, "rest", INK, panel, xanchor="left", xshift=9, yanchor=if_positive(falls, "top", "bottom")
            )
            extra = [rest]
        self.layout["xaxis" + panel] = axis(capital(unit), range=[0, years]) | (
            {"anchor": "y" + panel} if panel else {}
        )
        title = label or (self.axis(ys[0]) if len(ys) == 1 else " and ".join(ys))
        self.layout["yaxis" + panel] = axis(title, range=self.range(olds, [*news, *olds, *extra, *also], room)) | (
            {"anchor": "x" + panel} if panel else {}
        )

    def twice_the_first(self, y: str, years: int) -> float:
        """Room above a path for twice its first value, so that the axis often stays when a slider moves.

        The graph before the move and the graph after it can then be compared at a glance.
        """
        path = _flat(self.value_of(self.years(years, y, start=True)))
        return max(1.15, 2 * path[0] / max(path)) if path and path[0] > 0 else 1.15

    def two_panels(self) -> None:
        self.layout["xaxis"]["domain"], self.layout["xaxis2"]["domain"] = [0, 0.45], [0.58, 1]


class Side:
    """One half of a graph with two economies: the same drawing, where some letters have numbers of their own."""

    def __init__(self, d: Drawing, panel: str, own: dict[str, float]):
        self._d, self._panel, self._own = d, panel, own

    def __getattr__(self, name: str):
        return getattr(self._d, name)

    def now(self, source: str, at: dict | None = None, **more) -> dict:
        return self._d.now(source, at={**self._own, **(at or {})}, **more)

    def start(self, source: str, **more) -> dict:
        return self.now(source, start=True, **more)

    def sweep(self, *args, **more) -> dict:
        return self._d.sweep(*args, at=self._own, **more)

    def line(self, *args, **more) -> None:
        self._d.line(*args, panel=self._panel, **more)

    def dot(self, *args, **more) -> None:
        self._d.dot(*args, panel=self._panel, **more)

    def note(self, *args, **more) -> None:
        self._d.note(*args, panel=self._panel, **more)


def diamond(x: object, y: object, letter: str, guess: float) -> dict:
    """The prediction of a student, as one more point of a finished graph."""
    return {
        "type": "scatter",
        "mode": "markers+text",
        "x": [x],
        "y": [y],
        "text": ["your prediction"],
        "textposition": "bottom right",
        "textfont": {"color": GUESS},
        "cliponaxis": False,
        "xaxis": "x",
        "yaxis": "y",
        "marker": {"symbol": "diamond", "size": 12, "color": GUESS, "line": {"color": "white", "width": 1.4}},
        "hovertemplate": f"your prediction<br>{letter} = {show(guess)}<extra></extra>",
    }


def _and(parts) -> str:
    parts = list(parts)
    return " and ".join(parts) if len(parts) < 3 else ", ".join(parts[:-1]) + ", and " + parts[-1]


def _letters(tree: object) -> set[str]:
    if isinstance(tree, str):
        return {tree}
    if isinstance(tree, list):
        inside = tree[2] if tree[0] == "call" else tree[1:]
        return set().union(*(_letters(x) for x in inside))
    return set()


def _flat(x: object) -> list[float]:
    values = x if isinstance(x, list) else [x]
    return [v for v in values if isinstance(v, (int, float)) and math.isfinite(v)]


def _is_list(recipe: object) -> bool:
    return isinstance(recipe, list) or (
        isinstance(recipe, dict)
        and (
            recipe.get("$") in ("sweep", "years")
            or (recipe.get("$") == "calc" and "b" in recipe and (_is_list(recipe["a"]) or _is_list(recipe["b"])))
        )
    )
