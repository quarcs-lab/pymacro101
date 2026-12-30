"""The live graph: one description of a picture, drawn in the browser with sliders and in Python for print.

A picture is a Plotly figure in which small recipes stand in the place of numbers. {"$": "value", "of": "y"} is the
income of now, and {"$": "value", "of": "y", "start": True} is the income of the start. `Scene.resolve` turns every
recipe into a number. web/live.js does the same in the browser after each move of a slider, so it needs no Python.
"""

from __future__ import annotations

import html
import json
import math
from dataclasses import dataclass, field
from importlib.resources import files

import numpy as np
import plotly.graph_objects as go

from pymacro101 import _equations as eq
from pymacro101._look import QUIET, look
from pymacro101._words import clean, near, show, the

PLOTLY = "4.4.0"
LIBRARY = [
    f"https://cdn.jsdelivr.net/npm/plotly.js-basic-dist-min@{PLOTLY}/plotly-basic.min.js",
    "sha384-NsjWoGUjeD8u7vUi64XRbTEcZOsKkhPVZaveQXAejKz6/ZdTWSq982f+A0icC3kr",
    f"https://cdn.plot.ly/plotly-basic-{PLOTLY}.min.js",
]
LEVELS = (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8)
NAN = float("nan")


# The recipes ---------------------------------------------------------------------------------


def calc(do: str, a: object, b: object = None) -> dict:
    """a do b, for numbers and for lists: "+", "-", "*", "/", or one word such as "max" for one list."""
    return {"$": "calc", "do": do, "a": a} | ({} if b is None else {"b": b})


def level(base: float, need: object) -> dict:
    """The end of an axis: it stays at `base`, and grows in steps when the picture needs more room."""
    return {"$": "level", "base": base, "for": need}


def words(*parts: object) -> dict:
    return {"$": "words", "parts": list(parts)}


def labels(of: object, before: str = "", after: str = "") -> dict:
    return {"$": "labels", "of": of, "before": before, "after": after}


def digits(of: object, places: int = 2) -> dict:
    """Numbers that stand beside each other get the same decimals: 1.40 beside 1.33."""
    return {"$": "digits", "of": of, "places": places}


def when(moved: list[str] | str, then: object, otherwise: object = "") -> dict:
    """`then` when one of the letters is not at its start, and `otherwise` when all of them are."""
    return {"$": "when", "moved": moved, "then": then, "else": otherwise}


def pick(by: object, of: object) -> dict:
    """One part of a list: the first for 0, the second for 1. Real data use it for a year or a country."""
    return {"$": "pick", "by": by, "from": of}


def if_positive(test: object, then: object, otherwise: object = "") -> dict:
    return {"$": "if", "test": test, "then": then, "else": otherwise}


NAME, START_NAME, CLOCK = {"$": "name"}, {"$": "name", "start": True}, {"$": "clock"}
THE_NAME = {"$": "name", "article": True}  # the United States


def was(otherwise: str) -> dict:
    """The name of the other economy when two of them stand in the graph, and "before" when one economy changed."""
    return {"$": "name", "start": True, "or": otherwise}


def fit(data: list[dict], layout: dict, legend: list[dict]) -> list[dict]:
    """The last step, when all numbers are filled in: a name stands only beside a line that is in the picture,
    and the key explains only the lines and points that are there."""
    for note in layout.get("annotations", []):
        if "of" in note:
            note["visible"] = data[note.pop("of")].get("visible") is not False
    return [one for one in legend if any(data[i].get("visible") is not False for i in one.get("traces", [])) or one.get("show")]  # fmt: skip


# The model behind the picture ------------------------------------------------------------------


def _value(tree: object, v: dict[str, float]) -> float:
    if isinstance(tree, (int, float)):
        return float(tree)
    if isinstance(tree, str):
        return v[tree]
    sign, a = tree[0], tree[1]
    if sign == "call":
        return float(eq.FUNCTIONS[a](*(_value(x, v) for x in tree[2])))
    x = _value(a, v)
    if sign == "neg":
        return -x
    y = _value(tree[2], v)
    if sign == "+":
        return x + y
    if sign == "-":
        return x - y
    if sign == "*":
        return x * y
    if sign == "/":
        return x / y
    if x < 0 and not float(y).is_integer():
        return NAN
    return x**y


def value(tree: object, v: dict[str, float]) -> float:
    try:
        return _value(tree, v)
    except (ZeroDivisionError, OverflowError, ValueError):
        return NAN


class Engine:
    """The equations in the order in which they are used."""

    def __init__(self, lines: list[eq.Line], numbers: dict[str, float], plan: dict | None = None):
        found, order = eq.solve(lines, numbers)
        self.steps, self.groups, known = [], [], set(numbers)
        for group in order:
            if len(group) == 1 and group[0].name and group[0].name not in known:
                self.steps.append({"set": group[0].name, "to": eq.plain(group[0].right)})
                self.groups.append(None)
                known.add(group[0].name)
                continue
            names = sorted(
                set().union(*({x.name} - {None} | eq.letters_in(x.left) | eq.letters_in(x.right) for x in group))
                - known
            )
            if names:
                self.steps.append(
                    {
                        "names": names,
                        "near": [found[n] for n in names],
                        "equal": [[eq.plain(x.left), eq.plain(x.right)] for x in group],
                    }
                )
                self.groups.append(group)
                known.update(names)
        self.moves, self.plan = {i: list(m) for i, m in eq.moves(lines).items()}, plan or {}
        self._memory: dict[tuple, dict[str, float]] = {}
        self._paths: dict[tuple, list[dict[str, float]]] = {}

    def run(self, numbers: dict[str, float]) -> dict[str, float]:
        key = tuple(numbers.items())
        if key not in self._memory:
            if len(self._memory) > 5000:
                self._memory.clear()
            v = dict(numbers)
            for step, group in zip(self.steps, self.groups):
                if group is None:
                    v[step["set"]] = value(step["to"], v)
                else:
                    answer = eq.newton(group, step["names"], v, np.array(step["near"]))
                    v.update(zip(step["names"], [NAN] * len(step["names"]) if answer is None else answer.tolist()))
            self._memory[key] = v
        return self._memory[key]

    def path(self, numbers: dict[str, float], years: int) -> list[dict[str, float]]:
        """All values of year 0, 1, 2, and so on. Year 0 is the economy before anything happens."""
        key = (*numbers.items(), years)
        if key in self._paths:
            return self._paths[key]
        if len(self._paths) > 60:
            self._paths.clear()
        now, found = dict(numbers), []

        def number(x: float | str) -> float:
            return numbers[x] if isinstance(x, str) else x  # a shock can last "length" years

        for t in range(years + 1):
            for letter, p in self.plan.items():
                if "letters" in p:  # one number for each year, such as the decisions of a game
                    now[letter] = numbers[p["letters"][t - 1]] if 1 <= t <= len(p["letters"]) else p["rest"]
                elif "years" in p:
                    now[letter] = p["years"].get(str(t), now[letter] if p["rest"] is None else p["rest"])  # a stock goes on from its new number
                else:
                    now[letter] = numbers[letter] if number(p["first"]) <= t <= number(p["last"]) else number(p["rest"])
            v = self.run(dict(now))
            found.append(v)
            for letter, (how, by) in self.moves.items():
                now[letter] = now[letter] + v[by] if how == "add" else v[by]
        self._paths[key] = found
        return found

    def data(self) -> dict:
        return {"steps": self.steps, "moves": self.moves, "plan": self.plan}


def _div(a: float, b: float) -> float:
    return a / b if b else NAN


TWO = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": _div,
    "side": lambda a, b: 1 if a >= b else -1,
    "most": max,
    "least": min,
    "above": lambda a, b: int(a > b * (1 + 1e-9)),
}


def _walk(a: list[float]) -> list[float]:
    return np.cumsum(a).tolist()


# Where a formula divides by zero, a curve has no end, and there it has no highest point. But one processor finds
# exactly 0, and another one finds 0.00000000000001, and so a number with 17 digits. The axis must not follow it.
NO_END = 1e15


def _ends(a: list[float]) -> list[float]:
    return [x for x in a if abs(x) < NO_END]


ONE = {
    "max": lambda a: max(_ends(a), default=-math.inf),
    "min": lambda a: min(_ends(a), default=math.inf),
    "sum": sum,
    "last": lambda a: a[-1],
    "walk": _walk,
    "round": lambda a: near(a),  # 18.65 × 10 can have dust: 186.49999999999997
    "log2": lambda a: math.log2(a),
    "size": abs,
    "root": lambda a: math.sqrt(a) if a > 0 else 0.0,
}


@dataclass
class State:
    """Where the sliders stand, and where they started."""

    now: dict[str, float]
    start: dict[str, float]
    name: str
    start_name: str
    named: bool = False  # True when two different economies stand in the graph
    year: int | None = None
    tables: dict[str, list] = field(default_factory=dict)  # real data, which several recipes use

    def data(self) -> dict:
        return {
            "now": self.now,
            "start": self.start,
            "name": self.name,
            "the": the(self.name),
            "startName": self.start_name,
            "startThe": the(self.start_name),
            "named": self.named,
            "year": self.year,
            "tables": self.tables,
        }


class Scene:
    """Turns recipes into numbers for one position of the sliders."""

    def __init__(self, engine: Engine, before: Engine | None, state: State):
        self.engine, self.before, self.state = engine, before or engine, state  # `before` has other equations
        self.also: list[Scene] = []  # the other steps of one change: an axis has room for all of them
        self.sizes: dict[int, float] | None = None  # and so it has the same size in all of them
        self.found: dict[int, object] | None = None

    def moved(self, which: list[str] | str) -> list[str]:
        now, start = self.state.now, self.state.start
        which = list(now) if which == "any" else which
        return [
            i
            for i in which
            if (i == "equation" or i in now)  # a student can leave out a line, and then its slider is not there
            and (
                self.before is not self.engine
                if i == "equation"
                else abs(now[i] - start[i]) > 1e-9 * max(1e-9, abs(start[i]))
            )
        ]

    def _numbers(self, r: dict) -> dict[str, float]:
        if r.get("start") is True:
            return dict(self.state.start)
        return self.state.now | {i: self.state.start[i] for i in r.get("start", ()) if i in self.state.start}

    def _engine(self, r: dict) -> Engine:
        old = r.get("start", ())
        return self.before if old is True or "equation" in old else self.engine

    def _lookup(self, r: dict, more: dict[str, object] | None = None) -> dict[str, float]:
        numbers, free = self._numbers(r), {}
        for i, x in {**r.get("at", {}), **(more or {})}.items():
            (numbers if i in numbers else free)[i] = self.resolve(x)
        if "year" in r:
            t = max(0, round(self.resolve(r["year"])))
            found = self._engine(r).path(numbers, t)[t]
        else:
            found = self._engine(r).run(numbers)
        return found | free if free else found

    def resolve(self, r: object):
        if isinstance(r, (list, tuple)):
            return [self.resolve(x) for x in r]
        if not isinstance(r, dict):
            return r
        if "$" not in r:
            return {k: self.resolve(x) for k, x in r.items()}
        if self.found is None:
            return getattr(self, "_" + r["$"])(r)
        if id(r) not in self.found:  # in the steps each recipe is worked out once for each scene
            x = getattr(self, "_" + r["$"])(r)
            if isinstance(x, dict) or (isinstance(x, list) and x and isinstance(x[0], (dict, list))):
                return x
            self.found[id(r)] = x
        return self.found[id(r)]

    def _value(self, r):
        return clean(value(r["of"], self._lookup(r)))

    def _spot(self, r):
        """A place on a line for its name: where the line would leave the picture, the place moves along the line."""

        def height(x: float) -> float:
            return self._value({**r["line"], "at": {r["x"]: x}})

        (low, high), (least, most), place = self.resolve(r["ends"]), self.resolve(r["inside"]), self.resolve(r["place"])
        climb, y = (height(high) - height(low)) / (high - low), height(place)
        if abs(climb) > 1e-6:
            place += (min(most, max(least, y)) - y) / climb
        return height(place) if r["part"] else clean(place)

    def _sweep(self, r):
        xs = r.get("in")
        if xs is None:
            a, b, n = self.resolve(r["from"]), self.resolve(r["to"]), r["n"]
            bend = a >= 0 and b >= 0 and not r.get("even")  # more points near zero, where a curve can be steep
            xs = np.linspace(np.cbrt(a), np.cbrt(b), n + 1) ** 3 if bend else np.linspace(a, b, n + 1)
            xs[0], xs[-1] = a, b  # exactly, on every processor
        return [clean(value(r["of"], self._lookup(r, {r["x"]: float(x)}))) for x in xs]

    def _years(self, r):
        every = self._engine(r).path(self._numbers(r), round(self.resolve(r["n"])))
        return [clean(value(r["of"], v)) for v in every[r.get("first", 0) :]]

    def _clock(self, r):
        return self.state.year

    def _table(self, r):
        return self.state.tables[r["of"]]

    def _pick(self, r):
        of = self.resolve(r["from"]) if isinstance(r["from"], dict) else r["from"]
        return self.resolve(of[round(self.resolve(r["by"]))])

    def _calc(self, r):
        a, do = self.resolve(r["a"]), r["do"]
        if "b" not in r:
            if do in ("max", "min") and not isinstance(a, list):
                return a
            return (
                [ONE[do](x) for x in a]
                if isinstance(a, list) and do in ("round", "log2", "size", "root")
                else ONE[do](a)
            )
        b = self.resolve(r["b"])
        if do == "where":  # the place in b where the list a has its highest value
            return b[a.index(ONE["max"](a))]
        f = TWO[do]
        if isinstance(a, list):
            return [f(x, (b[i] if i < len(b) else NAN) if isinstance(b, list) else b) for i, x in enumerate(a)]
        return [f(a, y) for y in b] if isinstance(b, list) else f(a, b)

    def _level(self, r):
        if self.sizes is None:
            return self._size(r)
        if id(r) not in self.sizes:
            self.sizes[id(r)] = self._size(r)
        return self.sizes[id(r)]

    def _size(self, r):
        need, ten = max(one.resolve(r["for"]) for one in self.also or [self]), 1
        while ten < 1e12:
            for f in LEVELS:
                if r["base"] * f * ten >= need:
                    return r["base"] * f * ten
            ten *= 10
        return r["base"]

    def _words(self, r):
        return "".join(p if isinstance(p, str) else said(self.resolve(p)) for p in r["parts"])

    def _labels(self, r):
        return [r["before"] + said(x) + r["after"] for x in self.resolve(r["of"])]

    def _digits(self, r):
        found = self.resolve(r["of"])
        return [show(x, r["places"]) for x in found] if isinstance(found, list) else show(found, r["places"])

    def _when(self, r):
        return self.resolve(r["then"] if self.moved(r["moved"]) else r["else"])

    def _if(self, r):
        return self.resolve(r["then"] if self.resolve(r["test"]) > 0 else r["else"])

    def _name(self, r):
        if "or" in r and not self.state.named:
            return r["or"]
        name = self.state.start_name if r.get("start") else self.state.name
        return the(name) if r.get("article") else name

    def _goes(self, a: float, b: float, many: bool = False) -> str:
        """rises from 2 to 4, falls from 2 to 1, or stays at 2. Many things rise, fall, or stay."""
        s = "" if many else "s"
        if abs(b - a) < 0.0005 * max(1, abs(a)):
            if said(a) != said(b):  # a very small mark is left, so tell both numbers
                return f"hardly change{s} ({said(b)}, not {said(a)})"
            return f"stay{s} at {said(b)}"
        if self.state.named:
            return f"{'are' if many else 'is'} {said(b)} instead of {said(a)}"
        return f"{'rise' if b > a else 'fall'}{s} from {said(a)} to {said(b)}"

    def story(self, s: dict) -> str:
        """The sentence under the title: what changed, and what it brings."""

        def join(a: list[str]) -> str:
            return " and ".join(a) if len(a) < 3 else ", ".join(a[:-1]) + ", and " + a[-1]

        now, start = self.state.now, self.state.start
        changed = self.moved([i["letter"] for i in s["inputs"]])
        told = [first] if s["first"] and (first := self.resolve(s["first"])) else []
        if not changed:
            return " ".join(told + ([self.resolve(s["still"])] if s["still"] else []))
        inputs = [i for i in s["inputs"] if i["letter"] in changed]
        outcomes = [
            {
                "words": o["words"],
                "plain": o["plain"],
                "many": o.get("many", False),
                "now": self.resolve(o["now"]),
                "start": self.resolve(o["start"]),
            }
            for o in s["outcomes"]
        ]
        tell = [self.resolve(t) for t in s.get("tell", [])]
        if any(not math.isfinite(o["now"]) for o in outcomes) or any("?" in t for t in tell):
            return " ".join([*told, "The model has no answer for these numbers. Move a slider back."])
        new = [s["new"]] if s.get("new") else []  # the sentence compares with the old equation, so this is a cause too
        both = [(start[i["letter"]], now[i["letter"]]) for i in inputs] + [(o["start"], o["now"]) for o in outcomes]
        if outcomes and not tell and s["speak"] == "times" and all(a > 0 and b > 0 for a, b in both):
            gives = join(new + [times(start[i["letter"]], now[i["letter"]], i["words"]) for i in inputs])
            brings = join([times(o["start"], o["now"], o["words"]) for o in outcomes])
            than = f" of {the(self.state.start_name)}" if self.state.named else ""
            told.append(f"With {gives}, {the(self.state.name)} has {brings}{than}{s.get('late', '')}.")
        elif outcomes or tell:
            gives = join(
                new
                + [
                    i["said"][int(now[i["letter"]])]
                    if "said" in i
                    else f"{i['letter']} = {said(now[i['letter']])} instead of {said(start[i['letter']])}"
                    for i in inputs
                ]
            )
            brings = join(tell or [f"{o['plain']} {self._goes(o['start'], o['now'], o['many'])}" for o in outcomes])
            told.append(f"With {gives}, {brings}.")
        told += [self.resolve(n["text"]) for n in s["notes"] if self.moved(n["moved"])]
        return " ".join(t for t in told if t)


def said(x: object) -> str:
    """A number inside a sentence, with a real minus sign."""
    if isinstance(x, str):
        return x
    if x is None or not math.isfinite(x):
        return "?"
    words = show(x)
    return "−" + words[1:] if words.startswith("-") else words


def times(a: float, b: float, what: str) -> str:
    """twice the income, half the income, 3.4 times the income, 23 percent of the income, or the same income"""
    r = b / a
    if abs(r - 1) < 0.0005:
        return f"the same {what}"
    if abs(r - 0.5) < 0.00025:
        return f"half the {what}"
    if 0.995 <= r < 1.005:  # with two decimals, this would be "1 times the income"
        return f"almost the same {what}"
    if r < 0.995:
        part = 100 * r
        return f"{show(near(part) if part >= 1 else part)} percent of the {what}"
    return f"{'twice' if abs(r - 2) < 0.001 else show(r) + ' times'} the {what}"


# The graph that a student sees -------------------------------------------------------------------


@dataclass
class Picture:
    """Everything that one graph needs, before any number is filled in."""

    title: object
    data: list[dict]
    layout: dict
    story: dict
    sliders: list[dict] = field(default_factory=list)
    equations: list[str] = field(default_factory=list)
    subtitle: str = ""
    places: dict | None = None
    clock: dict | None = None
    height: int = 380
    source: str = ""
    game: dict | None = None  # one decision for each year
    ratio: str = ""  # "offer" shows a switch for a ratio scale, and "on" also starts with it
    guide: dict | None = None  # the story of four pictures: a question first, and then one picture after the other
    guided: bool = False  # True when the graph opens with this story
    legend: list[dict] = field(default_factory=list)  # every kind of line and point in four pictures
    moves: list[dict] = field(default_factory=list)  # what each line did: it moved, it turned, or it stayed
    cards: list[dict] = field(default_factory=list)  # the equations of four pictures, one card for each picture
    chain: list[dict] = field(default_factory=list)  # one number for each of four pictures: each result enters the next picture
    steps: dict | None = None  # one change told slowly: a line shifts, and the economy moves along the other one
    stepped: bool = False  # True when the graph opens with these steps


class Graph:
    """An interactive graph with sliders. A notebook shows it when it stands on the last line of a cell.

    .show() opens it in a browser, and pm.save(graph, "page.html") keeps it as a web page.
    .figure is the same graph as a normal Plotly figure without sliders.
    """

    def __init__(self, engine: Engine, before: Engine | None, state: State, picture: Picture):
        self._engine, self._before, self._state, self._picture = engine, before, state, picture

    @property
    def _scene(self) -> Scene:
        return Scene(self._engine, self._before, self._state)

    @property
    def title(self) -> str:
        return self._scene.resolve(self._picture.title)

    @property
    def text(self) -> str:
        """The sentence that stands under the title."""
        return self._scene.story(self._picture.story)

    @property
    def steps(self) -> list[dict]:
        """The change in small steps, as text: the name of each step and its explanation. Without a change, it is only the start."""
        found = self._walk()
        return [{"name": one["name"], "text": one["text"]} for one in found]

    @property
    def has_steps(self) -> bool:
        """Can this graph tell a change step by step? Two economies in one graph, or two different equations, have no steps."""
        return self._picture.steps is not None and self._before is None and not self._state.named

    def _walk(self) -> list[dict]:
        """The steps that are true for the numbers of now. Each one has the scene in which its picture is drawn."""
        s, here = self._picture.steps, self._scene
        if s is None or here.resolve(s["able"]) <= 0:
            return []
        changed = here.moved("any")
        known = {i for r in s["rounds"] for i in r["letters"]} | set(s["quiet"])
        if set(changed) - known or self._before is not None or self._state.named:
            return []
        now, poses = self._state.now, []
        start = self._state.start | {i: now[i] for i in s["quiet"] if i in now}
        before = dict(start)
        active = [r for r in s["rounds"] if any(i in changed for i in r["letters"])]
        for r in active:
            after = before | {i: now[i] for i in r["letters"] if i in now}
            poses.append((r, after, dict(start) if s["since"] else before))
            before = after
        if active and s["rounds"][-1].get("whole"):
            poses.append((s["rounds"][-1], before, dict(start)))

        def scene(numbers: dict, old: dict) -> Scene:
            year = here.state.year if s["year"] is None else s["year"]
            return Scene(self._engine, self._before, State(**{**here.state.__dict__, "now": numbers, "start": old, "year": year}))

        made = [(r, scene(after, old), scene(old, old)) for r, after, old in poses]
        calm = scene(dict(start), dict(start))
        every = [calm, *(x for _, a, b in made for x in (a, b))]
        sizes: dict[int, float] = {}
        for one in every:
            one.also, one.sizes, one.found = every, sizes, {}
        found = [{"step": s["first"], "scene": calm, "old": calm, "name": calm.resolve(s["first"]["name"]), "text": calm.resolve(s["first"]["text"])}]
        for n, (r, new, old) in enumerate(made):
            years = {None: new}  # a dynamic model goes on after the first year: the same numbers, seen some years later
            for step in r["steps"]:
                t = step.get("year")
                if t not in years:
                    years[t] = later = Scene(self._engine, self._before, State(**{**new.state.__dict__, "year": t}))
                    later.also, later.sizes, later.found = every, sizes, {}
                at = years[t]
                if "if" in step and not at.resolve(step["if"]) > 0:
                    continue
                last = n == len(active) - 1
                more = [step.get("again", "") if n else "", step["text"], step.get("last", "") if last else step.get("more", "")]
                text = " ".join(" ".join(at.resolve(i) for i in more).split())
                found.append({"step": step, "scene": at, "old": old, "name": at.resolve(step["name"]), "text": text})
        return found

    def _step_picture(self, one: dict) -> tuple[list[dict], dict, list[dict]]:
        """The lines and the layout of one step. The browser draws the same."""
        p, step, new, old = self._picture, one["step"], one["scene"], one["old"]
        data = [{**(old if i in step["old"] else new).resolve(t), **({"visible": False} if i in step["hide"] else {})} for i, t in enumerate(p.data)]
        layout = new.resolve({k: v for k, v in p.layout.items() if k != "annotations"})
        notes = [(old if i in step["old_notes"] else new).resolve(a) for i, a in enumerate(p.layout.get("annotations", [])) if i not in step["hide_notes"]]
        layout["annotations"] = notes + new.resolve(step["notes"])
        for name, shape in p.layout.items():
            if name[1:5] == "axis" and "range" in shape:
                ends = [x.resolve(shape["range"]) for x in new.also]
                layout[name]["range"] = [min(e[0] for e in ends), max(e[1] for e in ends)]
        data += new.resolve(step["add"])
        return data, layout, fit(data, layout, new.resolve(p.legend))

    @property
    def figure(self) -> go.Figure:
        scene, p = self._scene, self._picture
        layout = scene.resolve(p.layout)
        if p.ratio == "on":
            layout["yaxis"] |= {"type": "log", "range": None, "autorange": True}
            for note in layout["annotations"]:
                if note.get("yref") == "y":
                    note["y"] = math.log10(note["y"]) if note["y"] > 0 else -3
        data = scene.resolve(p.data)
        legend = fit(data, layout, scene.resolve(p.legend))
        fig = go.Figure(data=data, layout=layout)
        if p.source:
            fig.add_annotation(
                text=p.source, xref="paper", yref="paper", x=0, y=0, yshift=-62, xanchor="left", yanchor="top",
                showarrow=False, font=dict(size=11, color=QUIET),
            )  # fmt: skip
            fig.update_layout(margin_b=82)
        four = "xaxis3" in layout  # four panels keep the names that stand above them
        row, left, top = 0, 0, 62 if four else layout["margin"]["t"] + 2
        for one in legend:  # a page writes this row itself, with real lines
            wide = 24 + 6.4 * len(one["text"])
            if left and left + wide > 640:
                row, left = row + 1, 0
            sign = {"now": "— ●", "past": "- - ○", "shift": "→", "along": "→", "line": "—", "dash": "- -", "dots": "···", "bar": "▮", "point": "●", "ring": "○", "frame": "▯", "square": "■"}[one["mark"]]
            fig.add_annotation(
                name="key", text=f"{sign} {one['text']}", xref="paper", yref="paper", x=0, y=1, xshift=left - 22,
                yshift=top + (-17 if four else 17) * row, xanchor="left", yanchor="bottom", showarrow=False,
                font=dict(color=one["color"], size=12),
            )  # fmt: skip
            left += wide
        more = 72 if four else max(0, top + 17 * row + 20 - 26) if legend else 0
        fig.update_layout(
            width=720,
            height=p.height + 80 + (40 if four else more),
            margin_t=90 + more,
            title=dict(text=self.title, subtitle=dict(text=p.subtitle, font=dict(size=14)), x=0, xref="paper", y=0.95),
        )
        return fig

    def page(self) -> str:
        """The graph as one web page."""
        p = self._picture
        page = {
            "library": LIBRARY,
            "model": self._engine.data(),
            "before": self._before.data() if self._before else None,
            "state": self._state.data(),
            "title": p.title,
            "data": p.data,
            "layout": p.layout,
            "story": p.story,
            "sliders": p.sliders,
            "equations": p.equations,
            "places": p.places,
            "clock": p.clock,
            "game": p.game,
            "height": p.height,
            "source": p.source,
            "ratio": p.ratio,
            "guide": p.guide if p.guided else None,
            "steps": p.steps and self.has_steps and {"open": p.stepped} | _shared(p.steps),
            "cards": p.cards,
            "legend": p.legend,
            "moves": p.moves,
            "chain": p.chain,
        }
        web = files("pymacro101") / "web"
        text = json.dumps(_whole(page), ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
        parts = {
            "@TITLE@": html.escape(self.title),
            "@PAGE@": text,
            "@SCRIPT@": (web / "live.js").read_text(encoding="utf-8"),
        }
        head, _, rest = (web / "page.html").read_text(encoding="utf-8").partition("@TITLE@")
        middle, _, rest = rest.partition("@PAGE@")
        between, _, end = rest.partition("@SCRIPT@")
        return "".join([head, parts["@TITLE@"], middle, parts["@PAGE@"], between, parts["@SCRIPT@"], end])

    def _repr_html_(self) -> str:
        p = self._picture
        rows = len(p.sliders) + bool(p.places) + bool(p.clock) + bool(p.game)
        height = p.height + 175 + 36 * rows + 26 * len(p.equations) + 330 * bool(p.cards) + 24 * bool(p.legend) + 60 * bool(p.moves) + 44 * bool(p.steps)
        return (
            f'<iframe srcdoc="{html.escape(self.page())}" title="{html.escape(self.title)}" '
            f'style="width:100%;max-width:820px;height:{height}px;border:0;border-radius:8px;background:#fff"></iframe>'
        )

    def show(self) -> None:
        """Show the graph now, also in the middle of a cell or in a program."""
        try:
            from IPython import get_ipython
            from IPython.display import display

            if get_ipython() is not None and hasattr(get_ipython(), "kernel"):
                display(self)
                return
        except ImportError:
            pass
        import tempfile
        import webbrowser

        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as file:
            file.write(self.page())
        webbrowser.open("file://" + file.name)

    def __repr__(self) -> str:
        return f"{self.title}\n{self.text}\n(A graph with sliders. Run it in a notebook, or add .show())"


def _shared(x: object) -> dict:
    """The steps of a graph name the same lines and numbers many times. The page writes each part once.

    ``parts`` are in order: a part needs only parts before it. ``{"$": "=", "n": 3}`` stands for part 3.
    """
    ids: dict[object, int] = {}  # a part, told by its own numbers and the numbers of what is in it
    nodes: list[tuple[object, int]] = []  # the part with numbers in place of its parts, and its length as text
    uses: list[int] = []
    known: dict[int, int] = {}  # the same object of Python is read once

    def read(y: object) -> object:
        if not isinstance(y, (dict, list, tuple, np.ndarray)):
            return y
        if id(y) in known:
            uses[known[id(y)]] += 1
            return _Part(known[id(y)])
        if isinstance(y, dict):
            made: object = {str(k): read(v) for k, v in y.items()}
            key: object = ("{", *((k, type(v), v) for k, v in made.items()))
            size = sum(len(k) + 4 + _long(v, nodes) for k, v in made.items())
        else:
            made = [read(v) for v in y]
            key = ("[", *((type(v), v) for v in made))
            size = sum(2 + _long(v, nodes) for v in made)
        n = ids.setdefault(key, len(nodes))
        if n == len(nodes):
            nodes.append((made, size + 2))
            uses.append(0)
        uses[n] += 1
        known[id(y)] = n
        return _Part(n)

    top, parts, places = read(x), [], {}

    def write(y: object) -> object:
        if isinstance(y, _Part):
            made, size = nodes[y]
            if uses[y] < 2 or size < 40:
                return write(made)
            if y not in places:
                whole = write(made)
                places[y] = len(parts)
                parts.append(whole)
            return {"$": "=", "n": places[y]}
        if isinstance(y, dict):
            return {k: write(v) for k, v in y.items()}
        return [write(v) for v in y] if isinstance(y, list) else y

    return {"of": write(top), "parts": parts}


class _Part(int):
    """The number of a part in ``_shared``."""


def _long(x: object, nodes: list) -> int:
    return nodes[x][1] if isinstance(x, _Part) else len(str(x)) + 2


def _whole(x: object) -> object:
    """Numbers of numpy become plain numbers, and a missing number becomes null."""
    if isinstance(x, dict):
        return {str(k): _whole(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)):
        return [_whole(v) for v in x]
    if isinstance(x, np.generic):
        x = x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


__all__ = ["CLOCK", "NAME", "START_NAME", "Engine", "Graph", "Picture", "Scene", "State", "look"]
