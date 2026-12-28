"""Side graphs of pm.currency(): haircuts, a coin that jumps, three goals, the notes in a box, and debt in notes."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import minus, percent, tenth
from pymacro101._words import typed
from pymacro101.models.curvesteps import ways_steps
from pymacro101.models.island import bars
from pymacro101.models.prices import _ask

TAKES = 2.0  # baskets of fish that a family needs in a week
VALUE = 100.0  # notes for one coin, when prices are the same on both sides
CALM, NOTES, LOST = (
    14.0,
    14.0,
    70.0,
)  # the box in year 0, in units: what comes in, what it holds, what a double price takes
LONG = 20  # years of the box
FULL = 0.75  # the debt above which nervous lenders make it climb, without a primary deficit
SMALL = 0.0005
PERCENT = {"tickformat": "~%"}


class Pier(Model):
    """The numbers of pm.currency() with other questions."""

    speak = "level"
    positive = ("cuts", "E", "fish", "foreign fish")
    whole = ("years",)
    parts = ("speed",)
    switches = {
        "aim": ("the bank with a flexible coin keeps its own rate", "it chooses the rate that brings normal output")
    }
    limits = {
        "years": (0, 10, "It is a number of years."),
        "foreign i": (0, None, "People would keep cash, because cash pays 0."),
        "own i": (0, None, "People would keep cash, because cash pays 0."),
        "part": (0, 1, "It is a part of the debt. For 20 percent, write 0.2."),
        "debt": (0, 3, "It is a part of the output of one year. For 50 percent, write 0.5."),
        "speed": (0, 0.2, "Here, prices on the island rise at least as fast as abroad."),
        "box": (0, 200, "A box cannot hold less than nothing."),
        "haircuts": (0, 20, "It is a number of haircuts."),
        "lost": (0, 300, "It is a number of units."),
    }
    meaning = {
        "fish": "baskets that a worker of the island makes in a week",
        "foreign fish": "baskets that a worker abroad earns in a week",
        "cuts": "haircuts that a barber gives in a week, in both countries",
        "haircuts": "haircuts on the shopping list",
        "foreign i": "interest rate abroad",
        "own i": "interest rate of the island",
        "years": "years with these two rates",
        "R": "real interest rate of the island",
        "foreign R": "real interest rate abroad",
        "a": "shock at home",
        "loans": "what one point of interest takes away through loans",
        "trade": "what it takes away through trade, when the coin moves",
        "aim": "the bank with a flexible coin aims at normal output",
        "speed": "how much faster prices rise than abroad, as a part of one",
        "calm": "net exports in a calm year, in units",
        "lost": "net exports lost when the island is twice as expensive, in units",
        "box": "notes in the box at the start, in units",
        "E": "value of a coin in notes",
        "part": "part of the debt that is in notes",
        "debt": "public debt before, as a part of output",
    }
    reach = {
        "fish": (0.5, 24.0),
        "foreign fish": (1.0, 40.0),
        "cuts": (5.0, 40.0),
        "haircuts": (0.0, 10.0),
        "foreign i": (0.0, 10.0),
        "own i": (0.0, 10.0),
        "years": (0.0, 10.0),
        "R": (-2.0, 8.0),
        "foreign R": (-2.0, 8.0),
        "a": (-6.0, 6.0),
        "loans": (0.0, 5.0),
        "trade": (0.0, 5.0),
        "speed": (0.0, 0.1),
        "calm": (-20.0, 40.0),
        "lost": (0.0, 140.0),
        "box": (0.0, 100.0),
        "E": (20.0, 180.0),
        "part": (0.0, 1.0),
        "debt": (0.0, 1.5),
    }


def _side(name: str, numbers: dict[str, float], rows: list[str]) -> Pier:
    return Pier("\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows]), name)


def _points(x: object) -> dict:
    """1 point, 1.5 points"""
    size = tenth(calc("size", x))
    return words(size, if_positive(calc("size", calc("-", size, 1)), " points", " point"))


def _column(
    d: Drawing, x: int, parts: list[tuple[object, str, str, object]], top: object, unit: str, tight: bool = False, olds: list | None = None
) -> None:  # fmt: skip
    """One column of a stack. A part that is too thin for its name has it above the column. A `tight` name has two lines."""
    under: object = 0
    thin = []
    was_under: object = 0
    now_under: object = 0
    for (tall, *_), old in zip(parts, olds or [], strict=False):  # each part as it was, as a frame behind the column
        d.frame([x], [old], [tall], [was_under], [now_under], width=0.99 if tight else 0.88, visible=if_positive(calc("-", old, 1e-6), True, False))  # fmt: skip
        was_under, now_under = calc("+", was_under, old), calc("+", now_under, tall)
    for tall, text, color, said in parts:
        d.data.append({"type": "bar", "x": [x], "y": [tall], "base": [under], "width": 0.94 if tight else 0.8, "marker": {"color": color, "line": {"color": "white", "width": 2}}, "hovertemplate": words(f"{text}: ", said, f" {unit}<extra></extra>")})  # fmt: skip
        inside = calc("-", tall, calc("*", top, 0.055))
        d.note(x, calc("+", under, calc("/", tall, 2)), if_positive(inside, words(text, if_positive(calc("-", inside, calc("*", top, 0.1)), "<br>", ": ") if tight else ": ", said), ""), "white", bgcolor="rgba(0,0,0,0)")  # fmt: skip
        thin.append(if_positive(inside, "", if_positive(calc("-", tall, 1e-6), words(f"{text}: ", said), "")))
        under = calc("+", under, tall)
    d.note(x, under, words(*thin), INK, yanchor="bottom", yshift=2)


# Fish and haircuts ---------------------------------------------------------------------------------


def haircut_graph(name: str) -> Graph:
    """The bill for the same shopping list in two countries, in baskets of fish."""
    numbers = {"fish": 4, "foreign fish": 24, "cuts": 20, "haircuts": 5}
    rows = ["here = haircuts × fish / cuts", "there = haircuts × foreign fish / cuts", f"level = ({TAKES:g} + here) / ({TAKES:g} + there)"]  # fmt: skip
    d = Drawing(_side(name, numbers, rows))
    here, there = d.now("here"), d.now("there")
    top = level(9, calc("*", calc("+", calc("most", here, there), TAKES), 1.15))
    for x, cost, old in ((0, here, d.start("here")), (1, there, d.start("there"))):
        parts = [(TAKES, "fish", BLUE, TAKES), (cost, "haircuts", ALONG, tenth(cost))]
        _column(d, x, parts, top, "baskets of fish", olds=[TAKES, old])
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("", range=[-0.55, 1.55], tickvals=[0, 1], ticktext=[words("on ", d.place()), "abroad"], showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Price of the list (baskets of fish)", range=[0, top])
    d.layout["margin"] |= {"r": 20, "b": 40}
    ratio = d.now("level")
    told = words(
        "A haircut costs ", d.now("fish / cuts"), " baskets of fish on ", d.place(), " and ", d.now("foreign fish / cuts"), " abroad. ",
        "The whole list costs ", tenth(calc("+", here, TAKES)), " and ", tenth(calc("+", there, TAKES)), " baskets, so the real exchange rate is ", ratio, ": ",
        if_positive(calc("-", 0.995, ratio), words("life on the island costs ", calc("round", percent(ratio)), " percent of life abroad."), if_positive(calc("-", ratio, 1.005), words("life on the island costs ", calc("round", percent(calc("-", ratio, 1))), " percent more than life abroad."), "life costs the same on both sides.")),
    )  # fmt: skip
    still = "The island gets better boats: move fish up. What happens to the price of a haircut, although the barber works as before?"  # fmt: skip
    d.source = "Fish can travel, so it costs the same on both sides. A haircut cannot, and a barber earns as much as the other workers of the same country."  # fmt: skip
    return d.finish(
        words("Fish travels, and a haircut does not: ", d.place(), " and abroad"),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["fish", "foreign fish", "haircuts", "cuts"]),
        [],
        f"the same shopping list: {TAKES:g} baskets of fish and some haircuts",
        height=420,
    )


# The coin over the years ---------------------------------------------------------------------------


def jump_graph(name: str, now: dict[str, float]) -> Graph:
    """A coin falls or rises at once, and then it moves back to the value that the prices ask for."""
    # interest that only pays for faster prices at home does not move the coin, so it is taken away
    extra = now["π"] - now["foreign π"]
    own, abroad = now["own i"] - extra, now["foreign i"]
    own, abroad = max(0.0, own), abroad + max(0.0, -own)
    same = abs(abroad - own) < 1e-9
    numbers = {"foreign i": abroad + (1 if same else 0), "own i": own, "years": 5}
    value = round(now["normal E"], 6)
    calm = f"{typed(value)} × ((1 + own i / 100) / (1 + foreign i / 100))"
    d = Drawing(_side(name, numbers, [f"E = {calm}^years"]))
    path = f"{calm}^(years − t)"
    years, first, end = d.now("years"), d.now("E"), 12

    def along(**more) -> tuple[dict, dict]:
        n = {"n": 30, "even": True}
        last = d.start("years") if more else years
        return d.sweep("t", 0, last, "t", **n), d.sweep("t", 0, last, path, **n, **more)

    d.line([-2, 0], [value, value], BLUE, "before the news<br>%{y:.4~g} notes")
    d.line([0, 0], [value, first], BLUE, width=1.6, dash="dot")
    old = along(start=True)
    d.timed = True
    d.old(*old, along(), BLUE, "year %{x:.1f}<br>%{y:.2f} notes")
    d.line(*along(), BLUE, "year %{x:.1f}<br>%{y:.2f} notes")
    d.line([years, end], [value, value], BLUE, "after these years<br>%{y:.4~g} notes")
    d.old_dot(0, d.start("E"), (0, first), ALONG, words("today: ", d.start("E"), " notes"))
    d.dot(0, first, color=ALONG, hover=words("today: ", first, " notes"))
    lower = calc("-", value, first)
    d.note(0, first, words("today: ", first), ALONG, xanchor="left", xshift=9, yanchor=if_positive(lower, "top", "bottom"), yshift=if_positive(lower, -4, 4))  # fmt: skip
    away = level(0.08 * value, calc("*", calc("most", calc("size", lower), calc("size", calc("-", value, d.start("E")))), 1.25))
    d.layout["xaxis"] = axis("Years after the news", range=[-2, end], dtick=2)
    d.layout["yaxis"] = axis("Value of a coin (notes)", range=[calc("-", value, away), calc("+", value, away)])
    d.layout["margin"] |= {"r": 20}
    save, gives = d.now("100 × (1 + own i / 100)"), d.now("100 × (1 + foreign i / 100)")
    next_ = d.now(path, at={"t": 1})
    back = calc("/", calc("*", first, gives), next_)
    gap = calc("-", d.now("foreign i"), d.now("own i"))
    differ = calc("-", calc("size", gap), SMALL)
    long = calc("-", years, 0.5)
    told = if_positive(
        differ,
        if_positive(
            long,
            words(
                "The interest rate abroad is ", _points(gap), if_positive(gap, " higher", " lower"),
                if_positive(calc("-", years, 1.5), words(" for ", years, " years"), " for one year"), ", so the coin ",
                if_positive(gap, "falls", "rises"), " at once from ", value, " to ", first, " notes. Then it ", if_positive(gap, "climbs", "slides"), " back. ",
                "A saver with 100 coins has ", save, " coins after one year at home, and ", back, " with notes from abroad. So nobody has to run.",
            ),
            words("Nobody expects the difference to last, so the coin stays at ", value, " notes."),
        ),
        words("The two interest rates are equal, so the coin stays at ", value, " notes."),
    )  # fmt: skip
    still = "Which slider makes the jump larger? Then make the rate of the island higher than the one abroad."
    d.source = "Prices rise equally fast on both sides here, so they ask for the same value of the coin before and after."
    if abs(extra) > 1e-9:
        d.source += " A part of the interest that only pays for faster prices would not move the coin. So it is left out here."
    return d.finish(
        words("The coin of ", d.place(), " jumps, and then it moves back"),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["foreign i", "own i", "years"]),
        [],
        "own i = foreign i − the yearly rise of the coin that people expect",
        height=410,
    )


# What a coin that moves does to spending -----------------------------------------------------------


def ways_graph(name: str, now: dict[str, float]) -> Graph:
    """Two lines of spending: the coin stands still, or it moves with the interest rate."""
    r = now["r"]
    numbers = {"R": now["R"] if abs(now["R"] - r) > 1e-9 else r + 1, "loans": now["loans"], "trade": now["trade"]}
    rows = [f"still = 0 − loans × (R − {typed(r)})", f"moves = 0 − (loans + trade) × (R − {typed(r)})"]
    d = Drawing(_side(name, numbers, rows))
    low, high = -2.0, 8.0
    for text, letter, color in (("the coin stands still", "still", INK), ("the coin moves", "moves", BLUE)):
        ends, was_ends = ([d.now(_right(rows, letter), at={"R": v}, start=s) for v in (low, high)] for s in ((), True))
        d.old(was_ends, [low, high], (ends, [low, high]), color, f"{text}<br>x = %{{x:.3~g}}<br>real rate = %{{y:.3~g}}")
        d.line(ends, [low, high], color, f"{text}<br>x = %{{x:.3~g}}<br>real rate = %{{y:.3~g}}")
        d.old_dot(d.start(letter), d.start("R"), (d.now(letter), d.now("R")), color, words("x = ", d.start(letter)))
        d.dot(d.now(letter), d.now("R"), color=color, hover=words(f"{text}: x = ", d.now(letter)))
    d.line([-60, 60], [d.now("R")] * 2, GRAY, width=1.4, dash="dot")
    wide = level(14, calc("most", calc("*", d.now("loans + trade"), 4.4), calc("*", calc("size", d.now("moves")), 1.08)))
    d.layout["xaxis"] = axis("Output gap, x (percent)", range=[minus(wide), wide], zerolinewidth=1.6)
    d.layout["yaxis"] = axis("Real interest rate, R (percent)", range=[low, high + 0.6])
    d.layout["margin"] |= {"r": 20, "t": 44}
    at = {"xref": "paper", "yref": "paper", "xanchor": "left", "yanchor": "bottom"}
    d.note(0, 1, words("the coin moves: b = ", d.now("loans + trade")), BLUE, **at, yshift=20)
    d.note(0, 1, words("the coin stands still: b = ", d.now("loans")), INK, **at, yshift=3)
    ways_steps(d)
    away, still, moves = calc("-", d.now("R"), r), d.now("still"), d.now("moves")
    more = calc("size", calc("-", moves, still))
    told = words(
        "The real rate is ", _points(away), if_positive(away, " above", " below"), " normal. Loans ",
        if_positive(away, "take away ", "add "), calc("size", still), " percent of output. ",
        if_positive(
            calc("-", d.now("trade"), 1e-9),
            words("When the coin moves too, trade ", if_positive(away, "takes away ", "adds "), more, " more, so the gap is ", moves, " and not ", still, "."),
            "Foreign buyers do not react to the coin (trade = 0), so both lines are the same.",
        ),
    )  # fmt: skip
    told = if_positive(
        calc("-", calc("size", away), SMALL), told, "At the normal rate, both lines meet and output is normal."
    )
    d.source = "The real rate abroad is normal here, and there is no shock."
    ask = (
        "A higher rate makes the coin stronger, so foreign buyers stay away. Move trade: what happens to the blue line?"
    )
    return d.finish(
        words("One point of interest on ", d.place(), ", with a coin that stands still or moves"),
        d.story([], [], "", [], _ask(told, ask)),
        d.sliders(["R", "loans", "trade"]),
        [],
        "x = a − b (R − r), and b = loans + trade when the coin moves",
        height=430,
    )


def _right(rows: list[str], letter: str) -> str:
    return next(row.split("=", 1)[1].strip() for row in rows if row.startswith(letter + " ="))


# The same news on two islands ----------------------------------------------------------------------


def choice_graph(name: str, now: dict[str, float]) -> Graph:
    """A flexible coin on the left and a fixed coin on the right: what loans, trade, and the shock do to output."""
    own = now["own i"] - now["π"]
    numbers = {"foreign R": now["foreign R"], "a": now["a"], "R": own, "aim": 0, "loans": now["loans"], "trade": now["trade"]}  # fmt: skip
    r, lowest = typed(now["r"]), typed(-now["π"])
    faster = round(now["π"] - now["foreign π"], 6)  # a fixed coin brings the interest rate of others, and not their real rate
    held = f"(foreign R − {typed(faster)})" if faster else "foreign R"
    rows = [
        # without any answer of spending to the interest rate, the bank keeps its own rate, and no rate is below zero
        f"best = (a + loans × {r} + trade × foreign R) / max(loans + trade, 0.000001)",
        f"chosen = R + aim × min(1, 1000000 × (loans + trade)) × (max({lowest}, best) − R)",
        f"loans one = 0 − loans × (chosen − {r})",
        "trade one = 0 − trade × (chosen − foreign R)",
        "gap one = a + loans one + trade one",
        f"loans two = 0 − loans × ({held} − {r})",
        "gap two = a + loans two",
    ]
    side = _side(name, numbers, rows)
    cash = "People would keep cash, because cash pays 0."
    side.limits = side.limits | {"R": (-now["π"], None, cash), "foreign R": (-now["foreign π"], None, cash)}
    d = Drawing(side)
    names = ["shock", "loans", "trade", "output<br>gap, x"]
    sides = []
    for panel, letters in (("", ("a", "loans one", "trade one", "gap one")), ("2", ("a", "loans two", "0 × a", "gap two"))):  # fmt: skip
        new, old = [d.now(i) for i in letters], [d.start(i) for i in letters]
        bars(d, names, [0] * 4, [_two(v) for v in new], [GRAY, ALONG, SHIFT, BLUE], start=([0] * 4, old), panel=panel)
        sides.append((new, old))
    every = [v for new, old in sides for v in (*new, *old)]
    size = level(3.2, calc("*", calc("most", calc("max", every), minus(calc("min", every))), 1.3))
    for panel, text in (("", "a flexible coin"), ("2", "a fixed coin")):
        d.layout["xaxis" + panel] = axis("", showgrid=False, zeroline=False, tickangle=0) | ({"anchor": "y2"} if panel else {})  # fmt: skip
        d.layout["yaxis" + panel] = axis("" if panel else "Percent of output", range=[minus(size), size], zerolinewidth=1.6) | ({"anchor": "x2"} if panel else {})  # fmt: skip
        d.note(0, size, f"<b>{text}</b>", INK, panel, xref=f"x{panel} domain", xanchor="left", yanchor="bottom", yshift=4)  # fmt: skip
    d.two_panels()
    d.layout["margin"] |= {"r": 20, "t": 34, "b": 58}
    here, abroad = d.now("chosen"), d.now("foreign R")
    move = calc("*", calc("-", here, abroad), now["c"])
    coin = if_positive(
        calc("-", calc("size", move), 0.05),
        words(
            "the coin becomes about ", tenth(calc("size", move)), " percent ", if_positive(move, "stronger", "weaker")
        ),
        "the coin keeps its value",
    )
    aims, reacts = calc("-", d.now("aim"), 0.5), calc("-", d.now("loans + trade"), 1e-6)
    limit = if_positive(
        aims,
        if_positive(reacts, if_positive(calc("-", -now["π"] - 1e-6, d.now("best")), " It announces a rate of zero, and it cannot go lower.", ""), " Nobody reacts to the interest rate, so the bank keeps its own rate."),
        "",
    )  # fmt: skip
    takes = words("the bank has to take the ", abroad, " percent from abroad. ")
    if faster:
        why = f"prices rise {typed(abs(faster))} {'point' if abs(faster) == 1 else 'points'} {'faster' if faster > 0 else 'more slowly'} than abroad"
        takes = words(f"the bank has to take the interest rate from abroad. But {why}, so its real rate is ", d.now(held), " percent. ")
    told = words(
        "With a flexible coin, the bank has a real rate of ", here, " percent, and ", coin, ".", limit, " ", _gap(sides[0][0][3]),
        " With a fixed coin, ", takes, _gap(sides[1][0][3]),
    )  # fmt: skip
    ask = (
        "Bad news from abroad: move foreign R to 3. Which island has a busy year? Put it back, and try a shock at home."
    )
    return d.finish(
        words("The same news with a flexible and with a fixed coin: ", d.place()),
        d.story([], [], "", [], _ask(told, ask)),
        d.sliders(["foreign R", "a", "R", "aim", "loans", "trade"]),
        [],
        "x = a − loans (R − r) − trade (R − foreign R). With a fixed coin, R = foreign R when prices rise equally fast.",
        height=420,
    )


def _two(x: object) -> dict:
    """Two decimals for the number on a bar: 0.67 and not 0.6667."""
    return calc("/", calc("round", calc("*", x, 100)), 100)


def _gap(x: object) -> dict:
    return if_positive(
        calc("-", x, 0.005),
        words("Its output is ", _two(x), " percent above normal."),
        if_positive(calc("-", minus(x), 0.005), words("Its output is ", _two(minus(x)), " percent below normal."), "Its output is normal."),
    )  # fmt: skip


# Three goals ---------------------------------------------------------------------------------------


def priced(d: Drawing, space: str = "") -> dict:
    """A fixed coin that is not worth what prices ask for: x holds only the coin that interest moves."""
    away = calc("-", calc("/", d.now("E"), d.now("normal E")), 1)
    seen = calc("least", calc("-", d.now("fixed"), 0.5), calc("-", calc("size", away), SMALL))
    told = lambda much, sells: f"{space}The island is now {much} than abroad, so it will sell {sells}. This graph leaves that out."  # noqa: E731  # fmt: skip
    return if_positive(seen, if_positive(away, told("more expensive", "less"), told("cheaper", "more")), "")


def goals_graph(model: Model) -> Graph:
    """A triangle. Each side joins the two goals that go together."""
    d = Drawing(model)
    fixed, free = d.now("fixed"), d.now("free")
    corners = {"coin": (0.5, 1.0), "rate": (0.0, 0.0), "border": (1.0, 0.0)}
    sides = (
        ("rate", "coin", if_positive(fixed, if_positive(free, 0, 1), 0), "limits at<br>the border", "right", -24, 0),
        ("coin", "border", if_positive(fixed, free, 0), "a fixed<br>coin", "left", 24, 0),
        ("rate", "border", if_positive(fixed, 0, free), "a flexible coin", "center", 0, 14),
    )
    for a, b, on, text, side, dx, dy in sides:
        (x0, y0), (x1, y1) = corners[a], corners[b]
        d.line([x0, x1], [y0, y1], GRAY, width=2)
        d.line([x0, x1], [y0, y1], BLUE, width=8, visible=if_positive(on, True, False))
        said = if_positive(on, words(f"<b>{text}</b>"), text)
        d.note((x0 + x1) / 2, (y0 + y1) / 2, said, if_positive(on, BLUE, QUIET), xanchor=side, xshift=dx, yshift=dy)
    held = {"coin": fixed, "border": free, "rate": if_positive(fixed, if_positive(free, 0, 1), 1)}
    names = {"coin": "a coin that keeps its value", "rate": "its own<br>interest rate", "border": "an open border<br>for money"}  # fmt: skip
    for k, (x, y) in corners.items():
        on = held[k]
        d.dot(x, y, color=if_positive(on, BLUE, GRAY), hover=names[k].replace("<br>", " "))
        d.data[-1]["marker"] |= {"size": 20, "color": if_positive(on, BLUE, "white"), "line": {"color": if_positive(on, BLUE, GRAY), "width": 2.4}}  # fmt: skip
        up = k == "coin"
        d.note(x, y, if_positive(on, words(f"<b>{names[k]}</b>"), words("given up:<br>", names[k])), if_positive(on, INK, QUIET), yanchor="bottom" if up else "top", yshift=14 if up else -14)  # fmt: skip
    hidden = {"showgrid": False, "zeroline": False, "showticklabels": False, "linewidth": 0, "linecolor": "white"}
    d.layout["xaxis"] = axis("", range=[-0.35, 1.35]) | hidden
    d.layout["yaxis"] = axis("", range=[-0.34, 1.3]) | hidden
    d.layout["margin"] = {"l": 10, "r": 10, "t": 6, "b": 6}
    coin = calc("*", calc("-", calc("/", d.now("E"), d.now("normal E")), 1), 100)
    facts = words(
        " With ", d.now("foreign i"), " percent abroad, the island has an interest rate of ", d.now("i"), " percent, ",
        if_positive(calc("-", calc("size", coin), 0.05), words("its coin is ", tenth(calc("size", coin)), " percent ", if_positive(coin, "stronger", "weaker"), " than normal,"), "its coin has its normal value,"),
        " and its output gap is ", _two(d.now("x")), ".", priced(d, " "),
    )  # fmt: skip
    told = if_positive(
        free,
        if_positive(fixed, "The coin is steady and the border is open, so the island gives up its own interest rate.", "The island has its own interest rate and an open border, so it gives up the steady coin."),
        if_positive(fixed, "The island has a steady coin and its own interest rate, so it gives up the open border.", "The island has only its own interest rate. It gives up more than it has to: it could also fix the coin or open the border."),
    )  # fmt: skip
    ask = "Tick the two boxes. Can you light up all three corners? Then move foreign i, and see what each choice costs."
    return d.finish(
        words("Three goals, and ", d.place(), " can have only two"),
        d.story([], [], "", [], _ask(words(told, facts), ask)),
        d.sliders(["fixed", "free", "foreign i", "own i"]),
        [],
        "each side of the triangle joins two goals",
        height=400,
    )


# The box with notes --------------------------------------------------------------------------------


def box_graph(name: str) -> Graph:
    """Bars for net exports and a line for the notes of the bank. The promise ends when the box is empty."""
    numbers = {"speed": 0.05, "box": NOTES, "calm": CALM, "lost": LOST}
    rows = ["real = 1", "stock = box + grown", "grown = 0", "NX = calm − lost × (real − 1)", "Δreal = speed × real", "Δgrown = NX"]  # fmt: skip
    d = Drawing(_side(name, numbers, rows))
    years = list(range(LONG + 1))
    path, old = d.years(LONG, "stock"), d.years(LONG, "stock", start=True)
    trade = d.years(LONG, "NX")
    holds = calc("above", path, 1e-6)  # 1 for each year in which the box still holds notes
    alive = calc(
        "sum", holds
    )  # net exports only fall, so an empty box stays empty: this is the first year without notes
    starts = calc("-", d.now("box"), 1e-6)
    ends = if_positive(starts, calc("-", LONG + 0.5, alive), -1)  # an empty box has no year in which it becomes empty
    shown = calc("*", path, holds)
    seen = calc("*", trade, holds)
    d.timed = True
    was_holds = calc("above", old, 1e-6)
    was_shown, was_alive = calc("*", old, was_holds), calc("sum", was_holds)
    d.frame(years, calc("*", d.years(LONG, "NX", start=True), was_holds), seen, width=0.8)
    d.layout["barmode"] = "overlay"
    d.data.append({"type": "bar", "x": years, "y": seen, "width": 0.62, "marker": {"color": GAP, "opacity": 0.75}, "hovertemplate": "year %{x}<br>net exports: %{y:.1f} units<extra></extra>"})  # fmt: skip
    d.old(years, was_shown, shown, BLUE, "year %{x}<br>notes: %{y:.1f} units")
    d.line(years, shown, BLUE, "year %{x}<br>notes: %{y:.1f} units", mode="lines+markers", marker={"size": 6})
    d.old_dot(was_alive, 0, (alive, 0), ALONG, words("the box is empty in year ", was_alive), visible=if_positive(calc("-", LONG + 0.5, was_alive), True, False))  # fmt: skip
    d.dot(
        alive, 0, color=ALONG, hover=words("the box is empty in year ", alive), visible=if_positive(ends, True, False)
    )
    d.data[-1]["marker"] |= {"size": 15}
    late = calc("-", alive, LONG - 4)  # near the right end, the words stand on the left side and below
    d.note(alive, 0, if_positive(ends, words("empty in<br>year ", alive), ""), ALONG, xanchor=if_positive(late, "right", "left"), xshift=if_positive(late, -9, 5), yanchor=if_positive(late, "top", "bottom"), yshift=if_positive(late, -6, 6))  # fmt: skip
    top = level(60, calc("*", calc("most", calc("max", shown), calc("max", old)), 1.12))
    low = minus(level(35, calc("*", minus(calc("min", seen)), 1.2)))
    d.layout["xaxis"] = axis("Year", range=[-0.7, LONG + 0.7], dtick=2)
    d.layout["yaxis"] = axis("Units", range=[low, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20, "t": 44}
    at = {"xref": "paper", "yref": "paper", "xanchor": "left", "yanchor": "bottom"}
    d.note(0, 1, "line: notes in the box of the bank", BLUE, **at, yshift=20)
    d.note(0, 1, "bars: net exports of each year", GAP, **at, yshift=3)
    level_ = calc("last", d.years(alive, "real"))
    most = calc("max", shown)
    grew = calc("-", most, calc("+", d.now("box"), 1e-6))
    calm, last = d.now("calm"), d.now("calm − lost × (real − 1)", year=LONG)
    dear = words(
        "In year ", alive, ", the island is ", calc("round", percent(calc("-", level_, 1))), " percent too expensive, and prices say that a coin is worth only ",
        calc("round", calc("/", VALUE, level_)), " notes and not 100.",
    )  # fmt: skip
    told = if_positive(
        starts,
        if_positive(
            ends,
            words(
                "The box is empty in year ", alive, ". ",
                if_positive(
                    minus(calm), "From the start, the island bought more than it sold, so notes left the box each year.",
                    words(if_positive(grew, words("Before that, it held up to ", calc("round", most), " units, so it looked safe. "), ""), if_positive(calc("-", level_, 1.005), dear, "Prices rise faster than abroad, so the island sold less and less.")),
                ),
            ),
            words(
                "After ", LONG, " years, the box still holds ", calc("round", calc("last", path)), " units",
                if_positive(
                    calc("+", last, 1e-9),
                    if_positive(calc("-", calc("*", d.now("speed"), d.now("lost")), 1e-9), ". But net exports fall each year, so it will be empty in a later year.", ", and it does not lose notes, so the bank can keep its promise."),
                    ". But the island buys more than it sells now, so it will be empty in a later year.",
                ),
            ),
        ),
        if_positive(
            minus(calm), never := "The box is empty from the start, so the bank cannot promise anything.",
            if_positive(calm, words("The box is empty in year 0, so the bank cannot keep a promise in this year. Then net exports fill it.", if_positive(calc("-", LONG - 0.5, alive), words(" In year ", calc("+", alive, 1), ", it is empty again."), "")), never),
        ),
    )  # fmt: skip
    ask = "Is a full box a sign that the coin is safe? Move speed: how fast may prices rise, if the box has to last for 20 years? And for ever?"  # fmt: skip
    d.source = "Nobody moves savings in this graph. In real life, people see the end coming, and they run to the bank before the box is empty."  # fmt: skip
    return d.finish(
        words("A promise and its box of notes: the fixed coin of ", d.place()),
        d.story([], [], "", [], _ask(told, ask)),
        d.sliders(["speed", "box", "calm", "lost"]),
        [],
        "net exports = calm − lost × (real exchange rate − 1), and they go into the box",
        height=430,
    )


# Debt in the money of others -----------------------------------------------------------------------


def debt_graph(name: str) -> Graph:
    """The public debt before and after a change of the coin. A part of it is in notes."""
    numbers = {"E": VALUE, "part": 0.2, "debt": 0.5}
    rows = ["home = (1 − part) × debt", "before = part × debt", f"after = before × {VALUE:g} / E", "all = home + after"]
    d = Drawing(_side(name, numbers, rows))
    home, before, after, total = (d.now(i) for i in ("home", "before", "after", "all"))
    top = level(1.0, calc("*", calc("most", total, d.now("debt")), 1.15))
    for x, notes, old in ((0, before, d.start("before")), (1, after, d.start("after"))):
        parts = [(home, "coins", BLUE, _short(home)), (notes, "notes", ALONG, _short(notes))]
        _column(d, x, parts, top, "of output", olds=[d.start("home"), old])
    d.line([-0.55, 1.55], [FULL, FULL], INK, width=1.6, dash="dot")
    d.note(-0.53, FULL, "tipping point", INK, xanchor="left", yanchor="bottom", yshift=2)
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("", range=[-0.55, 1.55], tickvals=[0, 1], ticktext=["a coin is worth<br>100 notes", words("a coin is worth<br>", d.now("E"), " notes")], showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Public debt (percent of output)", range=[0, top], **PERCENT)
    d.layout["margin"] |= {"r": 20, "b": 58}
    more = calc("-", total, d.now("debt"))
    told = words(
        if_positive(
            calc("-", calc("size", more), SMALL),
            words("Nobody has borrowed anything new, but the debt goes from ", percent_(d.now("debt")), " to ", percent_(total), " of output, because each note now costs ", tenth(calc("size", percent(calc("-", calc("/", VALUE, d.now("E")), 1)))), " percent ", if_positive(more, "more", "fewer"), " coins."),
            words("The debt stays at ", percent_(total), " of output."),
        ),
        if_positive(calc("-", FULL, d.now("debt")), if_positive(calc("-", total, FULL), " It has passed the tipping point, so lenders become nervous and the debt climbs.", ""), ""),
    )  # fmt: skip
    ask = "The coin loses half of its value: move E to 50. How large is the debt when all of it is in notes?"
    d.source = "Prices on the island have not moved yet. The tipping point of 75 percent is the one of pm.debt() with nervous lenders and without a primary deficit."  # fmt: skip
    return d.finish(
        words("Debt in the money of others: ", d.place()),
        d.story([], [], "", [], _ask(told, ask)),
        d.sliders(["E", "part", "debt"]),
        [],
        "debt in units = debt in notes / (E × P)",
        height=420,
    )


def _short(x: object) -> dict:
    return words(tenth(percent(x)), "%")


def percent_(x: object) -> dict:
    return words(tenth(percent(x)), " percent")
