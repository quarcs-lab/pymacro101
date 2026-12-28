"""What stands behind the interest rate of the central bank: strict and loose banks, who fills a gap, late help, and the limit at zero."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import BLUE, GRAY, INK, QUIET, axis
from pymacro101._model import Model
from pymacro101._say import minus, output, tenth
from pymacro101._words import typed
from pymacro101.models.buyers import HALF
from pymacro101.models.curvesteps import room_steps

PALE = "#b9c6d8"
ZERO = "People would keep cash, and nobody would lend. A few central banks went a little below zero, but this model stops at zero."
EXPECTED = "expected inflation"
SMALL = 0.0005


class Bank(Model):
    """One year of the central bank. The numbers are those of pm.policy()."""

    speak = "level"
    keywords = ("i", "expected π", "a", "b", "r")
    arguments = {"expected π": "inflation"}
    limits = {"i": (0, None, ZERO), "years of a": (1, 4, "The picture has room for four years of the shock.")}
    whole = ("delay", "years of a")
    meaning = {
        "i": "interest rate of the central bank",
        "expected π": EXPECTED,
        "a": "demand shock",
        "b": "interest sensitivity",
        "r": "normal real interest rate",
        "delay": "years until the help arrives",
        "years of a": "how many years the shock lasts",
        "calm": "rate of a calm year",
        "R": "real interest rate",
        "x": "output gap",
        "tools": "change of new tools",
        "families": "change of consumption",
        "room": "room of the bank",
        "needed": "rate that would close the gap",
    }
    reach = {
        "i": (0.0, 10.0),
        "expected π": (-2.0, 8.0),
        "a": (-14.0, 4.0),
        "b": (0.0, 5.0),
        "r": (0.0, 5.0),
        "delay": (0.0, 3.0),
        "years of a": (1.0, 4.0),
    }


RULES = {
    "R": "R = i - expected π",
    "x": "x = a - b (R - r)",
    "tools": f"tools = -{typed(1 - HALF)} b (R - r)",
    "families": "families = x - tools",
    "room": "room = b (r + expected π)",
    "calm": "calm = r + expected π",
    "needed": "needed = r + expected π + a / b",
}


def bank(name: str, now: dict[str, float], before: dict[str, float], rules: tuple[str, ...]) -> Bank:
    """The numbers of pm.policy() with other results, and with the distance from another year."""
    rows = [f"{i} = {typed(float(v))}" for i, v in before.items()]
    made = Bank("\n".join([*rows, *(RULES[i] for i in rules)]), name)
    new = {i: v for i, v in now.items() if v != before[i]}
    if new:
        made = made.change(**{i.replace(" ", "_"): v for i, v in new.items()})
        made.name = made.place = name
    return made


def strict_graph(name: str, rates: list[float], expected: list[float], r: float, names: list[str]) -> Graph:
    """Each rate in coins has two parts: the real rate, and the inflation that people expect. The last bar can move."""
    now = {"i": rates[-1], "expected π": expected[-1], "r": r}
    m = bank(name, now, now, ("R",))
    d, n = Drawing(m), len(rates)
    letters = ["i", "expected π", "r"]
    tops, waits = [*rates[:-1], d.now("i")], [*expected[:-1], d.now("expected π")]
    real = [*(a - b for a, b in zip(rates[:-1], expected[:-1], strict=True)), d.now("R")]
    x, rule = list(range(n)), d.now("r")
    if names[0] == "calm year":  # in a calm year, the real rate is the normal one, also when a student moves r
        tops[0], real[0] = calc("+", rule, waits[0]), rule
    was_i, was_e, was_r = d.start("i"), d.start("expected π"), d.start("R")
    d.frame([n - 1], [was_r], [real[-1]], width=0.66)
    d.frame([n - 1], [was_e], [waits[-1]], [was_r], [real[-1]], width=0.66)
    for base, tall, color, what, of in (
        (real, waits, PALE, "expected inflation", waits),
        ([0] * n, real, BLUE, "real interest rate", real),
    ):
        d.data.append(
            {
                "type": "bar",
                "x": x,
                "y": tall,
                "base": base,
                "width": 0.56,
                "marker": {"color": color},
                "customdata": of,
                "hovertemplate": f"{what}: %{{customdata:.3~g}} percent<extra></extra>",
            }
        )
    d.line([-0.5, n - 0.5], [rule, rule], INK, words("the normal real rate: ", rule, " percent"), dash="dot", width=2)
    d.old([-0.5, n - 0.5], [d.start("r")] * 2, [rule, rule], INK, words("the normal real rate: ", d.start("r"), " percent"))  # fmt: skip
    top = calc("max", [*tops, *real, was_i, was_r, 0])
    low = calc("min", [*tops, *real, was_i, was_r, 0])
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis(
        "",
        range=[-0.6, n - 0.4],
        tickvals=x,
        ticktext=[words(f"<b>{i}</b><br>i = ", t, "<br>real: ", v) for i, t, v in zip(names, tops, real, strict=True)],
        showgrid=False,
        zeroline=False,
        tickangle=0,
        tickfont={"size": 11},
    )
    high = level(6, calc("*", top, 1.3))
    d.layout["yaxis"] = axis("Percent", range=[if_positive(calc("-", minus(low), SMALL), calc("*", low, 1.15), 0), high], zerolinewidth=1.6)  # fmt: skip
    d.layout["margin"] |= {"r": 20}
    d.note(-0.56, high, "real interest rate", BLUE, xanchor="left", yanchor="top", yshift=-3)
    d.note(n - 0.44, high, "expected inflation", QUIET, xanchor="right", yanchor="top", yshift=-3)
    d.note((n - 1) / 2, high, "dotted line: the normal real rate", INK, xanchor="center", yanchor="top", yshift=-22)
    strict = calc("-", d.now("R"), rule)
    verdict = if_positive(
        calc("-", strict, SMALL),
        "It is above the normal rate, so this bank is strict: it holds spending back.",
        if_positive(
            calc("-", minus(strict), SMALL),
            "It is below the normal rate, so this bank is not strict: it helps spending.",
            "This is just the normal rate, so this bank is not strict, whatever its rate in coins is.",
        ),
    )
    who = f"In the bar “{names[-1]}”" if n > 1 else "Here"
    said = words(f"{who}, the real rate is ", d.now("i"), " − ", if_positive(calc("+", d.now("expected π"), SMALL), d.now("expected π"), words("(", d.now("expected π"), ")")), " = ", d.now("R"), " percent. ", verdict)  # fmt: skip
    still = "Each bar is a rate i of the bank. Which bar is the highest, and which one shows the strictest bank?" if n > 2 else " Move i and expected π up together, by the same number of points. What happens to the blue part?"  # fmt: skip
    return d.finish(
        words("How strict is the central bank of ", d.place(), "?"),
        d.story([], [], "", [], if_positive(when("any", 1, -1), said, still if n > 2 else words(said, still))),
        d.sliders(letters),
        d.equation("R"),
        "the interest rate of the central bank = the real rate + the inflation that people expect",
    )


def filled_graph(name: str, now: dict[str, float]) -> Graph:
    """Families and firms when the bank waits, and when it acts."""
    calm = now["r"] + now["expected π"]
    if not now["a"] and abs(now["i"] - calm) < 1e-9:
        now = now | {"a": -2.0}  # in a calm year, there is nothing to see
    m = bank(name, now, now, ("R", "x", "tools", "families"))
    d = Drawing(m)
    letters = ["i", "a", "expected π", "b"]
    d.shift = letters
    waits = f"({typed(calm)} - expected π - r)"  # the real rate of a bank that keeps the rate of a calm year
    kept_tools, kept_x = d.now(f"-{typed(1 - HALF)} b {waits}"), d.now(f"a - b {waits}")
    kept = [calc("-", kept_x, kept_tools), kept_tools, kept_x]
    acts = [d.now("families"), d.now("tools"), d.now("x")]
    places, names = [0, 1, 2], ["families", "new tools", "<b>all together</b>"]
    for shift, tall, color, what in ((-0.2, kept, GRAY, "the bank waits"), (0.2, acts, BLUE, "the bank acts")):
        d.data.append(
            {
                "type": "bar",
                "x": [p + shift for p in places],
                "y": tall,
                "width": 0.36,
                "marker": {"color": color},
                "text": [words(tenth(v)) for v in tall],
                "textposition": "outside",
                "cliponaxis": False,
                "hovertemplate": f"{what}: %{{y:.2~f}} percent of potential output<extra></extra>",
            }
        )
    most = calc("max", calc("size", [*kept, *acts]))
    size = level(3, calc("*", most, 1.5))
    d.layout["xaxis"] = axis("", range=[-0.6, 2.6], tickvals=places, ticktext=names, showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Change from a calm year (percent)", range=[minus(size), size], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    d.note(-0.55, size, f"the bank waits: i = {typed(calm)}", QUIET, xanchor="left", yanchor="top", yshift=-3)
    d.note(-0.55, size, words("the bank acts: i = ", d.now("i")), BLUE, xanchor="left", yanchor="top", yshift=-20)
    bought = words("Families buy ", tenth(calc("+", 60, d.now("families"))), " percent of potential output", if_positive(calc("-", calc("size", d.now("families")), 0.05), " instead of 60", ", as in a calm year"), ", and firms buy new tools for ", tenth(calc("+", 20, d.now("tools"))), if_positive(calc("-", calc("size", d.now("tools")), 0.05), " percent instead of 20.", " percent, as in a calm year."), if_positive(calc("-", -1e-9, calc("+", 20, d.now("tools"))), " But this cannot happen: firms cannot buy less than nothing. The rule is good for small changes only.", ""))  # fmt: skip
    closed = calc("*", calc("above", 0.05, calc("size", d.now("x"))), calc("above", calc("size", d.now("a")), 0.05))
    same = if_positive(
        closed,
        " The gap is closed, but the island is not the old one: which part is smaller than in a calm year, and which one is larger?",
        "",
    )
    gap = now["a"] - now["b"] * (now["i"] - calm)
    still = " Move i until all together is zero. Who fills the hole?"
    if now["a"] >= 0:  # the hole comes from the bank itself
        still = " The rate is too high for this year. Move i until all together is zero. " + ("Who buys less than in a calm year then?" if now["a"] else "Is any part still different from a calm year?")
    if now["b"] <= 0:
        still = " People do not react to the interest rate here (b = 0). Move i: which bars change?"
    elif gap > 0:
        still = " People buy too much now. Move i until all together is zero. Who buys less then?"
    elif calm + now["a"] / now["b"] < 0:  # the bank would need a rate below zero
        still = f" Move i as low as you can. How much of the {'hole' if now['a'] < 0 else 'gap'} is left?"
    said = words(output(d, d.now("x")), ". ", bought, same)
    return d.finish(
        words(if_positive(d.now("a"), "Who makes room in ", if_positive(minus(d.now("a")), "Who fills the hole in ", "Who buys more or less in ")), d.place(), "?"),
        d.story([], [], "", [], if_positive(when("any", 1, -1), said, words(said, if_positive(closed, "", still)))),
        d.sliders(letters),
        [*d.equation("R"), *d.equation("x"), *d.equation("tools")],
        "the shock comes from families, and people pass on half of each change of their income",
    )


def late_graph(name: str, now: dict[str, float]) -> Graph:
    """A shock of one or more years, and the help of the bank in time or later. Late help also ends late."""
    calm = now["r"] + now["expected π"]
    shock = now["a"] or -2.0
    best = max(0.0, calm + shock / now["b"]) if now["b"] else calm
    rate = best if abs(now["i"] - calm) < 1e-9 else now["i"]
    numbers = {"delay": 1.0, "i": rate, "a": shock, "years of a": 1.0, "b": now["b"], "r": now["r"], "expected π": now["expected π"]}
    m = bank(name, numbers, numbers, ("calm",))
    m.reach = m.reach | {"a": (-8.0, 8.0)}
    d = Drawing(m)
    letters = ["delay", "years of a", "i", "a", "b"]
    d.shift = letters
    years = list(range(8))

    def during(first: object, n: object) -> dict:
        """1 in n years, from the first one on, and 0 in all others."""
        middle = calc("+", first, calc("/", calc("-", n, 1), 2))
        return calc("above", calc("/", n, 2), calc("size", calc("-", years, middle)))

    d.timed = True

    def lines(start: object = ()) -> tuple[dict, dict, dict]:
        """The gap without help, the gap with help, and the rate of the bank."""
        n = d.now("years of a", start=start)
        helps = calc("*", during(calc("+", 1, d.now("delay", start=start)), n), d.now("i - calm", start=start))
        fear = calc("*", during(1, n), d.now("a", start=start))
        return fear, calc("-", fear, calc("*", helps, d.now("b", start=start))), calc("+", helps, d.now("calm", start=start))  # fmt: skip

    (fear, gaps, rates), (_, was_gaps, was_rates) = lines(), lines(True)
    d.line(years, fear, GRAY, "year %{x}, without help<br>output gap: %{y:.3~g}", dash="dot", width=2)
    d.old(years, was_gaps, gaps, BLUE, "year %{x}<br>output gap: %{y:.3~g}")
    d.old(years, was_rates, rates, INK, "year %{x}<br>interest rate: %{y:.3~g} percent", "2")
    d.line(years, gaps, BLUE, "year %{x}<br>output gap: %{y:.3~g}", mode="lines+markers", marker={"size": 9})
    size = level(3, calc("*", calc("max", calc("size", [calc("max", calc("size", gaps)), calc("max", calc("size", was_gaps)), d.now("a")])), 1.3))
    d.line(years, rates, INK, "year %{x}<br>interest rate: %{y:.3~g} percent", panel="2", mode="lines+markers", marker={"size": 8}, width=2.2)  # fmt: skip
    last = level(5, calc("+", d.now("delay"), d.now("years of a")))
    ends = [-0.3, calc("+", last, 0.3)]
    d.layout["xaxis"] = axis("Year", range=ends, tickvals=years)
    d.layout["yaxis"] = axis("Output gap, x (percent)", range=[minus(size), size], zerolinewidth=1.6)
    d.layout["xaxis2"] = axis("Year", range=ends, tickvals=years, anchor="y2")
    high = level(6, calc("*", calc("most", calc("max", rates), calc("max", was_rates)), 1.2))
    d.layout["yaxis2"] = axis("Interest rate, i (percent)", range=[0, high], anchor="x2")
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    d.note(calc("+", last, 0.2), minus(size), "dotted: without help", QUIET, xanchor="right", yanchor="bottom", yshift=4)
    d.note(calc("+", last, 0.2), size, "with help", BLUE, xanchor="right", yanchor="top", yshift=-4)
    all_gaps, alone = calc("sum", calc("size", gaps)), calc("*", calc("size", d.now("a")), d.now("years of a"))
    late = d.now("delay")
    in_time = calc("-", 0.5, late)
    year = calc("+", 1, late)
    later = d.now("b (calm - i)")
    told = if_positive(
        in_time,
        words("The help arrives in the year of the shock, and the gap of this year is ", d.now("a - b (i - calm)"), " percent."),
        words("The shock is over after year 1, but the help arrives in year ", year, ". It makes a new gap of ", later, " percent."),
    )  # fmt: skip
    n = d.now("years of a")
    first, end = calc("+", calc("most", n, late), 1), calc("+", n, late)  # the years in which the help comes without a shock
    longer = if_positive(
        in_time,
        words("The help arrives in the first year of the shock and lasts as long, so the gap of these ", n, " years is ", d.now("a - b (i - calm)"), " percent."),
        words("The shock lasts ", n, " years. The help comes ", late, if_positive(calc("-", late, 1), " years", " year"), " late, and it also ends late. So it makes a new gap of ", later, " percent in ", if_positive(calc("-", end, first), words("years ", first, " to ", end), words("year ", end)), "."),
    )  # fmt: skip
    told = if_positive(calc("-", n, 1.5), longer, told)
    told = if_positive(calc("-", SMALL, calc("size", d.now("i - calm"))), "The bank keeps the rate of a calm year, so no help comes.", told)
    acts, shock_now = calc("-", calc("size", d.now("i - calm")), SMALL), calc("size", d.now("a"))
    none = if_positive(acts, words("There is no shock, but the bank moves its rate in year ", year, ". This makes a gap of ", later, " percent", if_positive(calc("-", n, 1.5), words(" for ", n, " years"), ""), "."), "There is no shock, and the bank keeps the rate of a calm year.")
    deaf = calc("-", 1e-9, d.now("b"))
    told = if_positive(deaf, "People do not react to the interest rate here (b = 0), so the bank cannot help.", if_positive(shock_now, told, none))
    wrong = if_positive(calc("-", calc("*", d.now("calm - i"), d.now("a")), SMALL), " But this rate goes the wrong way: in a year that is too good, the bank has to raise its rate, and in a bad year, it has to lower it.", "")  # fmt: skip
    told = words(told, if_positive(deaf, "", wrong))
    sums = words(" Without their signs, all gaps together are ", tenth(all_gaps), " percent, and ", tenth(alone), " percent without any help.")  # fmt: skip
    still = " Would it be better to do nothing? Move delay to 0, and then to 2. Then let the shock last 3 years."
    if now["b"] <= 0 or abs(rate - calm) < 1e-9:  # at the start, the bank changes nothing
        still = " Move i. Does the gap become smaller?"
    return d.finish(
        words("Help that comes late in ", d.place()),
        d.story([], [], "", [], if_positive(when("any", 1, -1), words(told, sums), words(told, sums, still))),
        d.sliders(letters),
        [],
        "x = a − b × (i − rate of a calm year)",
    )


def room_graph(name: str, now: dict[str, float]) -> Graph:
    """How close to zero the bank can bring the gap after small and large shocks."""
    if now["b"] <= 0:
        raise ValueError(
            "With b = 0, the interest rate moves nothing, so the bank has no room at all. Choose a larger b."
        )
    calm = now | {"a": 0.0}
    m = bank(name, now, calm | {"a": now["a"]}, ("room", "needed"))
    m.limits = m.limits | {"b": (0.05, None, "With b = 0, the interest rate moves nothing.")}
    d = Drawing(m)
    letters = ["a", "expected π", "b", "r"]
    d.shift = ["expected π", "b", "r"]
    a, room = d.now("a"), d.now("room")
    left = minus(level(16, calc("*", calc("most", calc("size", a), room), 1.15)))
    right = level(6, calc("*", a, 1.15))
    old, edge = d.start("room"), minus(room)

    def best(shock: object, space: object) -> dict:
        return calc("least", 0, calc("+", shock, space))

    low = calc("least", -6, calc("*", best(left, calc("least", room, old)), 1.05))
    d.data.append(
        {
            "type": "scatter",
            "mode": "lines",
            "x": [left, edge, edge, left],
            "y": [low, low, 2, 2],
            "fill": "toself",
            "fillcolor": "rgba(120,120,120,0.13)",
            "line": {"width": 0},
            "hoverinfo": "skip",
        }
    )
    before = d.old([left, minus(old), right], [best(left, old), 0, 0], ([left, edge, right], [best(left, room), 0, 0]), BLUE, "a shock of %{x:.3~g}<br>best output gap: %{y:.3~g}")  # fmt: skip
    where = calc("*", 0.5, calc("-", left, old))
    more = calc("-", old, room)
    d.old_name(before, where, best(where, old), "before", BLUE, xanchor=if_positive(more, "right", "left"), yanchor=if_positive(more, "bottom", "top"), xshift=if_positive(more, -4, 4))  # fmt: skip
    d.line([left, edge, right], [best(left, room), 0, 0], BLUE, "a shock of %{x:.3~g}<br>best output gap: %{y:.3~g}")
    here = best(a, room)
    d.dot(a, here, words("x = ", here), "bottom right", hover=words("a shock of ", a, "<br>best output gap: ", here))
    d.note(left, 2, "rate at zero", QUIET, xanchor="left", yanchor="top", xshift=5, yshift=-4)
    d.note(right, 2, "gap closed", BLUE, xanchor="right", yanchor="top", xshift=-4, yshift=-4)
    d.layout["xaxis"] = axis("Demand shock, a (percent)", range=[left, right])
    d.layout["yaxis"] = axis("Best output gap (percent)", range=[low, 2], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 24}
    room_steps(d, here, best(d.start("a"), old))
    short = calc("-", minus(calc("+", a, room)), SMALL)
    shock = calc("size", a)
    needs = words("For a shock of ", a, ", it needs a rate of ", d.now("needed"), " percent")
    calm_year = words("Without a shock, it keeps the rate of a calm year, ", d.now("needed"), " percent.")
    told = words(
        "The bank can add at most b × (r + expected π) = ", room, " percent to output. ",
        if_positive(shock, words(needs, if_positive(short, words(". It stops at zero, and a gap of ", here, " percent is left."), ", so it closes the gap.")), calm_year),
    )  # fmt: skip
    none = words(  # people expect falling prices, and even the lowest rate is a high real rate
        if_positive(minus(d.now("expected π")), "People expect falling prices, so even", "Even"), " a rate of zero is a real rate of ", minus(d.now("expected π")), " percent, above the normal one. So the bank has no room. ",
        if_positive(short, words(if_positive(shock, words("After a shock of ", a), "Even without a shock"), ", a gap of ", here, " percent is left."), words(needs, ", so it closes the gap.")),
    )  # fmt: skip
    told = if_positive(calc("-", minus(room), SMALL), none, told)
    still = " Find the largest bad shock that the bank can undo. Then let people expect no inflation: what happens to the room?"
    if abs(now["expected π"]) < 1e-9:  # they do so already
        still = " Find the largest bad shock that the bank can undo. Then let people expect more inflation: what happens to the room?"
    if now["r"] + now["expected π"] <= 0:
        still = " Let people expect more inflation: when does the bank have room?"
    return d.finish(
        words("How much can the central bank of ", d.place(), " undo?"),
        d.story([], [], "", [], if_positive(when("any", 1, -1), told, words(told, still))),
        d.sliders(letters),
        [*d.equation("room"), *d.equation("needed")],
        "best output gap = a + b × (r + expected π), and never above zero",
    )
