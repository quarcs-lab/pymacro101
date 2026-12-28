"""One story in four linked graphs: two poor islands, and two gifts.

The story has one discovery. The strip under the title shows one number for each graph, because the result of one graph
enters the next one. The guide asks for a prediction first, and at the end it answers this prediction.
Green shows what changed: a letter, or a line that shifts. Orange shows the year: the points and a movement along a line.
"""

from __future__ import annotations

from pymacro101._draw import Drawing, until_play
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, pick, when, words
from pymacro101._look import ALONG, BLUE, GRAY, INK, PALE, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import tenth
from pymacro101._words import typed

ALWAYS = 1000
NOW = {"year": CLOCK}
CLEAR = "rgba(0,0,0,0)"


def _write(numbers: dict[str, float], rows: list[str]) -> str:
    return "\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows])


def _taught(m: Model, call: str) -> None:
    """The story has equations of its own. They are the equations of the model, so it cannot show other ones."""
    if not m._as_taught():
        raise ValueError(f"This graph tells its story with the usual equations of {call}, and your model has other ones. Try {call}, or another graph.")  # fmt: skip


def _veiled(graph: Graph, n: int) -> Graph:
    """The guide does not tell its end before Play."""
    if graph._picture.guide:
        graph._picture.guide["later"] = until_play(graph, n)
    return graph


def _signed(x: object, text=tenth) -> dict:
    """+2 or −4, and 0 without a sign."""
    return words(if_positive(calc("-", text(x), 1e-9), "+", ""), text(x))


def _years(d: Drawing, panels: dict[str, object], n: int, step: int) -> None:
    for panel, ends in panels.items():
        d.layout["xaxis" + panel] = axis("year", range=[-0.04 * n, 1.04 * n], dtick=step, zeroline=False)
        d.layout["yaxis" + panel] = axis("", range=ends, nticks=6)


def _room(base: float, middle: object, *values: object, more: float = 1.2, floor: float | None = None) -> list:
    """The ends of an axis around a middle, with room for all values. It grows in steps."""
    up = calc("-", calc("most", 0, _top(values)), middle) if middle else _top(values)
    down = calc("-", middle, _low(values))
    low = calc("-", middle, level(base, calc("*", down, more))) if floor is None else floor
    return [low, calc("+", middle, level(base, calc("*", up, more)))]


def _top(values) -> dict:
    made = calc("max", values[0])
    for v in values[1:]:
        made = calc("most", made, calc("max", v))
    return made


def _low(values) -> dict:
    made = calc("min", values[0])
    for v in values[1:]:
        made = calc("least", made, calc("min", v))
    return made


# Two gifts ----------------------------------------------------------------------------------------


class Gifts(Model):
    """Two poor islands. One gets tools, and the other one gets ideas."""

    speak = "level"
    positive = ("boats", "ideas", "s", "d")
    parts = ("s", "d")
    limits = {"boats": (1, 30, "It is a gift, so the island does not have fewer tools."), "ideas": (1, 5, "It is a gift, so people do not know less.")}  # fmt: skip
    meaning = {
        "boats": "times as many tools, the first gift",
        "ideas": "times the productivity, the second gift",
        "s": "saving rate",
        "d": "depreciation rate",
    }
    reach = {"boats": (1.0, 16.0), "ideas": (1.0, 3.0), "s": (0.05, 0.9), "d": (0.02, 0.3)}


def gifts_graph(m: Model) -> Graph:
    """The same income on the first day, from more tools or from better ideas, and the years after it."""
    m._need("gifts", "A", "s", "d", "k")
    _taught(m, "pm.saving()")
    first, n = m._before or m, 40
    A, k = typed(m["A"]), typed(m["k"])
    rows = [
        f"k one = {k} boats", f"k two = {k} own",
        f"y one = {A} (k one)^(1/3)", f"y two = {A} ideas (k two)^(1/3)",
        "new one = s y one", "worn one = d k one", "new two = s y two", "worn two = d k two",
        f"Δboats = (new one − worn one) / {k}", f"Δown = (new two − worn two) / {k}",
        "use one = (1 − s) y one", "use two = (1 − s) y two",
    ]  # fmt: skip
    now = {"boats": 8, "ideas": 2, "s": m["s"], "d": m["d"], "own": 1}
    calm = {"boats": 1, "ideas": 1, "s": first["s"], "d": first["d"], "own": 1}
    d = Drawing(Gifts(_write(now, rows), m.place), before=Gifts(_write(calm, rows), m.place), year=0)
    d.timed = True
    years = list(range(n + 1))
    two = (("one", "boats", INK), ("two", "ideas", BLUE))
    k_, y_, use = ({i: d.now(f"{x} {i}", **NOW) for i, *_ in two} for x in ("k", "y", "use"))
    new, worn = ({i: d.now(f"{x} {i}", **NOW) for i, *_ in two} for x in ("new", "worn"))
    more = {i: calc("-", new[i], worn[i]) for i, *_ in two}
    none = {i: d.start(f"{i} one", **NOW) for i in ("k", "y", "use")}  # the island without a gift

    # 1. income for each number of tools: boats move the island along the curve, ideas shift the curve
    wide = level(72, calc("*", calc("most", k_["one"], k_["two"]), 1.12))
    high = level(10, calc("*", calc("most", y_["one"], y_["two"]), 1.15))
    d.line(*(d.sweep("k", 0, wide, i, 80) for i in ("k", f"{A} k^(1/3)")), INK, "old ideas<br>k = %{x:.3~g}<br>income = %{y:.3~g}", width=2.4)  # fmt: skip
    d.line(*(d.sweep("k", 0, wide, i, 80) for i in ("k", f"{A} ideas k^(1/3)")), BLUE, "new ideas<br>k = %{x:.3~g}<br>income = %{y:.3~g}", width=2.4)  # fmt: skip
    d.arrow([none["k"]] * 2, [none["y"], d.now(f"{A} ideas k^(1/3)", at={"k": none["k"]})], SHIFT, 1)
    d.data[-1] |= {"key": "shift", "line": {"color": SHIFT, "width": 3}}
    d.data[-1]["marker"] |= {"size": [0, 14], "standoff": [0, 7]}
    for i, by in (("one", ""), ("two", " ideas")):
        d.arrow(*(d.sweep("k", none["k"], k_[i], x, 12, even=True) for x in ("k", f"{A}{by} k^(1/3)")), ALONG, 12)
        d.data[-1] |= {"key": "along", "line": {"color": ALONG, "width": 3}}
        d.data[-1]["marker"] |= {"size": [0] * 12 + [14], "standoff": [0] * 12 + [6]}
    d.dot(none["k"], none["y"], color=ALONG, hollow=True, hover="without a gift")
    d.data[-1]["marker"] |= {"size": 9, "line": {"color": ALONG, "width": 2}}
    for i, name, color in two:
        d.dot(k_[i], y_[i], color=ALONG, hover=words(f"<b>{name}, year ", CLOCK, "</b><br>tools = ", tenth(k_[i]), "<br>income = ", tenth(y_[i])))  # fmt: skip
        up = i == "two"
        d.note(k_[i], y_[i], f"<b>{name}</b>", color, xanchor="left" if up else "right", yanchor="bottom" if up else "top", xshift=6 if up else 4, yshift=5 if up else -8)  # fmt: skip

    # 2. new and worn tools of the year
    tall = level(7, calc("*", calc("most", calc("most", *new.values()), calc("most", *worn.values())), 1.22))
    for place, (i, name, color) in enumerate(two):
        for side, height, paint, said in ((-0.22, new[i], color, "new"), (0.22, worn[i], GRAY, "worn")):
            d.data.append({
                "type": "bar", "x": [place + side], "y": [height], "xaxis": "x2", "yaxis": "y2", "width": 0.4, "marker": {"color": paint},
                "hovertemplate": f"{name}: {said} tools of the year<br>%{{y:.2~f}}<extra></extra>",
            })  # fmt: skip
            d.note(place + side, height, words(f"{said}<br>", tenth(height)), paint if paint != GRAY else QUIET, "2", yanchor="bottom", yshift=2, font={"size": 12, "color": paint if paint != GRAY else QUIET})  # fmt: skip

    # 3 and 4. the years
    paths = {"3": ("k", "tools"), "4": ("use", "people can consume")}
    ends = {}
    for panel, (x, said) in paths.items():
        lines, calm_ = {i: d.years(n, f"{x} {i}") for i, *_ in two}, d.years(n, f"{x} one", start=True)
        ends[panel] = [0, level(72 if panel == "3" else 10, calc("*", _top([*lines.values(), calm_]), 1.12))]
        d.line(years, calm_, PALE[INK], f"without a gift<br>year %{{x}}<br>{said}: %{{y:.1f}}", panel, dash="dash", width=2)
        apart = calc("-", calc("max", calc("size", calc("-", lines["one"], calm_))), 1e-6)
        d.data[-1] |= {"key": "dash", "visible": if_positive(apart, True, False)}  # not behind the line of the boats
        d.line([CLOCK, CLOCK], [0, calc("most", *({"k": k_, "use": use}[x].values()))], ALONG, "", panel, width=1.5, dash="dot")  # fmt: skip
        d.dot(CLOCK, none[x], color=ALONG, panel=panel, hollow=True, hover="the same year without a gift")
        d.data[-1]["marker"] |= {"size": 9, "line": {"color": ALONG, "width": 2}}
        for i, name, color in two:
            d.line(years, lines[i], color, f"{name}<br>year %{{x}}<br>{said}: %{{y:.1f}}", panel, width=2.4)
            d.dot(CLOCK, {"k": k_, "use": use}[x][i], color=ALONG, panel=panel, hover=words(f"<b>{name}, year ", CLOCK, "</b><br>", f"{said}: ", tenth({"k": k_, "use": use}[x][i])))  # fmt: skip
            last, other = calc("last", lines[i]), calc("last", lines["two" if i == "one" else "one"])
            over = calc("-", calc("size", calc("-", last, other)), calc("*", ends[panel][1], if_positive(calc("-", last, other), -1, 0.14)))
            d.note(n, last, f"<b>{name}</b>", color, panel, xanchor="right", yanchor=if_positive(over, "bottom", "top"), yshift=if_positive(over, 4, -4))  # fmt: skip

    d.layout["xaxis"] = axis("tools per person, k", range=[0, wide], nticks=6)
    d.layout["yaxis"] = axis("", range=[0, high], nticks=6)
    d.layout["xaxis2"] = axis("", range=[-0.55, 1.55], tickvals=[0, 1], ticktext=["boats", "ideas"], showgrid=False, zeroline=False)
    d.layout["yaxis2"] = axis("", range=[0, tall], nticks=6)
    d.layout["barmode"] = "overlay"
    _years(d, ends, n, 10)
    d.four_panels(
        [("Income", "per person, in this year"), ("New and worn tools", "per person, in this year"), ("Tools", "per person, over the years"), ("Consumption", "per person, over the years")],
        [
            ("line", "island with the boats", INK), ("line", "island with the ideas", BLUE), ("past", "without a gift", QUIET),
            ("shift", "line shift", SHIFT), ("along", "movement along a line", ALONG), ("bar", "tools that wear out", GRAY, True, 2),
        ],
    )  # fmt: skip
    for n_, name, one, text in ((1, "Income", y_, tenth), (2, "New − worn", more, lambda x: _signed(x)), (3, "Tools", k_, tenth), (4, "Consume", use, tenth)):  # fmt: skip
        d.link(n_, name, None, own=[{"name": name_, "color": color, "now": words(text(one[i]))} for i, name_, color in two])

    last = {i: d.now(f"use {i}", year=n) for i, *_ in two}
    told = words("Year ", CLOCK, ": people can consume ", tenth(use["one"]), " on the island with the boats, and ", tenth(use["two"]), " on the island with the ideas. Without a gift", when(["s", "d"], " and with the old s and d", ""), ", it would be ", tenth(none["use"]), ".")  # fmt: skip
    ask = if_positive(calc("-", 0.5, CLOCK), " Press Play: which gift is still there after 40 years?", "")
    letters = ["s", "boats", "ideas", "d"]
    graph = d.finish(
        words("Two gifts, four views of ", d.place()),
        d.story([], letters, "", [], words(told, ask)),
        d.sliders(letters),
        [],
        "the same year of two islands in every graph",
        clock={"last": n, "unit": "year", "pace": 280},
        height=600,
    )

    def of(i: str, **more_) -> dict:
        return {"A": d.now("k / k × " + A + (" ideas" if i == "two" else ""), at={"k": 1}), "k": k_[i], "y": y_[i], **more_}

    def both(name: str, right: str, own, small: bool = False) -> list[list[dict]]:
        return [d.row(name, right, who=f"island with the {word}", point=True, small=small, of=of(i, **own(i)), by={"A": "ideas"} if i == "two" else {}) for i, word, _ in two]  # fmt: skip

    after = {i: pick(calc("+", CLOCK, 1), d.years(n + 1, f"k {i}")) for i, *_ in two}
    graph._picture.cards = [
        *d.card(1, "Income", *both("y", "A k^(1/3)", lambda i: {}), means={"A": "productivity", "k": "tools. The small 1/3 says that each new tool adds less than the one before"}),
        *d.card(2, "New and worn tools", *both("Δk", "s y − d k", lambda i: {"Δk": more[i]}), means={"s": "part of income that people save", "d": "part of the tools that wears out"}),
        *d.card(3, "Tools", *both("next k", "k + Δk", lambda i: {"next k": after[i], "Δk": more[i]})),
        *d.card(4, "Consumption", *both("c", "(1 − s) y", lambda i: {"c": use[i]})),
    ]
    usual = {"A": 2, "k": 8, "d": 0.1}
    if all(abs(first[i] - v) < 1e-9 for i, v in usual.items()) and abs(first["s"] - 0.2) < 1e-9 and abs(m["d"] - 0.1) < 1e-9:
        if abs(m["s"] - 0.2) < 1e-9:
            graph._picture.guide = _gifts(k_, y_, new, worn, use, none, after, last)
        elif abs(m["s"] - 0.8) < 1e-9:
            graph._picture.guide = _keep_the_boats(k_, use, none)
    return _veiled(graph, n)


def _gifts(k: dict, y: dict, new: dict, worn: dict, use: dict, none: dict, after: dict, last: dict) -> dict:
    return {
        "question": "Which gift lasts: boats or ideas?",
        "ask": "Two poor islands get a gift. The first one gets eight times as many tools: boats, nets, and ovens. The second one gets ideas that make people twice as productive. On the first day, both islands are equally rich. Which island is richer 40 years later?",
        "choices": [
            {"name": "The island with the boats.", "reply": "This is a good guess, because a boat is something that you can see and touch. But a boat gets old."},
            {"name": "The island with the ideas.", "reply": "That is right. But did you expect that the other gift would be almost gone?"},
            {"name": "Both are equally rich.", "reply": "This is true on the first day, and only then."},
        ],
        "nobody": "",
        "steps": [
            {
                "title": "Graph 1 of 4: income on the first day",
                "text": words("Both islands start at the open circle, with ", none["k"], " tools and an income of ", none["y"], ". The boats bring more tools, so the first island moves along the black line. The ideas shift the line up, so the second island makes more with its old tools. Both arrive at the same income: ", tenth(y["one"]), ". Eight times as many tools make only twice as much, because one person cannot use eight boats at once."),
                "read": "In both lines, income is productivity A times a part that comes from the tools k. One gift changes k, and the other one changes A.",
                "ask": "Tools wear out. What happens to the boats next year?",
            },
            {
                "title": "Graph 2 of 4: new and worn tools",
                "text": words("People save 20 of every 100 baskets, and this buys ", tenth(new["one"]), " new tools on both islands. But 10 of every 100 tools wear out in each year. The first island has eight times as many tools, so it loses ", tenth(worn["one"]), " of them. The second island loses only ", tenth(worn["two"]), "."),
                "read": "New tools minus worn tools is the change of the tools. It is below zero for one island, and above zero for the other one.",
                "ask": "Which island has more tools next year than today?",
            },
            {
                "title": "Graph 3 of 4: tools over the years",
                "text": words("Next year, the first island has only ", tenth(after["one"]), " tools, and not ", tenth(k["one"]), ". The second island builds new boats by itself: it goes from ", tenth(k["two"]), " to ", tenth(after["two"]), " tools."),
                "read": "The tools of next year are the tools of this year plus the change. This is what Play does, one year after the other.",
                "ask": "Fewer tools make less income. What does this do to the people?",
            },
            {
                "title": "All four graphs",
                "text": words("People can consume what they do not save. Today, this is ", tenth(use["one"]), " on both islands, and it was ", tenth(none["use"]), " before the gift."),
                "read": "Consumption is income without the part that people save.",
                "ask": "Now press Play, and let 40 years pass. Watch the bars in graph 2.",
            },
        ],
        "covers": ["What do both gifts do to income?", "What is new, and what wears out?", "How many tools are left?", "What can people consume?"],
        "end": words("After 40 years, the first gift is almost gone, and people can consume ", tenth(last["one"]), ". Without any gift, it would be ", tenth(none["use"]), ". With the ideas, they can consume ", tenth(last["two"]), ". Ideas do not wear out, and they even paid for new boats."),
        "after": "Now the islands are yours. Move s, the part of income that people save. Can they keep the boats?",
    }  # fmt: skip


def _keep_the_boats(k: dict, use: dict, none: dict) -> dict:
    return {
        "question": "Can the island keep its boats?",
        "ask": "The first island wants to keep all its boats. So people now save 80 of every 100 baskets, and not 20. This is just enough to replace the boats that wear out. (In this graph, the second island saves 80 too.) Can people consume more now than without any gift?",
        "choices": [
            {"name": "Yes, more.", "reply": "They have more boats and more income, so this is a good guess. But look at what is left for them."},
            {"name": "The same.", "reply": "It is even less."},
            {"name": "No, less.", "reply": "That is right."},
        ],
        "nobody": "",
        "steps": [
            {
                "title": "All four graphs, with more saving",
                "text": words("The first island keeps its ", tenth(k["one"]), " tools: in graph 2, its two bars are equally high. But people can consume only ", tenth(use["one"]), " of their income. Without a gift, it would be ", tenth(none["use"]), "."),
                "read": "", "ask": "Press Play: does this change over the years?",
            }
        ],
        "covers": [""] * 4,
        "end": words("The island keeps its boats, but most of its work goes into new ones. Year after year, people can consume ", tenth(use["one"]), ", and without a gift it would be ", tenth(none["use"]), "."),
        "after": "Move s to find a better plan for the first island. Then look at the second one: what does more saving do there?",
    }  # fmt: skip
