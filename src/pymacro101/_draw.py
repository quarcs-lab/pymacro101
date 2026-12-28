"""The kinds of graphs that every model can use: a curve, several curves, a path over the years, and bars."""

from __future__ import annotations

import functools
import math
import re
from collections.abc import Callable
from contextlib import contextmanager

from pymacro101 import _equations as eq
from pymacro101._live import (
    CLOCK,
    NAME,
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
    was,
    when,
    words,
)
from pymacro101._look import ALONG, BLUE, GRAY, GUESS, INK, PALE, QUIET, SHIFT, axis, look
from pymacro101._say import tenth
from pymacro101._steps import all_steps, of_a_curve, points, tilted, tiny_move
from pymacro101._words import capital, clean, many, show, the, with_article

UNSEEN = "is so close to the dashed one that this picture cannot show the change"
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
        self.other = max(len(set(a) - set(b)) for a, b in (typed, typed[::-1])) or typed[0] != typed[1] or now.keys() != start.keys()  # how many equations are new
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
        self.legend: list[dict] = []
        self.chain: list[dict] = []
        self.moves: list[dict] = []
        self.pairs: list[Pair] = []
        self.parts: dict[str, tuple[list[int], list[int]]] = {}  # names for some lines and texts, so that a step can hold them back
        self.steps: dict | None = None
        self.source = ""
        self.layout = look(annotations=[])
        longest = max(len(model.place), len(before.place)) if named else 0
        self.layout["margin"]["r"] = max(64, 16 + 8 * longest)
        self.state = State(now, start, model.place, before.place, named, year)
        self.shift: list[str] = []
        self.timed = False  # True over the years: "without the change" says more than "before" there
        self.brief = False  # True in a graph with two narrow panels, where the names of the lines are short
        self.past_word = ""  # the word for a dashed line that shows something else, such as the line of year 0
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

    @contextmanager
    def part(self, name: str):
        """Everything that is drawn here gets this name."""
        data, notes = len(self.data), len(self.layout["annotations"])
        yield
        lines, texts = self.parts.setdefault(name, ([], []))
        lines += range(data, len(self.data))
        texts += range(notes, len(self.layout["annotations"]))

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

    @property
    def word(self) -> str:
        """What a dashed line, an open circle, and a gray frame show."""
        if self.past_word:
            return self.past_word
        if self.timed:
            return "without the shock" if self.shock else "without the change"
        return "before"

    @property
    def past(self) -> dict:
        return was(self.word)

    def old(self, x, y, now, color=BLUE, hover="", panel="", width=2, visible=True, bare=False, **more) -> int:
        """The same line before the change: dashed, in a lighter tone of its own color.

        `now` is where the line is now: its heights, or a pair (across, up) when it is described the other way. When
        both lie at the same place, the dashed line is not drawn, so that no line hides behind another one.
        Every line of before is drawn here, so that a dash has only one meaning in the library.
        """
        bold = words("<b>", self.past, "</b><br>", hover) if hover else ""
        self.line(x, y, PALE.get(color, color), bold, panel, width, "dash", visible=visible, **more)
        self.data[-1]["twin"] = now if isinstance(now, tuple) else (x, now)
        self.data[-1]["key"] = "" if bare else "dash"
        return len(self.data) - 1

    def old_dot(self, x, y, now: tuple, color=INK, hover="", panel="", visible=True, **more) -> int:
        """Where a point was before the change: an open circle, in a lighter tone. It has no other meaning."""
        bold = words("<b>", self.past, "</b>", *(["<br>", hover] if hover else []))
        self.dot(x, y, color=PALE.get(color, color), hover=bold, panel=panel, hollow=True, visible=visible, **more)
        self.data[-1] |= {"twin": ([now[0]], [now[1]]), "key": "ring", "textfont": {"color": QUIET}}
        return len(self.data) - 1

    def old_name(self, of: int, x, y, text, color=BLUE, panel="", **more) -> None:
        """The name of a dashed line. It is there as long as the line is there."""
        self.note(x, y, text, PALE.get(color, color), panel, **more)
        self.layout["annotations"][-1]["of"] = of

    def frame(self, x, y, now, base=None, now_base=0, width=0.74, panel="", visible=True, turned=False, **more) -> int:
        """A bar as it was before the change: a gray frame, wider than the bar, so that both can be seen."""
        self.data.append({
            "type": "bar", "x": x, "y": y, "width": width, "xaxis": "x" + panel, "yaxis": "y" + panel, "hoverinfo": "skip",
            "marker": {"color": "rgba(0,0,0,0)", "line": {"color": "#6f6f6f", "width": 1.6}}, "visible": visible, "key": "frame",
            **({} if base is None else {"base": base}), **({"orientation": "h"} if turned else {}), **more,
        })  # fmt: skip
        self.data[-1]["twin"] = (now, y) if turned else (x, now)
        if base is not None:
            self.data[-1]["foot"] = now_base
        return len(self.data) - 1

    def mark(self, x, y, text="", side="top left", color=INK, hover="", panel="", **more) -> None:
        """A place with a meaning of its own, such as a resting point. It is a square, because an open circle is the past."""
        self.dot(x, y, text, side, color, hover, panel, symbol="square", **more)
        self.data[-1]["marker"] |= {"size": 9}

    def arrow(self, x, y, color: str, n: int, panel="", **more) -> None:
        """A line with an arrow at its end. When it would be shorter than its own head, it stays hidden."""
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
                "long": True,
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

    def ends(self, x, now_y, start_y, of: int, panel="", now_text=None, color=BLUE) -> None:
        """Names at the right end of the line before the change and of the line of now."""
        apart = calc("side", now_y, start_y)
        now = NAME if self.named else "now"
        self.note(
            x, now_y, when([*self.shift], now_text or now, now_text or ""), color, panel,
            xanchor="left", xshift=6, yshift=calc("*", apart, 13 if self.timed else 7),
        )  # fmt: skip
        there = {"without the change": "without<br>the change", "without the shock": "no shock"}.get(self.word, self.word)
        self.old_name(
            of, x, start_y, when([*self.shift], was(there), ""), color, panel,
            align="left", xanchor="left", xshift=6, yshift=calc("*", apart, -10 if "<" in there else -7),
        )  # fmt: skip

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

    def needs(self, *sources: str, this_year: bool = False) -> list[str]:
        """The numbers on which these letters depend, in the order in which they were typed.

        `this_year` leaves out those that work only through the next years: saving changes the tools of next year."""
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
        time = {} if this_year else eq.moves(self.lines)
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

    def row(self, name: str, source: str = "", who: str = "", of: dict | None = None, without=(), **more) -> list[dict]:
        """One equation for a card: every letter has its number of the year below it, and the result stands first.

        Without `source`, it is the line of the model. `of` has recipes for letters that are no letters of the model,
        such as the income of next year. `without` leaves out letters that only add zero.
        """
        if not source:
            found = [x.right for x in self.lines if x.name == name and x.right is not None and not x.is_number]
            if not found:
                return []
            tree = found[0]
        else:
            tree = eq.Reader(eq.split(source.translate(eq.TYPED), source), self.names | set(of or ()), source).whole()
        for i in without:
            tree = _without(tree, i)
        return [{"name": name, "who": who, "terms": _stacks(tree), "of": of or {}, **more}]

    def card(self, n: int, title: str, *rows: list[dict], label: str = "", also: tuple[str, ...] = (), means: dict[str, str] | None = None) -> list[dict]:  # fmt: skip
        """The equations that belong to picture n. The letters in `also` are orange too: they are points of a picture.
        `means` explains the letters of the equations in one small line."""
        all_rows = [r for row in rows for r in row]
        letters = {s.get("i") for r in all_rows for t in r["terms"] for s in t}
        means = ". ".join(f"{i}: {words_}" for i, words_ in (means or {}).items() if i in letters)
        return (
            [{"n": n, "label": label or str(n), "title": title, "rows": all_rows, "also": list(also)} | ({"means": means + "."} if means else {})]
            if all_rows
            else []
        )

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
        } | ({"new": "the new equation" if self.other == 1 else "the new equations"} if self.other and not self.named else {})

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
                    "positive": self.model.only_positive or i in self.model.positive,
                    "kind": "" if not along else "along" if i in along else "shift",
                }
                | self._ends_of(i)
            )
        return found

    def _ends_of(self, i: str) -> dict:
        """What a student can type beside a slider, and the shock that the slider waits for."""
        low, high = (None, None)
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
            "fraction": i in self.model.parts,
            "share": bool(self.model.share_limit(i)),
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
        self.settle()
        more |= {"legend": self.legend, "moves": self.moves, "steps": self.steps, "chain": self.chain}
        picture = Picture(
            title, self.data, self.layout, story, sliders, list(equations), subtitle, source=self.source, **more
        )
        return Graph(self.engine, self.before, self.state, picture)

    def settle(self) -> None:
        """Compare every dashed line, open circle, and frame with its line of now, and write the key of the graph.

        Something that did not move is not drawn twice. An arrow needs more length than its own head.
        """
        keys: dict[str, list[int]] = {}
        added = [t for s in (all_steps(self.steps) if self.steps else []) for t in s["add"]]
        for i, t in enumerate([*self.data, *added]):
            twin, key, long, foot = (t.pop(k, None) for k in ("twin", "key", "long", "foot"))
            if key and i < len(self.data):
                keys.setdefault(key, []).append(i)
            if twin is None and not long:
                continue
            panel, spans = t.get("yaxis", "y")[1:], []
            for one in ("xaxis", "yaxis"):
                shape = self.layout.get(one + panel, {})
                ends = shape.get("range")
                flat = shape.get("type") in ("log", "category") or ends is None or not isinstance(ends, (list, tuple))
                spans.append(None if flat else calc("size", calc("-", ends[1], ends[0])))
            if long:
                first, last = ([one[0], one[-1]] if isinstance(one, list) else [pick(0, one), calc("last", one)] for one in (t["x"], t["y"]))  # fmt: skip
                sides = [(first[0], first[1], spans[0]), (last[0], last[1], spans[1])]
                least = long if long is not True else 0.16 if "2" in panel or "xaxis2" in self.layout else 0.07
            else:
                sides = [(old, now, span) for old, now, span in zip((t["x"], t["y"]), twin, spans) if old is not now]
                least = {"dash": 0.006, "ring": 0.012}.get(key, 0.004)
            if foot is not None:
                sides.append((t["base"], foot, spans[1]))
            far = None
            for old, now, span in sides:
                if span is None:
                    continue
                gap = calc("/", calc("max", calc("size", calc("-", now, old))), span)
                far = gap if far is None else calc("most" if not long else "+", far, gap)
            if key == "frame":  # a bar of nothing has no frame
                full = calc("-", calc("max", calc("size", t["y"] if "orientation" not in t else t["x"])), 1e-9)
                t["visible"] = if_positive(full, t.get("visible", True), False)
            if far is not None:
                t["visible"] = if_positive(calc("-", far, least), t.get("visible", True), False)
        if keys and not self.legend:
            same = "dashed, same color: " if len({self.data[i]["line"]["color"] for i in keys.get("dash", [])}) > 1 else "dashed: "  # fmt: skip
            texts = {"dash": words(same, self.past), "ring": words("open point: ", self.past), "frame": words("gray frame: ", self.past)}  # fmt: skip
            solid = [{"mark": "line", "text": words("solid: ", {"$": "name", "or": "now"}), "color": INK, "traces": keys["dash"]}] if "dash" in keys else []  # fmt: skip
            full = [{"mark": "point", "text": words("full point: ", {"$": "name", "or": "now"}), "color": INK, "traces": keys["ring"]}] if "ring" in keys and "dash" not in keys else []  # fmt: skip
            self.legend = solid + full + [
                {"mark": k, "text": texts[k], "color": QUIET, "traces": keys[k]} for k in ("dash", "ring", "frame") if k in keys
            ]  # fmt: skip

    # Whole graphs -----------------------------------------------------------------------------------

    def curve(self, x: str, y: str, guess=None, first=None, notes=None, title=None, values=None, flip=False, reasons=None) -> Graph:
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
        before = self.old(self.sweep(x, low, high, x), old, new, BLUE, hover, visible=when(self.shift, True, False))
        self.line(self.sweep(x, low, high, x), new, BLUE, hover)
        if values:
            ys = self.at(x, values, y)
            points = {"mode": "markers+text", "marker": {"size": 9, "color": BLUE}, "textposition": "bottom right"}
            self.line(values, ys, BLUE, hover, text=labels(ys), textfont={"color": BLUE}, cliponaxis=False, **points)
        rests = y.endswith("*") and bool(eq.moves(self.lines))  # each point of the curve needs many years, so no arrow goes along it
        path = (self.start(x), self.now(x))
        bridge = self.now(y, start=self.shift)
        self.arrow(
            self.sweep(x, *path, x, 30, even=True),
            self.sweep(x, *path, y, 30, even=True, start=True),
            ALONG,
            30,
            visible=False if rests else when([x], True, False),
        )
        self.arrow([self.now(x), self.now(x)], [bridge, self.now(y)], SHIFT, 1, visible=when(self.shift, True, False))
        any_move = [x, *self.shift]
        rises = calc(
            "-",
            self.now(y, at={x: high}),
            self.now(y, at={x: low}) if x0 <= 0 else self.now(y, at={x: calc("*", high, 0.05)}),
        )
        self.old_dot(
            self.start(x), self.start(y), (self.now(x), self.now(y)),
            text=when(any_move, words(f"{y} = ", self.start(y)), ""),
            side=if_positive(rises, "bottom right", "top right"),  # the side without the arrow
            hover=words(f"{x} = ", self.start(x), f"<br>{y} = ", self.start(y)),
        )  # fmt: skip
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
        self.ends(high, self.now(y, **tail), self.start(y, **tail), before)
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
        # a number such as the saving rate is in the model, but it leaves the curve of this year where it is
        direct = [i for i in self.needs(y, this_year=True) if i != x]
        moved = self.moved_at(x, y, low, high, height)
        time = self.model.time
        way, there = f"takes many {time}s, and it is not on this {shape}.", f"The point moves along the {shape}"
        alone = f"{there}." if x in self.needs(y, this_year=True) else f"{there}. A change of {x} works only through the next {time}s."
        if rests:
            there = f"This is another place on the same {shape}"
            alone = f"{there}. The way to it {way}"
        if x not in self.needs(y):
            there = alone = f"{x} does not change {y}, so the {shape} is flat."
        about = [
            {
                "moved": [x],
                "text": if_positive(
                    moved,
                    f"{there.replace('the same', 'the')}, and the whole {shape} moves too." if x in self.needs(y) else f"{there} The whole {shape} moves.",
                    alone,
                ),
            },
            {
                "moved": self.shift,
                "text": if_positive(
                    moved,
                    when([x], "", self.moves_or_turns(shape, x, y, low, high, height, flip)),
                    words(f"The {shape} stays.", when([*direct, "equation"], "", when([x], f" The other change works only through the next {time}s.", f" This change works only through the next {time}s."))),
                ),
            },
        ]  # fmt: skip
        what = self.meaning.get(y) or y
        moves = f"brings the point to another place on the {shape}" if rests else f"moves the point along the {shape}"
        still = f"Which slider {moves}, and which one moves the whole {shape}?"
        if x not in self.needs(y):
            still = f"Move {x}. Does {y} change?"
        elif not direct:
            still = f"Move {x}, and watch {y}."
        if values:
            at = [said(self.value_of(self.now(y, at={x: float(v)}))) for v in values]
            still = f"{x} = {_and(said(float(v)) for v in values)} give {y} = {_and(at)}. What do you notice?"
        if guess is None and not values and self.before is None:  # the words of a class are true only for its own equations
            why = (reasons or {}) if self.model._as_taught() else {}
            if rests:
                two = "two resting points" if "rest" in self.meaning.get(y, "") else "the long run before and after"
                why = {"compare": f"This compares {two}. The way from one to the other {way}"} | why
            of_a_curve(self, x, y, low, high, height, shape, self._straight(x, y), why, flip)
        letters = [i for i in self.now_numbers if i == x or i in letters]
        return self.finish(
            title or self.title_of(what),
            self.story([self.outcome(y)], letters, still, about + (notes or []), first),
            self.sliders(letters, (x,)),
            self.equation(y),
            next((eq.write(row, "html") for row in self.lines if row.name == y), ""),
        )

    def moved_at(self, x: str, y: str, low, high, height) -> dict:
        """Positive when the line has another place than before. A growth rate, for example, moves only later years."""
        return calc("-", calc("max", calc("size", self.gaps_at(x, y, low, high))), tiny_move(self.start(y)))

    def gaps_at(self, x: str, y: str, low, high) -> list:
        """How far the line moved, near its left end, at the point, and at its right end."""
        near = calc("+", low, calc("*", calc("-", high, low), 0.05))
        return [calc("-", self.now(y, at={x: at}), self.now(y, at={x: at}, start=True)) for at in (near, self.now(x), high)]

    def moves_or_turns(self, shape: str, x: str, y: str, low, high, height, flip: bool) -> object:
        """The whole line moves, or it turns: then it also becomes steeper or flatter. When it stays, the words say so."""
        moved, stays = self.moved_at(x, y, low, high, height), f"The {shape} does not move."
        if not self._straight(x, y):
            return if_positive(moved, f"The whole {shape} moves.", stays)
        climb = [calc("-", self.now(y, at={x: high}, start=s), self.now(y, at={x: low}, start=s)) for s in ((), True)]
        gaps = self.gaps_at(x, y, low, high)
        tilt = tilted(gaps, height)
        almost = if_positive(calc("-", calc("size", calc("-", gaps[2], gaps[0])), tiny_move(self.start(y))), "almost ", "")
        steeper = calc("-", calc("size", climb[0]), calc("size", climb[1]))
        names = ("flatter", "steeper") if flip else ("steeper", "flatter")
        turns = words(f"The whole {shape} turns and becomes ", if_positive(steeper, *names), ".")
        return if_positive(moved, if_positive(tilt, turns, words(f"The whole {shape} moves, and its slope stays ", almost, "the same.")), stays)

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
            a.pop("align", None)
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
            self.old(self.sweep(x, low, high, x), old, new, color, visible=when(mine, True, False))
            self.line(self.sweep(x, low, high, x), new, color, f"{x} = %{{x:.3~g}}<br>{said} = %{{y:.3~g}}")
            self.old_dot(self.start(x), self.start(source), (self.now(x), self.now(source)), color)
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
        rests=None,
    ) -> Graph:
        """One or more letters over the years: the path of the start, and the path of now."""
        ys = [y] if isinstance(y, str) else y
        letters = [i for i in self.now_numbers if i in {*self.needs(*ys), *more} and i not in self.planned]
        self.shift, self.timed = [*letters, "equation"], True
        self.time(ys, years, unit, rest=rest, panel=panel, label=label, also=also, room=room, rests=rests)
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
        rests=None,
    ) -> None:
        """The part of a graph that shows letters over the years. `rests` is positive when the `rest` exists."""
        self.timed = True
        time = list(range(years + 1))
        olds, news = [], []
        for y, color in zip(ys, colors, strict=False):
            old, new = self.years(years, y, start=True), self.years(years, y)
            hover = f"{unit} %{{x}}<br>{(self.meaning.get(y) or y).removesuffix(' in year 0')}: %{{y:.3~g}}"
            before = self.old(time, old, new, color, hover, panel, visible=when(self.shift, True, False))
            points = {"mode": "lines+markers", "marker": {"size": 6}} if years <= 20 else {}
            self.line(time, new, color, hover, panel, **points)
            olds.append(old)
            news.append(new)
            if len(ys) > 1:
                self.note(years, calc("last", new), y, color, panel, xanchor="left", xshift=6)
            elif not panel:
                self.ends(years, calc("last", new), calc("last", old), before)
                self.layout["margin"]["r"] = max(80, self.layout["margin"]["r"])  # room for "without the change"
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
            shown = {} if rests is None else {"visible": if_positive(rests, True, False)}
            self.line([0, years], [rest, rest], INK, panel=panel, width=1.4, dash="dot", **shown)
            falls = calc("-", self.now(ys[0], year=0), rest)  # the name stands on the side without the path
            self.note(
                0, rest, "rest" if rests is None else if_positive(rests, "rest", ""), INK, panel, xanchor="left", xshift=9, yanchor=if_positive(falls, "top", "bottom")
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

    def pair(
        self, panel: str, now: str, old: str, letter: str, ends: tuple, span: object, color: str, name: str, hover: str = "",
        turned: bool = False, pivot: object = 0, straight: bool = True, tilts: dict | None = None, at: dict | None = None, even: bool = True, rides: bool = True,
    ) -> Pair:  # fmt: skip
        """One line of the model twice: now, and in the same year without the change.

        Both have the same color, and the second one is lighter and dashed. When both lie at the same place, only the
        solid one is drawn, and its name says that it did not move. `moves` tells in words what the line did: it moved
        with the same slope, it turned around the point at `pivot`, or it stayed. `turned` lines have the free letter
        on the vertical axis. `rides` is false when the point of the graph is not always on this line.
        """
        trees, free = (
            {},
            letter if letter in self.now_numbers else "side",
        )  # k is a number of the model, and y follows it
        for key, source in (("now", now), ("old", old)):
            if free == "side":
                source = re.sub(rf"(?<!past )(?<!\w){re.escape(letter)}(?!\w)", "side", source)
            trees[key] = {
                "of": self.tree(source, (free,)),
                **(at or {}),
                **({"start": True} if key == "old" else {}),
            }
        made = Pair(trees, free, ends, span, name, color, panel, turned)
        made.straight = straight
        low, high = ends
        for key, style in (("old", {"width": 2, "dash": "dash", "visible": if_positive(made.moved, True, False)}), ("now", {"width": 2.4})):  # fmt: skip
            steps = {"$": "sweep", "x": free, "from": low, "to": high, "n": 40 if even else 100, "even": even}
            up, across = {**steps, **trees[key]}, {**steps, **trees[key], "of": free}
            self.line(*((up, across) if turned else (across, up)), PALE[color] if key == "old" else color, hover if key == "now" else "", panel, **style)  # fmt: skip
            if key == "old":
                self.data[-1]["key"], made.of = "dash", len(self.data) - 1
        self.pairs.append(made)
        self.moves.append({"n": int(panel or 1), "name": capital(name), "color": color, "text": made.said(pivot, straight, tilts or {}, rides, self.year)})  # fmt: skip
        made.rides = rides
        return made

    def shifted(self, pair: Pair, place: object) -> None:
        """A green arrow from the dashed line to the solid one: the line shifts. It stands there while this is the news of
        the year: in the first year, or in every year when the line stays at its new place. A line that turns has no arrow."""
        ends = [pair.at("old", place), pair.at("now", place)]
        straight = calc("-", calc("size", calc("-", pair.gap(pair.ends[1]), pair.gap(pair.ends[0]))), calc("*", pair.small, 2))
        news = calc("-", (self.year or 0) + 0.5, CLOCK) if "year" in pair.trees["now"] else 1
        there = calc("least", calc("least", pair.moved, news), calc("*", straight, -1) if pair.straight else 1)
        across = [place, place]
        self.arrow(*((ends, across) if pair.turned else (across, ends)), SHIFT, 1, pair.panel)
        self.data[-1] |= {"visible": if_positive(there, True, False), "key": "shift"}
        self.data[-1]["line"], self.data[-1]["marker"]["size"] = {"color": SHIFT, "width": 3}, [0, 14]
        self.data[-1]["marker"]["standoff"] = [0, 2]

    def instead(self, m: object) -> str:
        """What the dashed lines show, for the key: the island without the change, or the island before .change(m=0)."""
        first = m._before
        if first is None:
            return self.word
        moved = [i for i in m._numbers if i in first._numbers and abs(m._numbers[i] - first._numbers[i]) > 1e-9]
        if len(moved) != 1 or first._numbers[moved[0]] == 0:  # a shock that was not there before
            return self.word
        return f"with {moved[0]} = {show(first._numbers[moved[0]])}"

    def link(self, n: int, name: str, now: object, old: object = None, text: Callable | None = None, unit: str = "", own: list[dict] | None = None, alone: bool = False) -> None:  # fmt: skip
        """One number of the strip under the title: the orange point of picture n, and below it the number without the change.

        `own` has several numbers with a name and a color each, for a picture with two islands. `alone` leaves out the
        arrow before this number, because the result comes from another picture and not from the one before.
        """
        text = text or tenth
        part = {"n": n, "name": name, "own": own or []} | ({"alone": True} if alone else {})
        if now is not None:
            part["now"] = words(text(now), unit)
        if old is not None:
            far = calc("-", calc("size", calc("-", text(now), text(old))), 1e-9)
            part["old"] = if_positive(far, words("not ", text(old), unit), "")
        self.chain.append(part)

    def tag(self, pair: Pair, place: object, above: object, inside: tuple, old: bool = False) -> None:
        """The name of a line, at the line: above it when `above` is positive, and below it otherwise.

        `place` is a number on the free axis, and `inside` the part of the other axis where a name can stand. A line
        that leaves the picture gets its name where it is still inside. A small picture has room for one word only.
        """
        key = "old" if old else "now"
        spot = {"$": "spot", "line": pair.trees[key], "x": pair.free, "ends": list(pair.ends), "place": place, "inside": list(inside)}  # fmt: skip
        place, there = spot | {"part": 0}, spot | {"part": 1}
        text = self.names_of(pair, " without<br>the change" if self.timed else " before")[old]  # fmt: skip
        ends = (
            ("left", "right") if pair.turned else ("right", "left")
        )  # a falling line has its free place on the other side
        color = PALE[pair.color] if old else pair.color
        self.note(
            *((there, place) if pair.turned else (place, there)), if_positive(pair.moved, text, "") if old else text, color, pair.panel,
            name="short:" + ("" if old else pair.name), align="left", xanchor=if_positive(above, *ends),
            yanchor=if_positive(above, "bottom", "top"), xshift=if_positive(above, *((4, -4) if pair.turned else (-4, 4))),
            yshift=if_positive(above, 3, -3), font={"color": color, "size": 12 if old else 13},
        )  # fmt: skip

    def tags(self, pair: Pair, inside: tuple, top: object = -1) -> None:
        """The names of both lines, each on the side that is away from the other one. `top` moves the name of a falling
        line that stands still to its upper end."""
        low, high = pair.ends
        part = [calc("+", low, calc("*", calc("-", high, low), i)) for i in ((0.2, 0.82) if pair.turned else (0.03, 0.97))]  # fmt: skip
        room = calc("-", inside[1], inside[0])
        inside = [calc("+", inside[0], calc("*", room, i)) for i in (0.16, 0.87)]
        if pair.turned:
            turns = calc("-", calc("size", calc("-", pair.gap(high), pair.gap(low))), pair.small)
            right = if_positive(turns, -1, calc("-", pair.gap(part[0]), pair.small))  # the whole line shifts to the right
            here = if_positive(pair.moved, if_positive(right, part[1], part[0]), if_positive(top, part[1], part[0]))
            self.tag(pair, here, if_positive(pair.moved, if_positive(right, 1, -1), top), inside)
            turns = if_positive(top, -1, turns)
            low_ = if_positive(turns, 1, right)  # the dashed line has its name at the lower end, on the left
            self.tag(pair, if_positive(low_, part[0], part[1]), if_positive(low_, -1, 1), inside, old=True)
            return
        above = calc("-", pair.gap(part[1]), pair.small)
        self.tag(pair, if_positive(above, part[1], part[0]), above, inside)
        self.tag(pair, if_positive(above, part[0], part[1]), calc("*", above, -1), inside, old=True)

    def told(self, name: str, color: str, gap: object, small: object, shape="line", panel="", across=False, other: object = None, steeper: object = 0) -> None:  # fmt: skip
        """What one line did, for a graph with several lines: it moved, it turned, or it did not move.

        `gap` is how far one end of the line moved, and `other` how far the other end did. When the two differ, the line
        turned, and `steeper` is positive when it became steeper.
        """
        goes = ("shifts to the right", "shifts to the left") if across else ("shifts up", "shifts down") if shape == "line" else ("lies higher now", "lies lower now")  # fmt: skip
        moved, far = if_positive(gap, *goes), calc("size", gap)
        if other is not None:
            tilt = calc("-", calc("size", calc("-", gap, other)), small)
            moved = if_positive(tilt, words("turns and becomes ", if_positive(steeper, "steeper", "flatter")), words(moved, ", and its slope stays the same"))  # fmt: skip
            far = calc("most", far, calc("size", other))
        text = if_positive(calc("-", far, small), words(f"the {shape} ", moved, "."), f"the {shape} does not move.")
        self.moves.append({"n": int(panel or 1), "name": capital(name), "color": color, "text": text})

    def names_of(self, pair: Pair, past: str) -> tuple[object, object]:
        """The name of a line now, and the name of its dashed line. Narrow panels need short names."""
        still = when("any", if_positive(pair.moving, "", ", not moved")) if not self.brief else ""
        if still and self.timed:  # later, a line can be back at its old place, and then it did move
            still = if_positive(calc("-", 1.5, CLOCK), still, "")
        old = {"without the change": "without<br>the change"}.get(self.word, self.word) if self.brief else pair.name + past
        return words(pair.name, if_positive(pair.moved, " now", still)), old

    def beside(self, pair: Pair, place: object, old_place: object = None, side: object = 1, anchor: str = "right") -> None:  # fmt: skip
        """The names of both lines, each on the side away from the other line. `place` is a number on the free axis.

        `side` says where the name stands when the line did not move: 1 is above it, or to the right of a turned line.
        """
        old_place = place if old_place is None else old_place
        for key, at in (("now", place), ("old", old_place)):
            first = calc("*", if_positive(pair.moved, pair.gap(at), side), 1 if key == "now" else -1)
            text = self.names_of(pair, " " + self.word)[key == "old"]
            if pair.turned:
                spot = (pair.at(key, at), at)
                more = {"xanchor": if_positive(first, "left", "right"), "yanchor": "middle", "xshift": if_positive(first, 6, -6)}  # fmt: skip
            else:
                spot = (at, pair.at(key, at))
                more = {"xanchor": anchor, "yanchor": if_positive(first, "bottom", "top"), "yshift": if_positive(first, 4, -4)}  # fmt: skip
            if key == "now":
                self.note(*spot, text, pair.color, pair.panel, **more)
            else:
                self.old_name(pair.of, *spot, text, pair.color, pair.panel, **more)

    def was(self, panel: str, old: tuple, now: tuple, spans: tuple, arrow: bool = True, color: str = ALONG) -> None:
        """Where the orange point would be in the same year without the change, and an arrow to the point of now."""
        far = calc("+", *(calc("/", calc("size", calc("-", b, a)), s) for a, b, s in zip(old, now, spans, strict=True)))
        for one, pair in zip(
            self.moves, self.pairs, strict=True
        ):  # after some years, the line and the point can be back
            if one["n"] == int(panel or 1):
                back = f"the line and the point are where they {'would be ' if self.timed else 'were '}{self.word}."
                back = if_positive(pair.hidden, f"the line {UNSEEN}.", words(back, if_positive(pair.moving, pair.lately, "")))
                one["text"] = if_positive(calc("most", calc("-", far, 0.01), pair.moved), one["text"], back)
        if arrow:
            long, along = calc("-", far, 0.13), 1
            still = [calc("*", p.moved, -1) for p in self.pairs if p.panel == panel and p.rides]
            if self.timed and still:  # orange only when the point moves along one line that did not shift, and gray when it jumps
                along = calc("+", functools.reduce(lambda a, b: calc("most", a, b), still), 1e-9)
            for tone, there in ((color, along), (GRAY, calc("*", along, -1)))[: 2 if along != 1 else 1]:
                self.arrow([old[0], now[0]], [old[1], now[1]], tone, 1, panel, visible=if_positive(calc("least", long, there), True, False))  # fmt: skip
                self.data[-1]["line"], self.data[-1]["marker"]["size"] = {"color": tone, "width": 2}, [0, 12]
                self.data[-1]["marker"]["standoff"] = [0, 6]
                self.data[-1]["key"] = "along" if tone != GRAY and still else "jump"
        self.dot(*old, color=color, panel=panel, hollow=True, hover="the same year without the change" if self.timed else self.past, visible=if_positive(calc("-", far, 0.03), True, False))  # fmt: skip
        self.data[-1]["marker"] |= {"size": 9, "line": {"color": color, "width": 2}}
        self.data[-1]["key"] = "ring"

    def four_panels(self, heads: list[tuple[str, str]], legend: list[tuple]) -> None:
        """Two panels above two others, also on a phone: 1 and 2 at the top, 3 and 4 below them.

        The key explains every mark: its kind, the words, its color, a recipe that says if it is there, and the number of
        its picture when it belongs to only one. Each head has a name and the words for the vertical axis. They stand above the panel, so that a narrow
        screen keeps its width for the picture.
        """
        across, down = ([0, 0.44], [0.56, 1]), ([0.61, 1], [0, 0.39])
        place = {"xanchor": "left", "yanchor": "bottom"}
        for n, (name, what) in enumerate(heads):
            panel = "" if n == 0 else str(n + 1)
            for one, domain, other in (("xaxis", across[n % 2], "y"), ("yaxis", down[n // 2], "x")):
                axis_ = self.layout[one + panel]
                axis_ |= {"domain": domain, "anchor": other + panel}
                axis_["title"] = {"text": axis_["title"]["text"], "standoff": 4, "font": {"size": 12}}
            corner = {
                "xref": f"x{panel} domain",
                "yref": f"y{panel} domain",
                "align": "left",
                "xshift": -22,
                "yshift": 8,
            }
            self.note(0, 1, f"<b>{n + 1}. {name}</b><br>{what}", INK, panel, **corner, **place)
        self.timed = True
        self.legend = [
            {"mark": m, "text": t, "color": c, "show": show[0] if show else True, "n": show[1] if len(show) > 1 else 0} for m, t, c, *show in legend
        ]
        # the past is in the key when it is in a picture: not before a change, and not when both are at the same place
        past = {
            "dash": [i for i, t in enumerate(self.data) if t.get("line", {}).get("dash") == "dash"],
            "ring": [i for i, t in enumerate(self.data) if t.get("marker", {}).get("color") == "white"],
            "shift": [i for i, t in enumerate(self.data) if t.get("key") == "shift"],
            "along": [i for i, t in enumerate(self.data) if t.get("key") == "along"],
        }
        past["past"] = past["dash"] + past["ring"]
        for one in self.legend:
            if traces := past.get(one["mark"]):
                one |= {"show": False, "traces": traces}
        self.layout["margin"] |= {"l": 40, "r": 26, "t": 48, "b": 46}


def _without(tree: object, letter: str) -> object:
    """The same equation without one letter that is added or taken away: r + m (π − target) + premium."""
    if isinstance(tree, eq.Two):
        if tree.sign in "+-" and tree.right == eq.Name(letter):
            return _without(tree.left, letter)
        return eq.Two(tree.sign, _without(tree.left, letter), _without(tree.right, letter), tree.spoken)
    return tree


def _stacks(tree: object) -> list[list[dict]]:
    """An equation in small stacks: the letter or the sign above, and its number or the same sign below.

    A line can break before + and − outside of brackets, so each term is a list of its own. {"i": "π"} is a letter, and {"up": True}
    stands higher, as in a power. A sign that nobody writes between two letters stands only between the numbers.
    """
    holes = {i: f"⟦{i}⟧" for i in eq.letters_in(tree)} | {"×": "⟦×⟧"}
    terms, up, deep = [[]], False, 0
    for part in re.findall(r"</?sup>|⟦.+?⟧| [+−] |(?:(?! [+−] )[^<⟦])+", eq.write(tree, "html", holes)):
        if part in ("<sup>", "</sup>"):
            up = part == "<sup>"
            continue
        if part in (" + ", " − ") and not up and not deep:
            terms.append([])
        deep += part.count("(") - part.count(")")
        piece = {"quiet": " × "} if part == "⟦×⟧" else {"i": part[1:-1]} if part[0] == "⟦" else {"sign": part}
        terms[-1].append(piece | ({"up": True} if up else {}))
    return [t for t in terms if t]


class Pair:
    """One line of now, and the same line without the change."""

    def __init__(
        self, trees: dict, free: str, ends: tuple, span: object, name: str, color: str, panel: str, turned: bool
    ):
        self.trees, self.ends, self.name, self.color, self.panel, self.turned = trees, ends, name, color, panel, turned
        self.free = free
        self.small = calc("*", span, 0.008)
        self.moved = calc("-", calc("most", *(calc("size", self.gap(i)) for i in ends)), self.small)
        self.hidden = calc("-", calc("most", *(calc("size", self.gap(i)) for i in ends)), 0.05)  # it moved, but a long axis can hide it
        self.straight, self.rides = True, True
        self.moving, self.lately = -1, ""  # did it move since last year, and the words for it

    def at(self, key: str, place: object) -> dict:
        tree = self.trees[key]
        return {"$": "value", **tree, "at": {**tree.get("at", {}), self.free: place}}

    def gap(self, place: object) -> dict:
        """How far the line of now is from the other one: up, or to the right for a turned line."""
        return calc("-", self.at("now", place), self.at("old", place))

    def did(self, pivot: object, span: object) -> dict[str, object]:
        """The same in small parts, for the steps: how far the line moved at the pivot, and if it turned there."""
        dust = calc("*", span, 1e-5)
        climb = [calc("-", self.at(k, self.ends[1]), self.at(k, self.ends[0])) for k in ("now", "old")]
        jump, tilt = self.gap(pivot), calc("-", *climb)
        turned, more = self.turned, calc("-", calc("size", climb[0]), calc("size", climb[1]))
        names = ("becomes flatter", "becomes steeper") if turned else ("becomes steeper", "becomes flatter")
        flat = calc("-", dust, calc("size", climb[0]))
        return {
            "jump": jump, "shifts": calc("-", calc("size", jump), dust), "turns": calc("-", calc("size", tilt), dust),
            "goes": if_positive(jump, "to the right" if turned else "up", "to the left" if turned else "down"),
            "tilts": if_positive(flat, "is upright now" if turned else "is flat now", if_positive(more, *names)),
            "moves": calc("-", calc("most", *(calc("size", self.gap(i)) for i in self.ends)), dust),
        }  # fmt: skip

    def said(self, pivot: object, straight: bool, tilts: dict, rides: bool = True, first: int | None = None) -> dict:
        """What the line did, compared with the dashed one, and since last year.

        `first` is the year with which the clock of the graph starts, and nothing in a graph without years. Then "it
        moves up" is right only as long as this is also what happened since last year. Later, the words say where the
        line is, compared with the dashed line of the same year, and what it did since last year.
        """
        still = if_positive(self.hidden, UNSEEN, "does not move. The change is a movement along the line" if rides else "does not move")
        jump, shape = self.gap(pivot), "line" if straight else "curve"
        jumps = calc("-", calc("size", jump), self.small)
        self.shifts = calc("least", self.moved, jumps)
        there = if_positive(self.hidden, f"the {shape} {UNSEEN}.", f"the {shape} is where it would be without the change.")
        if straight:
            climb = [calc("-", self.at(k, self.ends[1]), self.at(k, self.ends[0])) for k in ("now", "old")]
            tilt = calc("-", calc("size", calc("-", *climb)), self.small)
            more = calc("-", calc("size", climb[0]), calc("size", climb[1]))
            flat = calc("-", self.small, calc("size", climb[0]))
            if self.turned:
                more = calc("*", more, -1)
            names = {"steep": "becomes steeper", "flat": "becomes flatter", "none": "stands upright" if self.turned else "lies flat"} | tilts  # fmt: skip
            turns = if_positive(flat, names["none"], if_positive(more, names["steep"], names["flat"]))
            goes = words("shifts ", if_positive(jump, "to the right" if self.turned else "up", "to the left" if self.turned else "down"))  # fmt: skip
            both = if_positive(jumps, words(goes, if_positive(tilt, words(" and ", turns), ", and its slope stays the same")), turns)  # fmt: skip
            moves = words("the line ", if_positive(self.moved, both, still), ".")
            why = {k: ":" + x.split(":", 1)[1] if ":" in x else "" for k, x in names.items()}  # "the bank answers less"
            upright = "stands upright" if self.turned else "lies flat"
            lies = words("lies ", if_positive(jump, "further to the right" if self.turned else "higher", "further to the left" if self.turned else "lower"))  # fmt: skip
            slope = if_positive(flat, words(upright, ", other than without the change", why["none"]), if_positive(more, words("is steeper than without the change", why["steep"]), words("is flatter than without the change", why["flat"])))  # fmt: skip
            lies = if_positive(jumps, words(lies, if_positive(tilt, words(" and ", slope), " than without the change, with the same slope")), slope)  # fmt: skip
            lies = if_positive(self.moved, words("the line ", lies, "."), there)
        else:
            tilt = -1
            moves = if_positive(self.moved, if_positive(jump, "the whole curve lies higher.", "the whole curve lies lower."), words("the curve ", still, "."))  # fmt: skip
            lies = if_positive(self.moved, if_positive(jump, "the whole curve lies higher than without the change.", "the whole curve lies lower than without the change."), there)  # fmt: skip
        if first is None:
            return moves
        begins = calc("-", first + 0.5, CLOCK)  # positive in the first year, in which the change comes
        if "year" not in self.trees["now"]:  # this line is the same in every year
            return if_positive(calc("most", begins, calc("*", self.moved, -1)), moves, words(lies, " It stays there while time passes."))  # fmt: skip
        last = {"$": "value", **self.trees["now"], "year": calc("-", CLOCK, 1)}
        since = calc("-", self.at("now", pivot), last | {"at": {**last.get("at", {}), self.free: pivot}})
        size = calc("size", since)
        self.moving = calc("-", size, self.small)
        goes = if_positive(since, "to the right" if self.turned else "up", "to the left" if self.turned else "down")
        self.lately = words(" Since last year, it ", if_positive(self.moving, words("shifted ", goes, " by ", points(calc("/", calc("round", calc("*", size, 100)), 100))), if_positive(calc("-", size, 1e-6), "hardly moved", "did not move")), ".")  # fmt: skip
        alike = calc("-", self.small, calc("size", calc("-", since, jump)))  # both comparisons say the same
        alike = calc("least", alike, calc("most", begins, calc("*", tilt, -1)))
        return if_positive(calc("most", alike, calc("-", 0.5, CLOCK)), moves, words(lies, self.lately))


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

    def old(self, *args, **more) -> int:
        return self._d.old(*args, panel=self._panel, **more)

    def old_name(self, *args, **more) -> None:
        self._d.old_name(*args, panel=self._panel, **more)

    def pair(self, *args, **more) -> Pair:
        return self._d.pair(self._panel, *args, at={"at": self._own}, **more)

    def was(self, *args, **more) -> None:
        self._d.was(self._panel, *args, **more)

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


LETTERS = {
    "past π": "inflation of last year", "v": "how strongly the gap pushes prices", "e": "price shock",
    "r": "normal loan rate", "m": "how strongly the bank reacts", "a": "a wish to buy more or less", "b": "how strongly people react to the loan rate",
}  # fmt: skip


def until_play(graph: Graph, n: int) -> dict[str, list[int]]:
    """In the guide, the lines over the years grow with Play. The dashed lines are there from the start.

    So the story does not tell its end too early. Here are the numbers of these lines, and of the names at their ends.
    """
    p, time = graph._picture, list(range(n + 1))
    lines = [i for i, t in enumerate(p.data) if t.get("x") == time and t.get("line", {}).get("dash") != "dash"]
    notes = [i for i, a in enumerate(p.layout.get("annotations", [])) if a.get("x") == n and a.get("xref", "x") != "x"]
    return {"lines": lines, "notes": notes}
