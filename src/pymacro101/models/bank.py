"""What stands behind the interest rate of the central bank: strict and loose banks, who fills a gap, late help, and the limit at zero."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import BLUE, GRAY, INK, QUIET, axis
from pymacro101._model import Model
from pymacro101._say import minus, output, tenth
from pymacro101._words import typed
from pymacro101.models.buyers import HALF

PALE = "#b9c6d8"
ZERO = "People would keep cash, and nobody would lend. A few central banks went a little below zero, but this model stops at zero."
EXPECTED = "expected inflation"
SMALL = 0.0005


class Bank(Model):
    """One year of the central bank. The numbers are those of pm.policy()."""

    speak = "level"
    keywords = ("i", "expected π", "a", "b", "r")
    arguments = {"expected π": "inflation"}
    limits = {"i": (0, None, ZERO)}
    whole = ("delay",)
    meaning = {
        "i": "interest rate of the central bank",
        "expected π": EXPECTED,
        "a": "demand shock",
        "b": "interest sensitivity",
        "r": "normal real interest rate",
        "delay": "years until the help arrives",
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
    d.line([-0.5, n - 0.5], [rule, rule], INK, words("the normal real rate: ", rule, " percent"), dash="dash", width=2)
    top = calc("max", [*tops, *real, 0])
    low = calc("min", [*tops, *real, 0])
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
    d.note((n - 1) / 2, high, "broken line: the normal real rate", INK, xanchor="center", yanchor="top", yshift=-22)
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
    bought = words("Families buy ", tenth(calc("+", 60, d.now("families"))), " percent of potential output instead of 60, and firms buy new tools for ", tenth(calc("+", 20, d.now("tools"))), if_positive(calc("-", calc("size", d.now("tools")), 0.05), " percent instead of 20.", " percent, as in a calm year."))  # fmt: skip
    closed = calc("*", calc("above", 0.05, calc("size", d.now("x"))), calc("above", calc("size", d.now("a")), 0.05))
    same = if_positive(
        closed,
        " The gap is closed, but the island is not the old one: which part is smaller than in a calm year, and which one is larger?",
        "",
    )
    still = " Move i until all together is zero. Who fills the hole?"
    said = words(output(d, d.now("x")), ". ", bought, same)
    return d.finish(
        words("Who fills the hole in ", d.place(), "?"),
        d.story([], [], "", [], if_positive(when("any", 1, -1), said, words(said, if_positive(closed, "", still)))),
        d.sliders(letters),
        [*d.equation("R"), *d.equation("x"), *d.equation("tools")],
        "the shock comes from families, and people pass on half of each change of their income",
    )


def late_graph(name: str, now: dict[str, float]) -> Graph:
    """A shock of one year, and the help of the bank in the same year or later."""
    calm = now["r"] + now["expected π"]
    shock = now["a"] or -2.0
    best = max(0.0, calm + shock / now["b"]) if now["b"] else calm
    rate = best if abs(now["i"] - calm) < 1e-9 else now["i"]
    numbers = {"delay": 1.0, "i": rate, "a": shock, "b": now["b"], "r": now["r"], "expected π": now["expected π"]}
    m = bank(name, numbers, numbers, ("calm",))
    m.reach = m.reach | {"a": (-8.0, 8.0)}
    d = Drawing(m)
    letters = ["delay", "i", "a", "b"]
    d.shift = letters
    years = list(range(6))

    def only(year: object) -> dict:
        """1 in this year, and 0 in all others."""
        return calc("above", 0.5, calc("size", calc("-", years, year)))

    helps = calc("*", only(calc("+", 1, d.now("delay"))), d.now("i - calm"))
    fear = calc("*", only(1), d.now("a"))
    gaps = calc("-", fear, calc("*", helps, d.now("b")))
    d.line(years, fear, GRAY, "year %{x}, without help<br>output gap: %{y:.3~g}", dash="dash", width=2)
    d.line(years, gaps, BLUE, "year %{x}<br>output gap: %{y:.3~g}", mode="lines+markers", marker={"size": 9})
    size = level(3, calc("*", calc("max", calc("size", [calc("max", calc("size", gaps)), d.now("a")])), 1.3))
    d.line(years, calc("+", helps, d.now("calm")), INK, "year %{x}<br>interest rate: %{y:.3~g} percent", panel="2", mode="lines+markers", marker={"size": 8}, width=2.2)  # fmt: skip
    ends = [-0.3, 5.3]
    d.layout["xaxis"] = axis("Year", range=ends, tickvals=years)
    d.layout["yaxis"] = axis("Output gap, x (percent)", range=[minus(size), size], zerolinewidth=1.6)
    d.layout["xaxis2"] = axis("Year", range=ends, tickvals=years, anchor="y2")
    high = level(6, calc("*", calc("most", d.now("i"), d.now("calm")), 1.2))
    d.layout["yaxis2"] = axis("Interest rate, i (percent)", range=[0, high], anchor="x2")
    d.two_panels()
    d.layout["margin"] |= {"r": 20}
    d.note(5.2, minus(size), "broken: without help", QUIET, xanchor="right", yanchor="bottom", yshift=4)
    d.note(5.2, size, "with help", BLUE, xanchor="right", yanchor="top", yshift=-4)
    all_gaps, alone = calc("sum", calc("size", gaps)), calc("size", d.now("a"))
    late = d.now("delay")
    in_time = calc("-", 0.5, late)
    year = calc("+", 1, late)
    later = d.now("b (calm - i)")
    told = if_positive(
        in_time,
        words("The help arrives in the year of the shock, and the gap of this year is ", d.now("a - b (i - calm)"), " percent."),
        words("The shock is over after year 1, but the help arrives in year ", year, ". It makes a new gap of ", later, " percent."),
    )  # fmt: skip
    sums = words(" All gaps together are ", tenth(all_gaps), " percent. Without any help, they are ", tenth(alone), ".")
    still = " Would it be better to do nothing? Move delay to 0, and then to 2."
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

    low = calc("least", -6, calc("*", best(left, room), 1.05))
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
    d.line([left, minus(old), right], [best(left, old), 0, 0], GRAY, dash="dash", width=2, visible=when(d.shift, True, False))  # fmt: skip
    d.line([left, edge, right], [best(left, room), 0, 0], BLUE, "a shock of %{x:.3~g}<br>best output gap: %{y:.3~g}")
    here = best(a, room)
    d.dot(a, here, words("x = ", here), "bottom right", hover=words("a shock of ", a, "<br>best output gap: ", here))
    d.note(left, 2, "rate at zero", QUIET, xanchor="left", yanchor="top", xshift=5, yshift=-4)
    d.note(right, 2, "gap closed", BLUE, xanchor="right", yanchor="top", xshift=-4, yshift=-4)
    d.layout["xaxis"] = axis("Demand shock, a (percent)", range=[left, right])
    d.layout["yaxis"] = axis("Best output gap (percent)", range=[low, 2], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 24}
    short = calc("-", minus(calc("+", a, room)), SMALL)
    told = words(
        "The bank can add at most b × (r + expected π) = ", room, " percent to output. For a shock of ", a, ", it needs a rate of ", d.now("needed"), " percent",
        if_positive(short, words(". It stops at zero, and a gap of ", here, " percent is left."), ", so it closes the gap."),
    )  # fmt: skip
    still = " Find the largest bad shock that the bank can undo. Then let people expect no inflation: what happens to the room?"
    return d.finish(
        words("How much can the central bank of ", d.place(), " undo?"),
        d.story([], [], "", [], if_positive(when("any", 1, -1), told, words(told, still))),
        d.sliders(letters),
        [*d.equation("room"), *d.equation("needed")],
        "best output gap = a + b × (r + expected π), and never above zero",
    )
