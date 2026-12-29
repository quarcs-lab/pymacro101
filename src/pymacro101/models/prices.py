"""What stands behind inflation: two kinds of firms, memory and trust, busy years, and the way back to calm prices."""

from __future__ import annotations

import copy

from pymacro101._draw import Drawing
from pymacro101._equations import ALWAYS
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, INK, QUIET, SHIFT, axis
from pymacro101._look import PALE as PASTEL
from pymacro101._model import Model
from pymacro101._say import minus, point_years, tenth
from pymacro101._words import typed

PALE = "#b9c6d8"
GOAL = 2.0  # the inflation that the central bank wants
HIGH = 6.0  # where the way down begins, when the student names no other number
SMALL = 0.0005
LARGE = 20.0  # percent of output in one year: the straight line between gap and inflation is not made for such gaps
TOO_LARGE = " No island can lose so much in one year: this straight line is good for small gaps only."
RATE, B, R = 5.0, 2.0, 2.0  # unemployment without a gap, interest sensitivity, and the normal real rate


class Prices(Model):
    """The numbers of pm.inflation() with other questions."""

    speak = "level"
    whole = ("years of x", "fall")
    waits = {"years of x": "x"}
    switches = {"forgets": ("the bank follows what people expect", "the bank leaves its rate alone")}
    limits = {
        "v": (0.1, 5, "This graph needs firms that answer to the gap, so v is 0.1 or more."),
        "b": (0.1, 10, "This graph needs people who answer to the interest rate, so b is 0.1 or more."),
        "fall": (1, 10, "It is a number of points in one year."),
    }
    meaning = {
        "past π": "inflation of last year",
        "expected π": "inflation that people expect",
        "goal": "goal of the central bank",
        "v": "how strongly inflation answers to the gap",
        "x": "output gap",
        "years of x": "years that the gap lasts",
        "e": "price shock in year 1",
        "fall": "points that inflation falls in a year",
        "b": "interest sensitivity",
        "forgets": "the bank leaves its rate alone after year 1",
        "begun": "1 from year 1 on",
        "π": "inflation",
        "trust": "inflation when people trust the bank",
        "gap": "output gap",
        "rate": "interest rate of the central bank",
        "drop": "fall of inflation in one year",
        "real": "real interest rate",
    }
    reach = {
        "past π": (0.0, 10.0),
        "expected π": (0.0, 10.0),
        "goal": (0.0, 5.0),
        "v": (0.0, 1.5),
        "x": (-8.0, 8.0),
        "years of x": (1.0, 8.0),
        "e": (-4.0, 4.0),
        "fall": (1.0, 4.0),
        "b": (0.5, 4.0),
    }


def _prices(name: str, numbers: dict[str, float], rows: list[str], **own) -> Prices:
    made = Prices("\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows]), name)
    for word, rules in own.items():
        setattr(made, word, getattr(Prices, word) | rules)
    return made


def _answers(v: float) -> float:
    """Firms that never answer to the gap leave these graphs without a way up or down."""
    if v < 0.1:
        raise ValueError(f"v (how strongly inflation answers to the gap) cannot be {v:g} here. {Prices.limits['v'][2]}")
    return v


def _ask(told: object, still: str) -> dict:
    """The result, and a question for as long as no slider has moved."""
    return if_positive(when("any", 1, -1), told, words(told, " ", still))


def firms_graph(name: str, now: dict[str, float]) -> Graph:
    """Watchful firms and the others. The width of a bar is their part of all firms, so the average is a real average."""
    numbers = {"x": now["x"] or 2.0, "v": now["v"], "expected π": now["past π"]}
    if not 0 <= numbers["v"] <= 1:
        raise ValueError("In this graph, v is the part of the firms that watch their orders, so it goes from 0 to 1.")
    m = _prices(name, numbers, ["watchful = expected π + x", "π = expected π + v x"])
    m.limits = {"v": (0, 1, "Here, v is the part of the firms that watch their orders.")}
    m.reach = m.reach | {"v": (0.0, 1.0)}
    m.meaning = m.meaning | {"v": "part of the firms that watch their orders", "watchful": "price increase of a watchful firm"}  # fmt: skip
    d = Drawing(m)
    letters = ["x", "v", "expected π"]
    part, calm, busy, mean = d.now("100 v"), d.now("expected π"), d.now("watchful"), d.now("π")
    rest = calc("-", 100, part)
    for middle, wide, tall, color, who in (
        (calc("/", part, 2), part, busy, BLUE, "watchful firms"),
        (calc("+", part, calc("/", rest, 2)), rest, calm, PALE, "the other firms"),
    ):
        d.data.append(
            {
                "type": "bar",
                "x": [middle],
                "y": [tall],
                "width": [wide],
                "marker": {"color": color, "line": {"color": "white", "width": 2}},
                "hovertemplate": words(f"{who}: ", wide, " percent of all firms<br>their prices rise by %{y:.3~g} percent<extra></extra>"),
            }
        )  # fmt: skip
    was_part, was = d.start("100 v"), [d.start(i) for i in ("watchful", "expected π")]
    was_rest = calc("-", 100, was_part)
    for middle, wide, tall, now_middle, now_tall in (
        (calc("/", was_part, 2), was_part, was[0], calc("/", part, 2), busy),
        (calc("+", was_part, calc("/", was_rest, 2)), was_rest, was[1], calc("+", part, calc("/", rest, 2)), calm),
    ):
        i = d.frame([middle], [tall], [now_tall], width=[wide])
        d.data[i]["twin"] = ([now_middle], [now_tall])
    d.old([0, 100], [d.start("π")] * 2, [mean] * 2, ALONG, "all firms together: %{y:.3~g} percent")
    d.line([0, 100], [mean, mean], ALONG, words("all firms together: ", mean, " percent"), width=2.6)
    d.layout["barmode"] = "overlay"
    top = level(6, calc("*", calc("most", busy, calm), 1.35))
    low = if_positive(calc("-", minus(busy), SMALL), minus(level(2, calc("*", minus(busy), 1.35))), 0)
    d.layout["xaxis"] = axis("Part of all firms (percent)", range=[0, 100], showgrid=False, zeroline=False)
    d.layout["yaxis"] = axis("Prices rise by (percent)", range=[low, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    d.note(1, top, "watchful firms", BLUE, xanchor="left", yanchor="top", yshift=-3)
    d.note(99, top, "the other firms", QUIET, xanchor="right", yanchor="top", yshift=-3)
    d.note(50, top, words("orange line: all together, ", mean, " percent"), ALONG, yanchor="top", yshift=-22)
    x = d.now("x")
    adds = if_positive(calc("+", x, SMALL), words(" + ", x), words(" − ", minus(x)))
    told = words(
        if_positive(
            calc("+", busy, SMALL),
            words("A watchful firm raises its price by ", calm, adds, " = ", busy, " percent, and any other firm by ", calm, " percent."),
            words("A watchful firm cuts its price: ", calm, adds, " = ", busy, " percent. Any other firm changes its price by ", calm, " percent."),
        ),
        " The average is ", mean, " percent.",
    )  # fmt: skip
    still = "Which part of the average comes from the other prices, and which part comes from the orders? Move x to −2. Does any price fall?"  # fmt: skip
    return d.finish(
        words("Two kinds of firms in ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(letters),
        d.equation("π"),
        "all firms expect the same inflation, and only the watchful ones look at their orders",
    )


def trust_graph(name: str, now: dict[str, float]) -> Graph:
    """The same shock on two islands: one remembers last year, and the other one trusts the goal of its bank."""
    calm = not now["x"] and not now["e"] and now["past π"] == GOAL
    numbers = {
        "past π": now["past π"],
        "goal": GOAL,
        "v": now["v"],
        "x": now["x"],
        "years of x": now["years of x"],
        "e": 2.0 if calm else now["e"],
        "begun": 1.0,
    }
    rows = ["π = past π + v x + e", "trust = begun × goal + (1 − begun) × past π + v x + e"]
    m = _prices(name, numbers, rows)
    n = 9
    once = {"first": 1, "last": 1, "rest": 0.0}
    d = Drawing(m, plan={"x": once | {"last": "years of x"}, "e": once, "begun": once | {"last": ALWAYS}})
    letters = ["e", "x", "years of x", "v", "past π", "goal"]
    years = list(range(n + 1))
    memory, trust, goal = d.years(n, "π"), d.years(n, "trust"), d.now("goal")
    d.line([0, n], [goal, goal], INK, "", width=1.4, dash="dot")
    d.timed = True
    olds = {"trust": d.years(n, "trust", start=True), "π": d.years(n, "π", start=True)}
    for path, color, letter in ((trust, SHIFT, "trust"), (memory, BLUE, "π")):
        d.old(years, olds[letter], path, color, "year %{x}<br>inflation: %{y:.3~g} percent")
    for path, color, who in ((trust, SHIFT, "with trust"), (memory, BLUE, "with memory")):
        d.line(years, path, color, f"{who}, year %{{x}}<br>inflation: %{{y:.3~g}} percent", mode="lines+markers", marker={"size": 7})  # fmt: skip
    both = [calc("max", memory), calc("max", trust)]
    held = [calc("max", i) for i in olds.values()]
    top = level(5, calc("*", calc("most", calc("most", *both), calc("*", calc("most", *held), 0.8)), 1.3))
    least = calc("least", calc("min", memory), calc("min", trust))
    low = if_positive(calc("-", minus(least), SMALL), minus(level(1, calc("*", minus(least), 1.2))), 0)
    d.layout["xaxis"] = axis("Year", range=[-0.2, n + 0.2], dtick=1, zeroline=False)
    d.layout["yaxis"] = axis("Inflation, π (percent)", range=[low, top])
    d.layout["margin"] |= {"r": 20}
    d.note(n, top, "people remember last year", BLUE, xanchor="right", yanchor="top", yshift=-3)
    d.note(n, top, "people trust the bank", SHIFT, xanchor="right", yanchor="top", yshift=-22)
    d.note(0, goal, "goal", INK, xanchor="left", yanchor="top", xshift=8, yshift=-3)
    ends = calc("last", memory), calc("last", trust)
    apart = calc("-", calc("size", calc("-", *ends)), SMALL)
    told = words(
        "In year 1, inflation is ", d.now("π", year=1), " percent with memory and ", d.now("trust", year=1), " percent with trust. In year 9, it is ", ends[0], " and ", ends[1],
        if_positive(apart, " percent.", " percent, so both islands end at the same place."),
    )  # fmt: skip
    still = "Both islands had the same shock. Why does only one of them forget it? Then move e to 0 and x to 2: is a busy year any different?"  # fmt: skip
    if not numbers["e"] and not numbers["x"]:  # there is no shock, only a bank that announces its goal
        still = "The bank announces its goal. On one island, people believe it on the same day. What does it cost to come down there, and what on the other island?"
        if numbers["past π"] < GOAL:
            still = "The bank announces its goal. On one island, people believe it on the same day. How fast does inflation get there, and what happens on the other island?"
    return d.finish(
        words("Memory and trust in ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(letters),
        [],
        "memory: π = past π + v x + e &nbsp; trust: π = goal + v x + e",
    )


def busy_graph(name: str, now: dict[str, float]) -> Graph:
    """The same gap in every year: what happens to inflation, and to the rate of the bank?"""
    busy = now["x"] if now["x"] > 0 else 2.0
    most = B * (R + now["past π"])  # with this gap, the rate of year 1 is zero
    if most <= 0:
        raise ValueError(f"With a start of {now['past π']:g} percent, the bank needs a rate below zero. Choose a start above −{R:g}.")
    if busy > most:
        raise ValueError(f"A gap of {busy:g} percent needs a rate below zero in year 1. Choose a smaller x, up to {most:g}, or a higher start.")  # fmt: skip
    numbers = {"past π": now["past π"], "v": _answers(now["v"]), "x": busy, "forgets": 0.0, "begun": 1.0}
    rows = [
        f"gap = begun × (x + forgets × {typed(B)} × (past π − {typed(now['past π'])}))",
        "π = past π + v × gap",
        f"rate = {typed(R)} + past π − gap / {typed(B)}",
    ]
    m = _prices(name, numbers, rows, reach={"x": (0.0, 4.0)}, limits={"x": (0, min(20, most), "Here, every year is busy, so the gap is not below zero.")})  # fmt: skip
    d = Drawing(m, plan={"begun": {"first": 1, "last": ALWAYS, "rest": 0.0}})
    n = if_positive(d.now("forgets"), 4, 10)  # a sleeping bank loses control so fast that ten years do not fit
    prices, rates, gaps = d.years(n, "π"), d.years(n, "rate"), d.years(n, "gap")
    years, points = list(range(11)), {"mode": "lines+markers", "marker": {"size": 7}}
    d.timed = True
    was_n = if_positive(d.start("forgets"), 4, 10)
    was = [d.years(was_n, i, start=True) for i in ("π", "rate")]
    d.old(years, was[0], prices, BLUE, "year %{x}<br>inflation: %{y:.3~g} percent")
    d.old(years, was[1], rates, INK, "year %{x}<br>rate of the bank: %{y:.3~g} percent", "2")
    d.line(years, prices, BLUE, "year %{x}<br>inflation: %{y:.3~g} percent", **points)
    d.line(years, rates, INK, "year %{x}<br>rate of the bank: %{y:.3~g} percent", panel="2", **points)
    top = level(15, calc("*", calc("most", calc("max", prices), calc("max", rates)), 1.1))
    ends = [-0.3, calc("+", n, 0.3)]
    for panel, title in (("", "Inflation, π (percent)"), ("2", "Rate of the bank, i (percent)")):
        more = {"anchor": "y2"} if panel else {}
        d.layout["xaxis" + panel] = axis(
            "Year", range=ends, dtick=if_positive(d.now("forgets"), 1, 2), zeroline=False, **more
        )
        d.layout["yaxis" + panel] = axis(title, range=[0, top], **({"anchor": "x2"} if panel else {}))
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    follows = words("With a gap of ", d.now("x"), " percent in every year, inflation goes from ", d.now("past π"), " to ", calc("last", prices), " percent in ten years. To start the busy years, the bank lowers its rate from ", d.now("rate", year=0), " to ", d.now("rate", year=1), " percent. From year 2 on, it has to raise its rate every year, up to ", calc("last", rates), " percent, only to keep the gap.")  # fmt: skip
    alone = words("The rate stays at ", calc("last", rates), " percent, but people expect more and more inflation, so loans become cheaper and cheaper. The gap grows from ", d.now("gap", year=1), " to ", d.now("gap", year=2), ", ", d.now("gap", year=3), ", and ", calc("last", gaps), " percent, and inflation reaches ", calc("last", prices), " percent in year 4.", if_positive(calc("-", calc("last", gaps), LARGE), " Long before that, there are no more hands: this line is good for small gaps only.", ""))  # fmt: skip
    still = "How much inflation does the island pay for its busy years after one year, and how much after ten? Then let the bank forget to raise its rate."  # fmt: skip
    nothing = "With a gap of zero, nothing changes."
    told = if_positive(calc("-", d.now("x"), SMALL), if_positive(d.now("forgets"), alone, follows), nothing)
    return d.finish(
        words("A busy year every year in ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["x", "v", "forgets"]),
        [],
        f"π = past π + v x &nbsp; and &nbsp; i = {typed(R)} + past π − x / {typed(B)}",
    )


def _down(now: dict[str, float]) -> float:
    """Where the way down begins."""
    return now["past π"] if now["past π"] > GOAL else HIGH


def rate_graph(name: str, now: dict[str, float]) -> Graph:
    """The rate of a bank that brings inflation down, split into the real rate and what people expect."""
    numbers = {"fall": 1.0, "past π": _down(now), "goal": GOAL, "v": _answers(now["v"]), "b": B}
    rows = [
        "drop = max(0, min(fall, past π − goal))",
        "gap = −drop / v",
        f"real = {typed(R)} − gap / b",
        "rate = real + past π",
        "π = past π − drop",
    ]
    m = _prices(name, numbers, rows)
    d = Drawing(m, plan={"fall": {"first": 1, "last": ALWAYS, "rest": 0.0}})
    letters = ["fall", "past π", "v", "b", "goal"]
    lasts = calc("round", calc("+", calc("/", calc("most", 0, d.now("past π − goal")), d.now("fall")), 0.4999))
    n = calc("+", lasts, 1)  # one more year, when the work is done
    years = list(range(13))
    waits, real, rate = (d.years(n, i) for i in ("past π", "real", "rate"))
    d.timed = True
    was_n = calc("+", calc("round", calc("+", calc("/", calc("most", 0, d.start("past π − goal")), d.start("fall")), 0.4999)), 1)  # fmt: skip
    was_waits, was_real = (d.years(was_n, i, start=True) for i in ("past π", "real"))
    d.frame(years, was_real, real, width=0.8)
    d.frame(years, was_waits, waits, was_real, real, width=0.8)
    for base, tall, color, what in ((0, real, BLUE, "real interest rate"), (real, waits, PALE, "expected inflation")):
        d.data.append(
            {
                "type": "bar",
                "x": years,
                "y": tall,
                "base": base,
                "width": 0.62,
                "marker": {"color": color},
                "customdata": tall,
                "hovertemplate": f"year %{{x}}<br>{what}: %{{customdata:.3~g}} percent<extra></extra>",
            }
        )
    d.line(years, rate, INK, "year %{x}<br>rate of the bank: %{y:.3~g} percent", mode="markers+text", marker={"size": 1}, text={"$": "labels", "of": rate, "before": "<b>", "after": "</b>"}, textposition="top center", cliponaxis=False)  # fmt: skip
    top = level(12, calc("*", calc("max", rate), 1.35))
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("Year", range=[-0.6, calc("+", calc("most", n, if_positive(when("any", 1, 0), was_n, 0)), 0.6)], dtick=1, showgrid=False, zeroline=False)
    d.layout["yaxis"] = axis("Rate of the bank, i (percent)", range=[0, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    left = -0.55
    d.note(left, top, "real interest rate", BLUE, xanchor="left", yanchor="top", yshift=-3)
    d.note(left, top, "expected inflation", QUIET, xanchor="left", yanchor="top", yshift=-22)
    lost = minus(calc("sum", d.years(n, "gap")))
    told = if_positive(
        lasts,
        words(
            "A rate of ", d.now("rate", year=0), " percent only keeps inflation at ", d.now("past π"), " percent. To bring it down, the bank goes to ", d.now("rate", year=1),
            " percent in year 1. The cumulative shortfall is ", point_years(lost), ".",
            if_positive(calc("-", calc("max", calc("size", d.years(n, "gap"))), LARGE), TOO_LARGE, ""),
        ),
        "Inflation is not above the goal, so the bank has nothing to do.",
    )  # fmt: skip
    still = "The rate falls from year 2 on. Is the bank less strict then? Look at the blue part. Then move fall to 4: how high is the first rate now, and how large is the cumulative shortfall?"  # fmt: skip
    return d.finish(
        words("The rate on the way down in ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(letters),
        [],
        f"i = {typed(R)} + past π + (fall of inflation) / (b × v)",
    )


PLANS = {"fast": (1.0,), "slow": (0.25,) * 4, "slump": (0.25, 0.5, 0.25)}


def plans_graph(name: str, now: dict[str, float]) -> Graph:
    """Three ways from high to low inflation. Each part of a bar is the shortfall of one year."""
    m = _prices(
        name,
        {"past π": _down(now), "goal": GOAL, "v": _answers(now["v"])},
        ["π = past π", "lost = (past π − goal) / v"],
    )
    m.meaning = m.meaning | {"lost": "cumulative shortfall, in percentage-point years"}
    d = Drawing(m)
    d.timed = True
    high, fall, lost = d.now("past π"), d.now("past π − goal"), d.now("lost")
    n = 5
    for (plan, parts), color in zip(PLANS.items(), (ALONG, BLUE, SHIFT), strict=True):
        done = [min(1.0, sum(parts[:t])) for t in range(n + 1)]
        shape = {"fast": "circle", "slow": "square", "slump": "diamond"}[plan]
        was_high, was_fall = d.start("past π"), d.start("past π − goal")
        way, was = [calc("-", high, calc("*", fall, p)) for p in done], [calc("-", was_high, calc("*", was_fall, p)) for p in done]  # fmt: skip
        d.old(list(range(n + 1)), was, way, color, f"{plan}, year %{{x}}<br>inflation: %{{y:.3~g}} percent")
        d.line(list(range(n + 1)), way, color, f"{plan}, year %{{x}}<br>inflation: %{{y:.3~g}} percent", mode="lines+markers", marker={"size": 7, "symbol": shape})  # fmt: skip
    d.frame([0, 1, 2], [d.start("lost")] * 3, [lost] * 3, [0] * 3, [0] * 3, width=0.78, panel="2")
    for year in range(4):
        tall = [calc("*", lost, p[year]) if year < len(p) else 0 for p in PLANS.values()]
        d.data.append(
            {
                "type": "bar",
                "x": [0, 1, 2],
                "y": tall,
                "xaxis": "x2",
                "yaxis": "y2",
                "width": 0.62,
                "marker": {"color": [ALONG, BLUE, SHIFT], "opacity": 0.8, "line": {"color": "white", "width": 2}},
                "text": [words(tenth(v)) if v else "" for v in tall],
                "textposition": "inside",
                "insidetextanchor": "middle",
                "textangle": 0,
                "hovertemplate": f"year {year + 1}<br>shortfall: %{{y:.3~g}} percentage points<extra></extra>",
            }
        )
    size = level(10, calc("*", lost, 1.1))
    d.layout["barmode"] = "stack"
    d.layout["xaxis"] = axis("Year", range=[-0.15, n + 0.15], dtick=1, zeroline=False)
    d.layout["yaxis"] = axis("Inflation, π (percent)", range=[0, level(8, calc("*", high, 1.25))])
    d.layout["xaxis2"] = axis("", range=[-0.6, 2.6], tickvals=[0, 1, 2], ticktext=list(PLANS), showgrid=False, zeroline=False, tickangle=0, anchor="y2")  # fmt: skip
    d.layout["yaxis2"] = axis("Cumulative shortfall (percentage-point years)", range=[0, size], anchor="x2")
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    top = d.layout["yaxis"]["range"][1]
    for k, (plan, color) in enumerate(zip(PLANS, (ALONG, BLUE, SHIFT), strict=True)):
        d.note(n, top, f"{plan} plan" if plan != "slump" else "slump", color, xanchor="right", yanchor="top", yshift=-3 - 18 * k)  # fmt: skip
    job = [tenth(calc("+", RATE, calc("/", calc("*", lost, max(p)), 2))) for p in PLANS.values()]
    told = if_positive(
        calc("-", fall, SMALL),
        words("Each plan has a cumulative shortfall of ", point_years(lost), ". With the fast plan, unemployment is ", job[0], " percent for one year. With the slow plan, it is ", job[1], " percent for four years.", if_positive(calc("-", lost, LARGE), TOO_LARGE, "")),
        "Inflation is not above the goal, so there is nothing to do.",
    )  # fmt: skip
    still = "The plans look very different. Why is the cumulative shortfall the same? Then move v: what changes for all three?"
    return d.finish(
        words("Three ways to slow prices down in ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["past π", "v", "goal"]),
        [],
        "cumulative shortfall = total fall of inflation / v. People expect the inflation of last year, and v never changes.",
    )


def lines_graph(m: Model, plan: dict) -> Graph:
    """The line of prices of each year: a gap moves the island along its line, and then the whole line moves."""
    m = copy.copy(m)
    m._before = None
    if "years of x" in m._numbers and not m["x"] and not (m["e"] if "e" in m._values else 0):
        m._numbers = m._numbers | {"x": -2.0}
        m._solve()
    n = 6
    d = Drawing(m, plan=plan, year=1)
    each = [i for i in d.now_numbers if i in m.keywords and i not in ("v", "past π", "years of x")]
    letters = [i for i in (*each, "years of x", "v", "past π", "expected π") if i in d.now_numbers]
    at = {"year": CLOCK}
    size = level(4, calc("*", calc("max", calc("size", d.years(n, "x"))), 1.3))
    wide = [minus(size), size]

    def line(**when_) -> list:
        """The line of one year: what is left of inflation without the gap, and then v points for each point of the gap."""
        rest = d.now("π − v x", **when_)
        return [calc("+", rest, calc("*", d.now("v"), end)) for end in wide]

    first, here = line(year=0), line(**at)
    moved = calc("-", calc("size", calc("-", here[0], first[0])), SMALL)
    d.past_word = "year 0"
    d.old(wide, first, here, BLUE, "gap: %{x:.3~g}<br>inflation: %{y:.3~g}")
    d.line(wide, here, BLUE, "gap: %{x:.3~g}<br>inflation: %{y:.3~g}")
    d.line(d.years(CLOCK, "x"), d.years(CLOCK, "π"), QUIET, "gap: %{x:.3~g}<br>inflation: %{y:.3~g}", dash="dot", width=2, mode="lines+markers", marker={"size": 8})  # fmt: skip
    # orange is a movement along the line: only when the point of last year lies on the line of this year
    last = [d.now(i, year=calc("-", CLOCK, 1)) for i in ("x", "π")]
    off = calc("size", calc("-", last[1], calc("+", d.now("π − v x", **at), calc("*", d.now("v"), last[0]))))
    along = if_positive(calc("-", off, SMALL), False, if_positive(calc("-", calc("size", calc("-", d.now("x", **at), last[0])), SMALL), True, False))  # fmt: skip
    d.line([last[0], d.now("x", **at)], [last[1], d.now("π", **at)], ALONG, "", width=3, visible=along)
    d.dot(d.now("x", **at), d.now("π", **at), words("year ", CLOCK), "bottom right", hover=words("year ", CLOCK, "<br>gap: ", d.now("x", **at), "<br>inflation: ", d.now("π", **at)))  # fmt: skip
    paths = d.years(n, "π − v x")
    reach = calc("*", d.now("v"), size)
    top = level(5, calc("*", calc("+", calc("max", paths), reach), 1.1))
    least = calc("-", calc("min", paths), reach)
    low = if_positive(calc("-", minus(least), SMALL), minus(level(1, calc("*", minus(least), 1.1))), 0)
    d.layout["xaxis"] = axis("Output gap, x (percent)", range=wide)
    d.layout["yaxis"] = axis("Inflation, π (percent)", range=[low, top])
    d.layout["margin"] |= {"r": 20}
    d.note(minus(size), top, "line of prices in this year", BLUE, xanchor="left", yanchor="top", xshift=5, yshift=-3)
    d.note(minus(size), top, if_positive(moved, "line of year 0, dashed", ""), PASTEL[BLUE], xanchor="left", yanchor="top", xshift=5, yshift=-22)  # fmt: skip
    x, e = d.now("x", **at), d.now("e", **at) if "e" in d.now_numbers else 0
    waits = d.now("π − v x − e" if "e" in d.now_numbers else "π − v x", **at)
    shock = if_positive(calc("-", calc("size", e), SMALL), words(", the price shock is ", e), "")
    told = words("Year ", CLOCK, ": people expect ", waits, " percent", shock, ", and the gap is ", x, ". Inflation is ", d.now("π", **at), " percent.")  # fmt: skip
    x1, x2 = (d.now("x", year=t) for t in (1, 2))
    left = calc("-", calc("size", calc("-", d.now("π", year=2), d.now("π", year=0))), SMALL)  # the change is still there
    closed = calc("least", left, calc("least", calc("-", calc("size", x1), SMALL), calc("-", SMALL, calc("size", x2))))
    still = if_positive(closed, "Now go to year 2: the gap is closed again. Why does the island not come back to where it started? Look at the line.", "Now go to year 2. Where does the line start then, and why?")  # fmt: skip
    return d.finish(
        words("The line of prices in ", d.place(), ", year after year"),
        d.story([], [], "", [], if_positive(calc("-", CLOCK, 1), told, _ask(told, still))),
        d.sliders(letters),
        [],
        "each year, the line starts from the inflation that people expect",
        clock={"last": n, "unit": "year", "pace": 1100},
    )
