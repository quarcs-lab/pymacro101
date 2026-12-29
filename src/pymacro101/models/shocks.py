"""Behind the graph of shocks: the rule of the bank, two banks, the rate at zero, trust, and the path of the island."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._equations import ALWAYS
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import minus, point_years, tenth
from pymacro101._words import typed
from pymacro101.models.curvesteps import rule_steps
from pymacro101.models.prices import _ask

R = 2.0  # the normal real interest rate of Islandia
SMALL = 0.0005
FUEL, FALL, TOURISTS = 3.0, 3.0, -3.0  # the shocks of a graph when the student names none
LONG = 60  # after so many years, what is left of a shock is too small to see
POINTS = {"mode": "lines+markers", "marker": {"size": 7}}
AWAY = "With m below zero, the bank makes loans cheaper when prices run fast, so inflation runs away. See .plot(\"rule\")."
NEVER = "With m = 0, the bank never answers to inflation, and this graph shows its answers. Choose m = 0.1 or more."


class Answers(Model):
    """The numbers of pm.shocks() with other questions."""

    speak = "level"
    whole = ("years of a",)
    waits = {"years of a": "a"}
    switches = {"zero limit": ("the rate has no limit", "the rate stops at zero")}
    limits = {
        "v": (0.05, 5, "This graph needs prices that answer to the gap, so v is 0.05 or more."),
        "b": (0.05, 10, "This graph needs people who answer to the interest rate, so b is 0.05 or more."),
        "fall": (0, 20, "It is a number of points."),
        "m1": (0, None, AWAY),
        "m2": (0, None, AWAY),
    }
    meaning = {
        "e": "price shock in year 1",
        "a": "demand shock from year 1",
        "years of a": "years that the demand shock lasts",
        "m": "how strongly the central bank answers",
        "m1": "answer of the first bank",
        "m2": "answer of the second bank",
        "v": "how strongly inflation answers to the gap",
        "target": "inflation target",
        "b": "interest sensitivity",
        "past π": "inflation of last year",
        "π": "inflation",
        "r": "normal real interest rate",
        "fall": "how far the target falls",
        "zero limit": "hold the rate at zero",
        "gap": "output gap",
    }
    reach = {
        "e": (-4.0, 4.0),
        "a": (-10.0, 10.0),
        "years of a": (1.0, 5.0),
        "m": (0.0, 2.5),
        "m1": (0.0, 3.0),
        "m2": (0.0, 3.0),
        "v": (0.1, 1.5),
        "target": (0.0, 6.0),
        "b": (0.5, 4.0),
        "past π": (0.0, 8.0),
        "π": (0.0, 8.0),
        "r": (0.0, 4.0),
        "fall": (0.0, 6.0),
    }


def _answers(name: str, numbers: dict[str, float], rows: list[str], **own) -> Answers:
    made = Answers("\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows]), name)
    for word, rules in own.items():
        setattr(made, word, getattr(Answers, word) | rules)
    return made


def _plan(*letters: str) -> dict:
    once = {"first": 1, "last": 1, "rest": 0.0}
    every = {"e": once, "a": once | {"last": "years of a"}, "fall": once, "target": once | {"last": ALWAYS, "rest": "past π"}}  # fmt: skip
    return {i: every[i] for i in letters}


def _in_order(d: Drawing, letters: list[str]) -> list[str]:
    return [i for i in letters if i in d.now_numbers]


def rule_graph(name: str, now: dict[str, float]) -> Graph:
    """The rule of the bank: the real rate that it wants for each inflation."""
    here = now["target"] + 2 if now["past π"] == now["target"] else now["past π"]
    numbers = {i: now[i] for i in ("m", "target")} | {"π": here, "past π": now["target"], "r": R}
    rows = ["R = r + m (π − target)", "i = R + past π"]
    m = _answers(name, numbers, rows, reach={"m": (-0.5, 2.5)}, meaning={"π": "inflation of this year", "R": "real interest rate", "i": "rate of the bank"})  # fmt: skip
    d = Drawing(m)
    letters = ["m", "target", "π", "past π", "r"]
    ends = [-1, 9]
    old, new = (d.at("π", ends, "r + m (π − target)", **more) for more in ({"start": True}, {}))
    d.old(ends, old, new, BLUE, "inflation: %{x:.3~g} percent<br>real rate: %{y:.3~g} percent")
    d.line([d.now("target")] * 2, [-3, 12], QUIET, "", width=1.4, dash="dot")
    d.line(ends, new, BLUE, "inflation: %{x:.3~g} percent<br>real rate: %{y:.3~g} percent")
    d.mark(d.now("target"), d.now("r"), hover="inflation on target: the real rate is normal")
    d.old_dot(d.start("π"), d.start("R"), (d.now("π"), d.now("R")), ALONG, words("inflation: ", d.start("π"), "<br>real rate: ", d.start("R")))  # fmt: skip
    d.dot(d.now("π"), d.now("R"), words("R = ", d.now("R")), "top left", color=ALONG, hover=words("inflation: ", d.now("π"), "<br>real rate: ", d.now("R")))  # fmt: skip
    top = level(6, calc("*", calc("most", d.now("R"), d.now("r")), 1.2))
    low = if_positive(minus(d.now("R")), minus(level(2, calc("*", minus(d.now("R")), 1.3))), 0)
    d.layout["xaxis"] = axis("Inflation, π (percent)", range=[0, 8.4])
    d.layout["yaxis"] = axis("Real interest rate, R (percent)", range=[low, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    d.note(d.now("target"), low, "target", QUIET, xanchor="left", yanchor="bottom", xshift=5, yshift=3)
    rule_steps(d)
    one, more = calc("+", 1, d.now("m")), d.now("m")
    far = d.now("π − target")
    side = if_positive(
        calc("-", far, SMALL), words(far, " above the target"),
        if_positive(calc("-", minus(far), SMALL), words(minus(far), " below the target"), "on target"),
    )  # fmt: skip
    told = words("Inflation is ", d.now("π"), " percent, ", side, ". The rule asks for a real rate of ", d.now("R"), " percent. People expect ", d.now("past π"), " percent, so the bank announces ", d.now("i"), " percent.", if_positive(calc("-", -0.005, d.now("i")), " This is below zero. A real bank stops near zero, so it cannot follow its rule here.", ""))  # fmt: skip
    law = if_positive(
        calc("-", more, SMALL),
        words(" After one more point of inflation that lasts, this bank raises its rate by ", one, " points, so loans really become more expensive. This is the Taylor principle."),
        if_positive(
            calc("-", minus(more), SMALL),
            words(" This bank breaks the Taylor principle: after one more point of inflation that lasts, it raises its rate by only ", one, " points. Loans become cheaper when prices run fast."),
            " After one more point of inflation that lasts, this bank raises its rate by 1 point. The real rate does not move, so the bank does not slow prices down.",
        ),
    )  # fmt: skip
    still = "Make this bank more strict. For which inflation does it still do the same as before?"
    return d.finish(
        words("The rule of the central bank of ", d.place()),
        d.story([], [], "", [], if_positive(when("any", 1, -1), words(told, law), words(told, " ", still))),
        d.sliders(letters),
        [*d.equation("R"), *d.equation("i")],
        "R = r + m (π − target) &nbsp; and &nbsp; i = R + past π",
    )


def _lost(gaps: object) -> dict:
    """All gaps together without the minus sign: the cumulative shortfall, in percentage-point years."""
    return minus(calc("sum", gaps))


def _bill(lost: object) -> dict:
    """It has a cumulative shortfall, it is above normal, or good and bad years are the same."""
    return if_positive(
        calc("-", lost, 0.05), words("has a cumulative shortfall of ", point_years(lost)),
        if_positive(calc("-", minus(lost), 0.05), words("is above its normal output by ", point_years(minus(lost))), "has no cumulative shortfall"),
    )  # fmt: skip


def _too_low(rates: object) -> dict:
    """Positive when a rule asks for a rate below zero in one of the years."""
    return calc("-", -0.005, calc("min", rates))


def banks_graph(name: str, now: dict[str, float], trust: bool = False) -> Graph:
    """The same shock on two islands. Only the answer of the bank is different."""
    calm = not now["e"] and not now["a"] and now["target"] == now["past π"]
    if now["m"] < 0:
        raise ValueError(AWAY)
    m1 = now["m"] if now["m"] < 1.5 else 0.5
    m2 = now["m"] if now["m"] >= 1.5 else 2.0
    numbers = {i: now[i] for i in ("e", "a", "years of a", "v", "target", "b", "past π")}
    numbers |= {"past other": now["past π"], "m1": m1, "m2": m2} | ({"e": FUEL} if calm else {})
    rows = []
    waits = {"π": "target", "other": "target"} if trust else {"π": "past π", "other": "past other"}
    for gap, price, m in (("gap", "π", "m1"), ("second gap", "other", "m2")):
        start = waits[price]
        rows += [f"{gap} = (a − b {m} ({start} + e − target)) / (1 + b {m} v)", f"{price} = {start} + v × {gap} + e"]  # fmt: skip
    model = _answers(name, numbers, rows, reach={"a": (-6.0, 6.0)})
    d = Drawing(model, plan=_plan("e", "a", "target"))
    letters = ["e", "a", "years of a", "m1", "m2", "v"]
    if now["target"] != now["past π"]:
        letters.append("target")
    n = 7
    years, colors = list(range(n + 1)), (BLUE, ALONG)
    prices, gaps = [d.years(n, i) for i in ("π", "other")], [d.years(n, i) for i in ("gap", "second gap")]
    d.line([0, n], [d.now("target")] * 2, INK, "", width=1.4, dash="dot")
    d.timed = True
    old_prices, old_gaps = ([d.years(n, i, start=True) for i in two] for two in (("π", "other"), ("gap", "second gap")))
    for k, (price, gap, color) in enumerate(zip(("π", "other"), ("gap", "second gap"), colors, strict=True)):
        d.old(years, d.years(n, price, start=True), prices[k], color, "year %{x}<br>inflation: %{y:.3~g} percent")
        d.frame([t - 0.2 + 0.4 * k for t in years], d.years(n, gap, start=True), gaps[k], width=0.4, panel="2")
    for k, color in enumerate(colors):
        d.line(years, prices[k], color, f"bank {k + 1}, year %{{x}}<br>inflation: %{{y:.3~g}} percent", **POINTS)
        d.data.append(
            {
                "type": "bar",
                "x": [t - 0.2 + 0.4 * k for t in years],
                "y": gaps[k],
                "xaxis": "x2",
                "yaxis": "y2",
                "width": 0.31,
                "customdata": years,
                "marker": {"color": color},
                "hovertemplate": f"bank {k + 1}, year %{{customdata}}<br>gap: %{{y:.3~g}} percent<extra></extra>",
            }
        )
    highest = calc("most", *(calc("max", p) for p in prices))
    top = level(5, calc("most", calc("*", highest, 1.45), calc("*", calc("most", *(calc("max", p) for p in old_prices)), 1.45)))  # fmt: skip
    least = calc("least", calc("least", *(calc("min", p) for p in prices)), calc("least", *(calc("min", p) for p in old_prices)))  # fmt: skip
    low = if_positive(calc("-", minus(least), SMALL), minus(level(1, calc("*", minus(least), 1.2))), 0)
    down = level(1, calc("*", calc("most", 0, minus(calc("least", *(calc("least", calc("min", g), calc("min", o)) for g, o in zip(gaps, old_gaps, strict=True))))), 1.15))
    up = level(1, calc("*", calc("most", 0, calc("most", *(calc("most", calc("max", g), calc("max", o)) for g, o in zip(gaps, old_gaps, strict=True)))), 1.5))
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("Year", range=[-0.2, n + 0.2], dtick=1, zeroline=False)
    d.layout["yaxis"] = axis("Inflation, π (percent)", range=[low, top])
    d.layout["xaxis2"] = axis("Year", range=[-0.6, n + 0.6], dtick=1, zeroline=False, showgrid=False, anchor="y2")
    d.layout["yaxis2"] = axis("Output gap, x (percent)", range=[minus(down), up], anchor="x2", zerolinewidth=1.6)
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    for k, color in enumerate(colors):
        said = words(f"bank {k + 1}: m = ", d.now(f"m{k + 1}"))
        d.note(n, top, said, color, xanchor="right", yanchor="top", yshift=-3 - 18 * k)
    d.note(n, d.now("target"), "target", INK, xanchor="right", yanchor="top", yshift=-3)
    first, second = ((d.now(p, year=1), d.now(g, year=1)) for p, g in (("π", "gap"), ("other", "second gap")))
    told = words(
        "In year 1, inflation is ", first[0], " percent with bank 1 and ", second[0], " percent with bank 2. The gaps are ", first[1], " and ", second[1], " percent. ",
    )  # fmt: skip
    # With memory, v × (all gaps together) = target − first inflation − e, for every bank that answers. The sum has no end.
    bill = calc("/", d.now("past π + e − target"), d.now("v"))
    bills = [_lost(d.years(LONG, g)) for g in ("gap", "second gap")] if trust else [bill, bill]
    each = words("All years together, each island ", _bill(bills[0]), ".")
    if trust:
        alike = calc("-", 0.05, calc("size", calc("-", *bills)))
        sums = if_positive(alike, each, words("All years together, island 1 ", _bill(bills[0]), ", and island 2 ", _bill(bills[1]), "."))  # fmt: skip
    else:
        sums = each
    good = calc("most", *(calc("sum", calc("most", d.years(LONG, g), 0)) for g in ("gap", "second gap")))
    sums = words(sums, if_positive(calc("least", calc("-", calc("most", *bills), 0.05), calc("-", good, 0.05)), " Good years are taken off this sum."))  # fmt: skip
    a, even = d.now("a"), calc("-", 0.05, calc("most", *(calc("size", b) for b in bills)))
    after = if_positive(minus(a), "neither island loses anything: a boom follows the bad time.", if_positive(a, "neither island gains anything: a bad time follows the boom.", "both islands stay at their normal output."))  # fmt: skip
    sums = if_positive(even, words("All years together, ", "both islands stay at their normal output." if trust else after), sums)  # fmt: skip
    if not trust:
        ends = [calc("size", calc("-", d.now(p, year=LONG), d.now("target"))) for p in ("π", "other")]
        slow = if_positive(calc("-", calc("most", *ends), 0.05), f" A bank that answers so little needs more than {LONG} years.", "")  # fmt: skip
        more = calc("+", bill, d.now("a × years of a"))  # what an island with a sleeping bank makes more, all years together
        wins = words(" All years together, an island with such a bank makes ", if_positive(more, "more", "less"), " output than with a bank that answers.")  # fmt: skip
        sleeps = words(
            f"A bank that does not answer does nothing against inflation: after {LONG} years, it is ", d.now("π", year=LONG), " percent with bank 1 and ", d.now("other", year=LONG), " percent with bank 2.",
            if_positive(calc("-", calc("size", more), 0.05), wins, ""),
        )  # fmt: skip
        sums = if_positive(calc("-", 1e-6, calc("least", d.now("m1"), d.now("m2"))), sleeps, words(sums, slow))
    rates = [_too_low(d.years(LONG, f"{R:g} + {waits[p]} + {m} ({p} − target)")) for p, m in (("π", "m1"), ("other", "m2"))]  # fmt: skip
    low = if_positive(calc("most", *rates), words(" But the rule of ", if_positive(calc("least", *rates), "both banks", if_positive(rates[0], "bank 1", "bank 2")), " asks for a rate below zero, and a real bank stops near zero. See .plot(\"rate\")."), "")  # fmt: skip
    still = "Which island has the better first year, and which one has the better fourth year? Then make bank 2 even more strict: does its cumulative shortfall change?"  # fmt: skip
    if trust:
        still = "People trust the bank here, so only the years with a shock count. Which island has the better first year? Then make bank 2 even more strict: does its cumulative shortfall change?"  # fmt: skip
    return d.finish(
        words("Two central banks and the same shock in ", d.place()),
        d.story([], [], "", [], _ask(words(told, sums, low), still)),
        d.sliders(letters),
        [],
        "both islands have the same shock, people, and firms" + (": π = target + v x + e" if trust else ". People expect the inflation of last year, and v never changes."),
    )


def bills_graph(name: str, now: dict[str, float]) -> Graph:
    """What a price shock and a new target cost, on an island with memory and on an island with trust."""
    fell = now["past π"] - now["target"]
    numbers = {"e": now["e"] if now["e"] > 0 else FUEL, "fall": fell if fell > 0 else FALL}
    numbers |= {i: now[i] for i in ("m", "v", "b")}
    if numbers["m"] < 0.1:
        raise ValueError(NEVER)
    numbers |= {"target": now["target"], "past far": 0.0, "past high": 0.0}
    share = "(1 + b m v)"
    rows = [  # how far inflation is from the target, and the gap that the bank makes to bring it back
        f"far = (past far + e) / {share}",
        "fuel gap = −b m far",
        f"trust gap = −b m e / {share}",
        f"high = (past high + fall) / {share}",
        "new gap = −b m high",
    ]
    m = _answers(name, numbers, rows, reach={"e": (0.0, 5.0), "m": (0.1, 2.5), "v": (0.1, 1.5)}, limits={"m": (0.1, 10, NEVER), "e": (0, 20, "Here, prices jump up, so e is not below zero.")})  # fmt: skip
    d = Drawing(m, plan=_plan("e", "fall"))
    letters = ["e", "fall", "v", "m", "b"]
    parts = [f"{i} gap" for i in ("fuel", "trust", "new")]
    n, colors = 6, [ALONG, SHIFT, ALONG, SHIFT]
    # all years together: v × (all gaps) is what inflation has to fall. A slow bank needs more years, but not more output.
    totals, was_totals = ([of("e / v"), minus(of("trust gap", year=1)), of("fall / v"), 0] for of in (d.now, d.start))
    d.frame([0, 1, 2, 3], was_totals, totals, [0] * 4, [0] * 4, width=0.78)
    for year in range(1, n + 1):
        tall = [minus(d.now(p, year=year)) for p in parts] + [0]
        d.data.append(
            {
                "type": "bar",
                "x": [0, 1, 2, 3],
                "y": tall,
                "width": 0.62,
                "marker": {"color": colors, "opacity": 0.85, "line": {"color": "white", "width": 2}},
                "hovertemplate": f"year {year}<br>shortfall: %{{y:.3~g}} percentage points<extra></extra>",
            }
        )
    rest = [calc("-", t, calc("sum", [minus(d.now(p, year=y)) for y in range(1, n + 1)])) for t, p in zip(totals, parts, strict=False)]  # fmt: skip
    d.data.append({"type": "bar", "x": [0, 1, 2, 3], "y": [*rest, 0], "width": 0.62, "marker": {"color": colors, "opacity": 0.45}, "hovertemplate": "all later years<br>shortfall: %{y:.3~g} percentage-point years<extra></extra>"})  # fmt: skip
    top = level(8, calc("*", calc("most", totals[0], totals[2]), 1.3))
    for k, total in enumerate(totals):
        d.note(k, total, words("<b>", tenth(total), "</b>"), INK, yanchor="bottom", yshift=3)
    d.layout["barmode"] = "stack"
    d.layout["xaxis"] = axis("", range=[-0.55, 3.55], tickvals=[0, 1, 2, 3], ticktext=["price<br>shock,<br>memory", "price<br>shock,<br>trust", "new<br>target,<br>memory", "new<br>target,<br>trust"], showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Cumulative shortfall (percentage-point years)", range=[0, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20, "b": 78}
    d.note(
        3.5,
        top,
        "each part of a bar is one year,<br>and the pale part is all later years",
        QUIET,
        xanchor="right",
        yanchor="top",
        yshift=-3,
    )
    told = words(
        "After the price shock, the cumulative shortfall is ", point_years(totals[0]), " when people have memory, and ", tenth(totals[1]), " when they trust the bank. After a target that is ",
        d.now("fall"), " points lower, it is ", tenth(totals[2]), " with memory, and 0 with trust.",
    )  # fmt: skip
    calm, old = typed(R), d.now("target + fall")
    first = words(" The bank announces ", calc("+", R, old), " percent under the old target. In year 1 of the new one, it needs ", d.now(f"{calm} + target + fall + m high", year=1), " percent with memory, and only ", d.now(f"{calm} + target"), " percent with trust.")  # fmt: skip
    still = (
        "Why is one bar missing? Then make prices answer more quickly to the gap: move v. Which bars become shorter?"
    )
    return d.finish(
        words("What trust is worth in ", d.place()),
        d.story([], [], "", [], if_positive(when("any", 1, -1), words(told, first), words(told, " ", still))),
        d.sliders(letters),
        [],
        "memory: π = past π + v x + e &nbsp; trust: π = target + v x + e",
    )


def rate_path_graph(name: str, now: dict[str, float], trust: bool = False) -> Graph:
    """The rate of the bank in each year. A switch holds it at zero."""
    calm = not now["e"] and not now["a"] and now["target"] == now["past π"]
    numbers = {i: now[i] for i in ("e", "a", "years of a", "m", "v", "target", "b", "past π")}
    numbers |= {"zero limit": 0.0} | ({"e": FUEL} if calm else {})
    if numbers["b"] < 0.05:
        raise ValueError(f"b cannot be {numbers['b']:g} here. {Answers.limits['b'][2]}")
    if numbers["m"] < 0:
        raise ValueError(AWAY)
    r, waits = typed(R), "target" if trust else "past π"
    rows = [
        f"wants = (a − b m ({waits} + e − target)) / (1 + b m v)",
        f"asks = {r} + {waits} + (a − wants) / b",
        "gap = wants − zero limit × b × max(0, −asks)",
        f"π = {waits} + v × gap + e",
        "i = asks + zero limit × max(0, −asks)",
        f"R = i − {waits}",
    ]
    m = _answers(name, numbers, rows, meaning={"i": "rate of the bank", "R": "real interest rate"}, limits={"m": (0, None, AWAY)})
    d = Drawing(m, plan=_plan("e", "a", "target"))
    letters = ["zero limit", "e", "a", "years of a", "m", "v", *(["target"] if now["target"] != now["past π"] else [])]
    held = d.now("zero limit")
    falls = calc("-", -10, d.now("π", year=10))  # positive when prices fall faster and faster
    n = if_positive(falls, calc("least", 10, calc("most", 4, calc("+", d.now("years of a"), 2))), 10)
    years = list(range(11))
    rate, real, prices, gaps = (d.years(n, i) for i in ("i", "R", "π", "gap"))
    lowest = calc("min", d.years(10, "asks"))
    below = calc("-", -0.005, lowest)
    ends = [-0.2, calc("+", n, 0.2)]
    for k, (panel, paths) in enumerate((("", (real, rate)), ("2", (gaps, prices)))):
        olds = [d.years(10, i, start=True) for i in (("R", "i") if not k else ("gap", "π"))]
        both = [calc("most", calc("max", p), calc("max", o)) for p, o in zip(paths, olds, strict=True)], [calc("least", calc("min", p), calc("min", o)) for p, o in zip(paths, olds, strict=True)]  # fmt: skip
        top = level(5, calc("*", calc("most", *both[0]), 1.5))
        least = calc("least", *both[1])
        low = if_positive(calc("-", minus(least), SMALL), minus(level(1.5, calc("*", minus(least), 1.15))), -1)
        title = "Interest rates (percent)" if not k else "Inflation π and gap x (percent)"
        more = {"anchor": "y2"} if k else {}
        d.layout["xaxis" + panel] = axis("Year", range=ends, dtick=if_positive(falls, 1, 2), zeroline=False, **more)
        d.layout["yaxis" + panel] = axis(title, range=[low, top], zerolinewidth=1.6, **({"anchor": "x2"} if k else {}))
        said = (("rate of the bank, i", INK), ("real rate, R", BLUE)) if not k else (("inflation, π", INK), ("output gap, x", GAP))  # fmt: skip
        for row, (text, color) in enumerate(said):
            d.note(ends[1], top, text, color, panel, xanchor="right", yanchor="top", yshift=-3 - 18 * row)
        if not k:
            base = {"type": "scatter", "mode": "lines", "hoverinfo": "skip"}
            d.data.append(base | {"x": [ends[0], ends[1], ends[1], ends[0]], "y": [0, 0, low, low], "fill": "toself", "fillcolor": "rgba(120,120,120,0.16)", "line": {"width": 0}})  # fmt: skip
            d.note(ends[0], low, "below zero", QUIET, xanchor="left", yanchor="bottom", xshift=5, yshift=3)  # fmt: skip
    d.timed = True
    for letter, now_, color, panel in (("R", real, BLUE, ""), ("i", rate, INK, ""), ("gap", gaps, GAP, "2"), ("π", prices, INK, "2")):  # fmt: skip
        d.old(years, d.years(10, letter, start=True), now_, color, "year %{x}: %{y:.3~g} percent", panel)
    d.line(years, real, BLUE, "year %{x}<br>real rate: %{y:.3~g} percent", width=2, **POINTS)
    d.line(years, rate, INK, "year %{x}<br>rate of the bank: %{y:.3~g} percent", **POINTS)
    d.line(years, gaps, GAP, "year %{x}<br>gap: %{y:.3~g} percent", panel="2", **POINTS)
    d.line(years, prices, INK, "year %{x}<br>inflation: %{y:.3~g} percent", panel="2", **POINTS)
    d.two_panels()
    d.layout["margin"] |= {"r": 20}

    def three(source: str) -> dict:
        return words(*(p for y in (1, 2) for p in (d.now(source, year=y), ", ")), "and ", d.now(source, year=3))

    goes = words("In the first three years, the rate of the bank is ", three("i"), " percent, and inflation is ", three("π"), " percent.")  # fmt: skip
    count = calc("sum", calc("above", 0, calc("+", d.years(10, "asks"), 0.005)))
    asks = words(" In ", count, if_positive(calc("-", count, 1), " years", " year"), ", the rule asks for a rate below zero, down to ", tenth(lowest), " percent. A real bank stops near zero, because people would keep cash. Now hold the rate at zero.")  # fmt: skip
    # At a rate of zero, the real rate is minus the inflation of last year. Below −2 percent, it is above the normal rate,
    # so prices fall faster each year. Above −2 percent, the island comes back. This border depends on nothing else.
    lasting = calc("most", 10, d.now("years of a"))
    trap = -1 if trust else calc("-", -R + SMALL, d.now("π", year=lasting))
    stuck = if_positive(
        trap,
        words(
            " The bank would like to go below zero, but it cannot. ",
            if_positive(
                calc("-", -R - SMALL, d.now("π", year=lasting)),
                f"Inflation falls below −{R:g} percent, so a loan costs more than normal even at a rate of zero. Prices fall faster and faster, and the island does not come back by itself.",
                f"Inflation falls to −{R:g} percent and stays there, so it never comes back to the target.",
            ),
        ),
        words(" The bank would like to go below zero, but it cannot. Its help is too small for a while, and the island still comes back. After ten years, inflation is ", calc("last", prices), " percent."),
    )  # fmt: skip
    fine = if_positive(held, " The rule never asks for less than zero, so the limit changes nothing.", "")
    told = words(goes, if_positive(below, if_positive(held, stuck, asks), fine))
    still = words(
        if_positive(
            calc("-", d.now("i", year=2), calc("+", d.now("i", year=1), 0.005)),
            "How long does the rate still go up, although the shock is over?",
            words("The shock is over after year 1. In year 2, is the rate already back at ", calc("+", R, d.now("target")), " percent?"),
        ),
        " Then try a terrible year: move e to 0 and a to −10.",
    )  # fmt: skip
    if numbers["a"] or not numbers["e"]:
        still = "Compare the two rates in the left picture. When are loans really cheaper than normal, and when are they more expensive? Then try a terrible year, with a = −10."  # fmt: skip
    return d.finish(
        words("The rate of the central bank in ", d.place()),
        d.story([], [], "", [], if_positive(calc("most", below, when("any", 1, -1)), told, words(told, " ", still))),
        d.sliders(letters),
        [],
        f"i = {r} + {waits} + m (π − target)",
    )


def loop_graph(m: Model, plan: dict) -> Graph:
    """The gap and inflation in one picture, with one point for each year."""
    n = 14
    d = Drawing(m, plan=plan, year=n)
    letters = _in_order(d, ["a", "years of a", "e", "m", "v", "target"])
    x, p = d.years(n, "x"), d.years(n, "π")
    past = d.years(CLOCK, "x"), d.years(CLOCK, "π")
    was_x, was_p = d.years(n, "x", start=True), d.years(n, "π", start=True)
    wide = level(3, calc("*", calc("most", calc("max", calc("size", x)), calc("max", calc("size", was_x))), 1.35))
    top = calc("+", level(1, calc("*", calc("-", calc("most", calc("max", p), calc("max", was_p)), d.now("target")), 1.4)), d.now("target"))  # fmt: skip
    low = calc("-", d.now("target"), level(1, calc("*", calc("-", d.now("target"), calc("least", calc("min", p), calc("min", was_p))), 1.4)))  # fmt: skip
    d.line([minus(wide), wide], [d.now("target")] * 2, QUIET, "", width=1.4, dash="dot")
    d.timed = True
    d.old(was_x, was_p, (x, p), BLUE)
    d.line(x, p, GRAY, "", width=1.6)
    d.data[-1]["hoverinfo"] = "skip"
    first = ["0", "1", "2", "3", "4", "5", *[""] * (n - 5)]
    d.line(*past, BLUE, "gap: %{x:.3~g} percent<br>inflation: %{y:.3~g} percent", mode="lines+markers+text", marker={"size": 9}, text=first, textposition="middle left", textfont={"size": 14, "color": INK}, cliponaxis=False)  # fmt: skip
    d.dot(d.now("x", year=CLOCK), d.now("π", year=CLOCK), color=ALONG, hover=words("year ", CLOCK, "<br>gap: ", d.now("x", year=CLOCK), "<br>inflation: ", d.now("π", year=CLOCK)))  # fmt: skip
    d.layout["xaxis"] = axis("Output gap, x (percent)", range=[minus(wide), wide], zerolinewidth=1.6)
    d.layout["yaxis"] = axis("Inflation, π (percent)", range=[low, top])
    d.layout["margin"] |= {"r": 20}
    d.note(wide, d.now("target"), "target", QUIET, xanchor="right", yanchor="bottom", xshift=-4, yshift=2)
    here = words("Year ", CLOCK, ": the gap is ", tenth(d.now("x", year=CLOCK)), " percent, and inflation is ", tenth(d.now("π", year=CLOCK)), " percent. ")  # fmt: skip
    bad, good = (calc("sum", calc(do, x, 0)) for do in ("least", "most"))
    both = words(
        "All bad years together: ", tenth(bad), " percent. All good years together: ", tenth(good), " percent."
    )
    goal = d.now("target")
    end = if_positive(calc("size", d.now("a")), d.now("years of a"), 1) if {"a", "years of a"} <= set(d.now_numbers) else 1  # the last year with a shock
    away = [calc("size", calc("-", d.now("π", year=t), goal)) for t in (end, n)]
    rests = calc("+", calc("size", d.now("x", year=calc("+", end, 1))), calc("size", calc("-", d.now("π", year=calc("+", end, 1)), goal)))  # fmt: skip
    new = calc("size", calc("-", d.now("past π"), goal)) if "past π" in d.now_numbers else 0
    ask = if_positive(
        calc("size", d.now("a")) if "a" in d.now_numbers else 0,
        "Why does the island not go back on the same way? Then press Play.",
        words("After year 1, the island walks ", if_positive(new, "to the new target", "back"), " along one straight line. Which one is it?"),
    )  # fmt: skip
    ask = if_positive(calc("least", calc("-", away[1], 0.001), calc("-", calc("+", away[1], 0.001), away[0])), "Why does nothing bring inflation to the target?", ask)
    ask = if_positive(calc("-", 1e-6, rests), "After so short a time, the gap is zero and inflation is on its target. Why so fast?", ask)
    still = words("Follow the numbers of the years. ", ask)
    more = words(m._runs(d), m._below(d, " "))
    return d.finish(
        words("The path of ", d.place()),
        d.story([], [], "", [], words(here, if_positive(m._away(d), "", both), more, if_positive(when("any", 1, -1), "", words(" ", still)))),
        d.sliders(letters),
        [],
        "one point for each year, from year 0 to year 14",
        clock={"last": n, "unit": "year", "pace": 700},
        height=430,
    )
