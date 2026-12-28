"""Side graphs of pm.economy(): one year in a map, the books of the banks, a crisis at zero, players, and plans."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import minus, percent, tenth
from pymacro101._words import clean, typed
from pymacro101.models.coins import _column
from pymacro101.models.prices import _ask
from pymacro101.models.together import TURNS, shock_plan, surprises

CLEAR = "rgba(0,0,0,0)"
LOANS = 420.0  # all loans of the banks of the island, in units
DEBT, PRIMARY, TAXES, UNEMPLOYED = 0.5, 0.01, 0.175, 5.0  # as in pm.debt() and pm.cycle()
USED, PEOPLE = 0.2, 2.0  # government and net exports as a part of the path, and growth of the number of people


class Desk(Model):
    """The numbers of pm.economy() with other questions."""

    speak = "level"
    whole = ("years of a", "help")
    parts = ("s",)
    switches = {
        "trust": ("people expect the inflation of last year", "people trust the target of the bank"),
        "pass": ("the player answers to cheap fuel too", "the player lets cheap fuel pass"),
    }
    limits = {
        "premium": (0, 20, "It is the extra interest that worried banks ask for."),
        "own": (1, 100, "It is a part of the loans, in percent."),
        "loss": (0, 100, "It is a part of the loans, in percent."),
        "help": (2, 9, "The help comes in year 2 or later."),
        "years of a": (1, 9, "It is a number of years."),
        "answer": (0, 1, "0 leaves inflation where it is, and 1 brings it back at once."),
        "your gap": (0, 30, "It is an average distance, so it is not below zero."),
        "your inflation": (0, 30, "It is an average distance, so it is not below zero."),
        "deficit": (-10, 20, "It is a part of output, in percent."),
        "m": (0, 10, "The bank answers with 0 or more."),
    }
    meaning = {
        "e": "price shock",
        "a": "demand shock",
        "premium": "extra interest of worried banks",
        "m": "how strongly the central bank answers",
        "years of a": "years in which families are careful",
        "help": "year in which the banks get help, and the premium ends",
        "trust": "people trust the bank and expect its target",
        "own": "own money of the banks, percent of their loans",
        "loss": "loans that nobody pays back, percent of all loans",
        "answer": "how much of a price shock the player fights at once",
        "pass": "the player lets cheap fuel pass",
        "your gap": "output, from the last screen of your game",
        "your inflation": "inflation, from the last screen of your game",
        "s": "share of the path that becomes new tools",
        "deficit": "primary deficit, percent of output",
        "i": "rate of the central bank",
        "loan rate": "real interest rate of a loan",
        "x": "output gap",
        "u": "unemployment rate",
        "π": "inflation",
    }
    reach = {
        "e": (-4.0, 4.0),
        "a": (-4.0, 4.0),
        "premium": (0.0, 6.0),
        "m": (0.0, 2.5),
        "years of a": (1.0, 5.0),
        "help": (2.0, 6.0),
        "own": (2.0, 30.0),
        "loss": (0.0, 15.0),
        "answer": (0.0, 1.0),
        "your gap": (0.0, 6.0),
        "your inflation": (0.0, 6.0),
        "s": (0.05, 0.5),
        "deficit": (-3.0, 6.0),
    }


BUILDERS = "In this island, builders look only at the interest rate. Real builders also stop when nobody buys, so real crises leave a larger mark."


def _desk(name: str, numbers: dict[str, float], rows: list[str]) -> Desk:
    return Desk("\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows]), name)


def _hundredth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


# One year --------------------------------------------------------------------------------------------


def town_map(name: str, now: dict[str, float], s_before: float) -> Graph:
    """Nine boxes for year 1. An arrow is a number that one part of the island hands to the next one."""
    grown = s_before * now["path"] - now["d"] * now["K"]
    path = now["A"] * now["path"] * (1 + now["growth"] / 100 + grown / now["K"] / 3)
    b, m, v, r, target, past = (typed(now[i]) for i in ("b", "m", "v", "r", "target", "past π"))
    numbers = {i: now[i] for i in ("e", "a", "premium")}
    rows = [
        f"path = {path}",
        f"x = (a − {b} premium − {b} × {m} × ({past} + e − {target})) / (1 + {b} × {m} × {v})",
        f"π = {past} + {v} x + e",
        f"R = {r} + {m} (π − {target})",
        f"i = R + {past}",
        "loan rate = R + premium",
        f"u = {UNEMPLOYED:g} − x / 2",
        "Y = path × (1 + x / 100)",
        f"new tools = ({typed(now['s'])} − (loan rate − {r}) / 100) path",
        f"growth in coins = 100 (Y / {typed(now['path'])} − 1) + π",
        f"debt = 100 × ({DEBT} + (i − growth in coins) / 100 × {DEBT} + {PRIMARY} − {TAXES} × x / 100 × path / Y)",
    ]
    d = Drawing(_desk(name, numbers, rows), before=None)
    d.start_numbers.update({"e": 0.0, "a": 0.0, "premium": 0.0})
    d.state.start.update({"e": 0.0, "a": 0.0, "premium": 0.0})
    d.shift = ["e", "a", "premium"]
    top, middle, low = 2.6, 1.5, 0.4
    boxes = {
        "i": (0.5, top, "Rate of the<br>bank, i", INK, "", "%"),
        "loan rate": (1.5, top, "Real rate<br>of a loan", INK, "", "%"),
        "new tools": (2.5, top, "New tools", SHIFT, "", ""),
        "π": (0.5, middle, "Inflation, π", ALONG, "", "%"),
        "x": (1.5, middle, "Output<br>gap, x", BLUE, "", "%"),
        "u": (2.5, middle, "Unemploy-<br>ment, u", GAP, "", "%"),
        "path": (0.5, low, "Potential<br>output", INK, "", ""),
        "Y": (1.5, low, "Output, Y", BLUE, "", ""),
        "debt": (2.5, low, "Public debt<br>(of output)", GAP, "", "%"),
    }
    d.layout["shapes"] = []
    for i, (x, y, text, color, before, after) in boxes.items():
        new, old = tenth(d.now(i)), tenth(d.start(i))
        moved = calc("size", calc("-", new, old))
        d.layout["shapes"].append(
            {"type": "rect", "xref": "x", "yref": "y", "x0": x - 0.41, "x1": x + 0.41, "y0": y - 0.36, "y1": y + 0.36}
            | {"line": {"color": if_positive(moved, color, GRAY), "width": if_positive(moved, 3, 1.4)}}
            | {"fillcolor": "white", "layer": "below"}
        )
        d.note(x, y + 0.17, text, INK, xanchor="center", bgcolor=CLEAR, font={"color": INK, "size": 12})
        number = words(
            "<b>",
            before,
            new,
            after,
            "</b>",
            if_positive(moved, words("<br><span style='font-size:12px'>was ", old, "</span>"), ""),
        )
        d.note(x, y - 0.17, number, color, xanchor="center", bgcolor=CLEAR, font={"color": color, "size": 15})

    def arrow(tail: tuple, head: tuple, color=INK) -> None:
        d.note(*head, "", ax=tail[0], ay=tail[1], axref="x", ayref="y", showarrow=True, arrowhead=2, arrowwidth=2, arrowcolor=color)  # fmt: skip

    across = ((0.91, 1.09), (1.91, 2.09))
    for k, y in ((0, top), (1, top), (1, middle), (0, low), (1, low)):
        arrow((across[k][0], y), (across[k][1], y))
    arrow((1.5, top - 0.36), (1.5, middle + 0.36))
    arrow((1.09, middle), (0.91, middle))
    arrow((1.5, middle - 0.36), (1.5, low + 0.36))
    arrow((0.5, middle + 0.36), (0.5, top - 0.36), GRAY)
    d.note(0.5, (top + middle) / 2, " the bank answers", GRAY, xanchor="left", xshift=4, bgcolor=CLEAR, font={"color": QUIET, "size": 11})  # fmt: skip
    shocks = (
        ("e", (0.5, middle - 0.36), (0.5, middle - 0.56), "e", "top"),
        ("a", (1.91, middle + 0.36), (2.1, middle + 0.5), "a", "bottom"),
        ("premium", (1.5, top + 0.36), (1.5, top + 0.58), "premium", "bottom"),
    )
    for letter, head, tail, text, side in shocks:
        on = calc("size", d.now(letter))
        color = if_positive(on, ALONG, "#c4c4c4")
        arrow(tail, head, color)
        d.note(*tail, f"<b>{text}</b>", if_positive(on, ALONG, GRAY), xanchor="left" if letter == "a" else "center", yanchor=side, bgcolor=CLEAR)  # fmt: skip
    d.layout["xaxis"] = {"visible": False, "range": [0.04, 2.96], "fixedrange": True, "title": {"text": ""}}
    d.layout["yaxis"] = {"visible": False, "range": [-0.02, top + 0.82], "fixedrange": True, "title": {"text": ""}}
    d.layout["margin"] = {"l": 4, "r": 4, "t": 4, "b": 4}
    d.data.append({"type": "scatter", "x": [0.5], "y": [1.5], "mode": "markers", "marker": {"opacity": 0}, "hoverinfo": "skip"})  # fmt: skip
    lost = calc("-", d.now("path"), d.now("Y"))
    told = words(
        "In this year, the island makes ", tenth(d.now("Y")), " units, ",
        if_positive(calc("-", calc("size", lost), 0.05), words(tenth(calc("size", lost)), if_positive(lost, " fewer", " more"), " than its potential output"), "exactly its potential output"),
        ", and the bank announces a rate of ", tenth(d.now("i")), " percent.",
        if_positive(calc("-", 0, d.now("i")), " No real bank can do this: its rate stops at zero. Look at the graph of the crisis.", ""),
    )  # fmt: skip
    still = "Fuel becomes expensive: move e to 3. How many boxes change, and in which order would you explain them?"
    return d.finish(
        words("One year on ", d.place(), ": each part hands a number to the next one"),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["e", "a", "premium"]),
        [],
        f"year 1 of the island. The central bank follows its rule: R = {r} + {m} (π − {target}).",
        height=470,
    )


# The books of the banks --------------------------------------------------------------------------------


def banks_graph(name: str) -> Graph:
    """All banks of the island: what they have lent, and whose money it is."""
    rows = [
        f"mine = own / 100 × {LOANS:g}",
        f"theirs = {LOANS:g} − mine",
        f"bad = loss / 100 × {LOANS:g}",
        f"good = {LOANS:g} − bad",
        "left = max(0, mine − bad)",
        "safe = min(theirs, good)",
        "hole = theirs − safe",
        "change = −100 × loss / own",
    ]
    d = Drawing(_desk(name, {"own": 10, "loss": 5}, rows))
    mine, theirs, good, left, safe, hole = (d.now(i) for i in ("mine", "theirs", "good", "left", "safe", "hole"))
    top = LOANS * 1.12
    columns = (
        (0, [(LOANS, "loans", INK, LOANS)]),
        (1, [(theirs, "savings", BLUE, tenth(theirs)), (mine, "own", ALONG, tenth(mine))]),
        (2.4, [(good, "loans", INK, tenth(good))]),
        (3.4, [(safe, "savings", BLUE, tenth(safe)), (left, "own", ALONG, tenth(left))]),
    )
    for x, parts in columns:
        _column(d, x, parts, top, "units", tight=True)
    d.data.append(
        {"type": "bar", "x": [3.4], "y": [hole], "base": [safe], "width": 0.8, "hoverinfo": "skip"}
        | {"marker": {"color": "rgba(217,95,2,0.12)", "line": {"color": ALONG, "width": 2}}}
        | {"visible": if_positive(calc("-", hole, 0.01), True, False)}
    )
    d.note(3.4, theirs, if_positive(calc("-", hole, 0.05), words("missing: ", tenth(hole)), ""), ALONG, yanchor="bottom", yshift=4)  # fmt: skip
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("", range=[-0.5, 3.9], tickvals=[0.5, 2.9], ticktext=["before the loss", "after the loss"], showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Units", range=[0, top])
    d.layout["margin"] |= {"r": 16, "b": 40}
    change = d.now("change")
    told = words(
        "Of every 100 units of loans, ", d.now("own"), " are the own money of the owners, and the rest are savings of the families. ",
        "The banks lose ", d.now("loss"), " percent of the loans, or ", tenth(d.now("bad")), " units, and the families still want all their savings back. ",
        if_positive(
            calc("-", hole, 0.05),
            words("Nothing is left for the owners, and ", tenth(hole), " units of savings are missing."),
            if_positive(
                calc("-", left, 0.05),
                words("So the own money of the banks falls by ", tenth(minus(change)), " percent."),
                "So the own money of the banks is gone.",
            ),
        ),
    )  # fmt: skip
    still = "What happens to the owners when the loss is twice as large? Then give the banks more own money. Which loss can they survive now?"  # fmt: skip
    return d.finish(
        words("The books of all banks on ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["own", "loss"]),
        [],
        "change of own money (percent) = − loss (percent of loans) / own money (as a part of loans)",
        height=420,
    )


# A crisis over the years -------------------------------------------------------------------------------


def crisis_graph(name: str, now: dict[str, float]) -> Graph:
    """Careful families, worried banks, and a central bank that would like to go below zero."""
    calm = not now["a"] and not now["premium"]
    years = max(1.0, min(9.0, now["years of a"])) if not calm and now["years of a"] > 1 else 3.0
    numbers = {"help": min(9.0, years + 1), "a": -2.0 if calm else now["a"], "premium": 4.0 if calm else now["premium"]}
    numbers |= {"years of a": years, "trust": 0.0, "past π": now["target"]}
    b, v, r, target = (typed(now[i]) for i in ("b", "v", "r", "target"))
    if now["b"] <= 0:
        raise ValueError("This graph needs people who answer to the interest rate, so b is larger than 0.")
    rows = [
        "t = 0",
        "Δt = 1",
        "careful = a × min(1, t) × max(0, min(1, years of a + 1 − t))",  # from year 1 until the families feel safe
        "fear = premium × min(1, t) × max(0, min(1, help − t))",  # until the year of the help
        f"expected = past π + trust × ({target} − past π)",
        f"wants = {r} + careful / {b} − fear",
        "R = max(wants, 0 − expected)",
        "i = R + expected",
        "loan rate = R + fear",
        f"x = careful − {b} (loan rate − {r})",
        f"π = expected + {v} x",
    ]
    d = Drawing(_desk(name, numbers, rows))
    n = 5
    time = list(range(n + 1))
    gaps, old = d.years(n, "x"), d.years(n, "x", start=True)
    d.timed = True
    d.frame(time, old, gaps, width=0.8)
    d.data.append({"type": "bar", "x": time, "y": gaps, "width": 0.62, "marker": {"color": BLUE}, "hovertemplate": "year %{x}<br>gap: %{y:.3~g} percent<extra></extra>"})  # fmt: skip
    for y in time[1:]:
        one = d.now("x", year=y)
        up = calc("-", one, 0.005)
        said = if_positive(calc("-", calc("size", one), 0.005), words(_hundredth(one)), "0")
        d.note(y, one, said, BLUE, yanchor=if_positive(up, "bottom", "top"), yshift=if_positive(up, 2, -2), bgcolor=CLEAR)  # fmt: skip
    deep = calc("most", minus(calc("min", gaps)), minus(calc("min", old)))
    high = calc("most", calc("max", gaps), calc("max", old))
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("Year", range=[-0.6, n + 0.6], dtick=1, zeroline=False, showgrid=False)
    d.layout["yaxis"] = axis("Output gap, x (percent)", range=[minus(level(5, calc("*", deep, 1.18))), level(1.5, calc("*", high, 1.3))], zerolinewidth=1.6)  # fmt: skip
    lines = (("loan rate", ALONG, "rate of a loan"), ("π", INK, "inflation"), ("i", BLUE, "rate of the central bank"))
    points = {"mode": "lines+markers", "marker": {"size": 7}}
    tops, lows = [], []
    for letter, color, text in lines:
        path, was = d.years(n, letter), d.years(n, letter, start=True)
        d.old(time, was, path, color, f"year %{{x}}<br>{text}: %{{y:.3~g}} percent", "2")
        d.line(time, path, color, f"year %{{x}}<br>{text}: %{{y:.3~g}} percent", panel="2", **points)
        tops.append(calc("most", calc("max", path), calc("max", was)))
        lows.append(minus(calc("least", calc("min", path), calc("min", was))))
    roof = level(6, calc("*", calc("most", calc("most", tops[0], tops[1]), tops[2]), 1.6))
    d.layout["xaxis2"] = axis("Year", range=[-0.3, n + 0.3], dtick=1, zeroline=False, anchor="y2")
    d.layout["yaxis2"] = axis("Percent", range=[minus(level(2, calc("*", calc("most", 0, calc("most", lows[0], calc("most", lows[1], lows[2]))), 1.12))), roof], anchor="x2", zerolinewidth=1.6)  # fmt: skip
    for k, (_, color, text) in enumerate(lines):
        real = " (real)" if text.endswith("loan") else ""
        d.note(-0.3, roof, text + real, color, "2", xanchor="left", yanchor="top", xshift=4, yshift=-3 - 17 * k)
    d.two_panels()
    d.layout["margin"] |= {"r": 16}
    lost = minus(calc("sum", calc("least", gaps, 0)))
    bad = calc("sum", calc("above", -0.005, gaps))  # how many years have a gap below zero
    last = calc("last", gaps)
    zero = calc("sum", calc("above", 0.005, calc("+", d.years(n, "i", first=1), 0)))
    careful, afraid = minus(d.now("careful", year=n)), d.now("fear", year=n)
    cause = if_positive(
        calc("least", careful, afraid),
        "the families are still careful and the banks are still afraid",
        if_positive(careful, "the families are still careful", if_positive(afraid, "the banks are still afraid", "")),
    )
    ends = if_positive(
        calc("-", -0.005, last),
        if_positive(
            calc("-", d.now("x", year=n - 1), last),
            if_positive(
                calc("+", careful, afraid),
                words(" The gap still grows: ", cause, ", and the rate of the central bank cannot fall any more."),
                " The gap still grows: people expect falling prices, so even a rate of zero is too high. The crisis goes on, also without its cause.",
            ),
            " The crisis is not over yet.",
        ),
        " After that, the central bank can close the gap alone.",
    )  # fmt: skip
    told = words(
        if_positive(
            bad,
            words("Output is below normal in ", bad, f" of these {n} years, and the island loses ", tenth(lost), " percent of the output of one normal year.", ends),
            "The central bank can close the gap in every year.",
        ),
        if_positive(calc("-", -15, calc("min", gaps)), " Falls this deep are rare in real countries. The model has no floor, so read the direction and not the size.", ""),
        if_positive(zero, words(" The rate of the central bank is at zero in ", zero, if_positive(calc("-", zero, 1), " years.", " year.")), ""),
    )  # fmt: skip
    help_ = int(numbers["help"])
    over = ", when the careful years of the families are over" if numbers["a"] < 0 and help_ > years else ""
    sooner = "later" if help_ < 3 else "in year 2" if help_ == 3 else f"in year {help_ - 1} or even in year 2"
    still = f"The banks get help only in year {help_}{over}. What changes when it comes {sooner}, and what does trust change?"
    return d.finish(
        words("A crisis of banks on ", d.place(), ", with a rate that cannot fall below zero"),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["help", "trust", "premium", "a", "years of a"]),
        [],
        "rate of a loan = R + premium. The central bank wants a gap of 0, but its rate i stops at zero.",
        height=410,
    )


# Players of the game -----------------------------------------------------------------------------------


def _distances(plan: dict, now: dict[str, float], fight: float) -> tuple[float, float]:
    """The average distances of a player who cancels demand shocks and fights a part of each price shock at once."""
    past, gap, far = now["past π"], 0.0, 0.0
    for t in range(1, TURNS + 1):
        push = past + plan["e"].get(str(t), 0.0) - now["target"]
        x = -fight * push / now["v"]
        past = now["target"] + push + now["v"] * x
        gap, far = gap + abs(x), far + abs(past - now["target"])
    return gap / TURNS, far / TURNS


def players_graph(name: str, now: dict[str, float], number: int) -> Graph:
    """How far output and inflation are from their goals, on average. A lower point is better for one goal, and a point further left for the other one."""
    if now["v"] <= 0:
        raise ValueError("This graph needs prices that answer to the gap, so v is larger than 0.")
    plan = surprises(number)
    numbers = {"answer": 0.35, "pass": 0.0, "your gap": 0.0, "your inflation": 0.0, "a": 0.0, "e": 0.0}
    b, m, v, target = (typed(now[i]) for i in ("b", "m", "v", "target"))
    push = f"(past π + e − {target})"
    rows = [
        f"past π = {typed(now['past π'])}",
        f"past rule = {typed(now['past π'])}",
        f"counts = max(0, {push}) + (1 − pass) × min(0, {push})",
        f"x = 0 − answer × counts / {v}",
        f"π = past π + e + {v} x",
        f"gap = (a − {b} × {m} × (past rule + e − {target})) / (1 + {b} × {m} × {v})",
        f"rule = past rule + e + {v} gap",
    ]
    d = Drawing(_desk(name, numbers, rows), plan=shock_plan(number))
    d.before = None  # every player meets the same surprises

    def usual(source: str, **more) -> dict:
        return calc("/", calc("sum", calc("size", d.years(TURNS, source, first=1, **more))), TURNS)

    curve = [_distances(plan, now, k / 50) for k in range(51)]
    xs, ys = ([clean(round(p[k], 4)) for p in curve] for k in (0, 1))
    d.line(xs, ys, INK, "a player who answers every price shock in the same way<br>output: %{x:.2f}<br>inflation: %{y:.2f}", width=2)  # fmt: skip
    mine = usual("x"), usual(f"π − {target}")
    rule = usual("gap"), usual(f"rule − {target}")
    d.dot(*rule, "the rule", "middle right", GRAY, words("the rule<br>output: ", _hundredth(rule[0]), "<br>inflation: ", _hundredth(rule[1])))  # fmt: skip
    d.old_dot(usual("x", start=True), usual(f"π − {target}", start=True), mine, BLUE, "this player")
    d.dot(*mine, "this player", "top right", BLUE, words("this player<br>output: ", _hundredth(mine[0]), "<br>inflation: ", _hundredth(mine[1])))  # fmt: skip
    yours = d.now("your gap"), d.now("your inflation")
    shown = if_positive(calc("+", *yours), True, False)
    d.dot(*yours, "<b>you</b>", "top right", ALONG, "you", symbol="diamond", visible=shown)
    d.data[-1]["marker"] |= {"size": 14}
    wide = level(max(2.2, 1.25 * max(xs)), calc("*", calc("most", calc("most", rule[0], yours[0]), mine[0]), 1.25))
    tall = level(max(3.4, 1.1 * max(ys)), calc("*", calc("most", calc("most", rule[1], yours[1]), mine[1]), 1.12))
    d.layout["xaxis"] = axis("Output: usual distance from its path (percent)", range=[0, wide])
    d.layout["yaxis"] = axis("Inflation: usual distance from its target (points)", range=[0, tall])
    d.layout["margin"] |= {"r": 20}
    d.note(xs[0], ys[0], "protects jobs", QUIET, xanchor="left", yanchor="bottom", xshift=8, yshift=18)
    d.note(xs[-1], ys[-1], "protects prices", QUIET, xanchor="left", yanchor="bottom", xshift=6, yshift=6)
    worst = calc("/", minus(calc("min", d.years(TURNS, "x"))), 2)
    last = d.now("π", year=TURNS)
    told = words(
        "This player sees each demand shock in time and cancels it. ",
        if_positive(d.now("pass"), "Of expensive fuel", "Of a price shock"), ", the player fights ", calc("round", percent(d.now("answer"))), " percent at once",
        if_positive(d.now("pass"), ", and cheap fuel may pass. ", ". "),
        "On average, output is ", _hundredth(mine[0]), " percent away from its path, and inflation ", _hundredth(mine[1]), " points away from its target. ",
        "The highest unemployment is ", tenth(calc("+", UNEMPLOYED, calc("most", 0, worst))), " percent, and inflation in the last year is ", tenth(last), " percent.",
    )  # fmt: skip
    still = "Move answer from 0 to 1. Can you find a player who is better for everybody? Then type the two numbers of your own game."  # fmt: skip
    return d.finish(
        f"No player wins everything: 20 years with the surprises of game {number}",
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["answer", "pass", "your gap", "your inflation"]),
        [],
        "a point further down is good for savers, and a point further left is good for people who fear for their jobs",
        height=430,
    )


# A plan for the whole island ---------------------------------------------------------------------------


def plans_graph(name: str, now: dict[str, float], number: int) -> Graph:
    """Five results of 20 years. The gray bars are the old sheets, and the blue ones are your plan."""
    numbers = {"s": now["s"], "deficit": 100 * PRIMARY, "m": now["m"], "a": 0.0, "e": 0.0}
    b, v, r, target, d_ = (typed(now[i]) for i in ("b", "v", "r", "target", "d"))
    rows = [
        f"K = {typed(now['K'])}",
        f"path = {typed(now['path'])}",
        f"people = {now['path'] / 7}",  # one person has 7 units of output in year 0
        f"past π = {typed(now['past π'])}",
        f"past Y = {typed(now['path'] / (1 + (now['growth'] + 1) / 100))}",
        f"past debt = {DEBT}",
        "t = 0",
        "Δt = 1",
        f"x = (a − {b} m (past π + e − {target})) / (1 + {b} m × {v})",
        f"π = past π + {v} x + e",
        f"R = {r} + m (π − {target})",
        "Y = path (1 + x / 100)",
        f"new tools = (s − (R − {r}) / 100) path",
        # what the government collects less, families have more, and less goes to other countries
        f"C = (Y − new tools − ({USED} − (deficit − {100 * PRIMARY:g}) / 100) path) / people",
        "growth in coins = 100 (Y / past Y − 1) + π",
        f"debt = past debt + min(1, t) × ((R + past π − growth in coins) / 100 × past debt + deficit / 100 − {TAXES} × x / 100 × path / Y)",  # fmt: skip
        f"u = {UNEMPLOYED:g} − x / 2",
        f"ΔK = new tools − {d_} K",
        f"Δpath = ({typed(now['growth'])} / 100 + ΔK / (3 K)) path",
        f"Δpeople = {PEOPLE / 100} people",
    ]
    model = _desk(name, numbers, rows)
    d = Drawing(model, plan=shock_plan(number) | {"s": {"first": 1, "last": 9999, "rest": now["s"]}})
    d.before = None  # both plans meet the same surprises
    n = TURNS

    def average(source: str, **more) -> dict:
        return calc("/", calc("sum", d.years(n, source, first=1, **more)), n)

    results = (
        ("Consumption of one person, average", lambda **k: average("C", **k), _hundredth, " units", 1),
        ("Potential output in year 20", lambda **k: calc("last", d.years(n, "path", **k)), lambda x: calc("round", x), " units", 1),
        ("Public debt in year 20", lambda **k: percent(calc("last", d.years(n, "debt", **k))), lambda x: calc("round", x), " percent of output", -1),
        ("Distance of inflation from its target", lambda **k: calc("/", calc("sum", calc("size", d.years(n, f"π − {target}", first=1, **k))), n), _hundredth, " points", -1),
        ("Highest unemployment", lambda **k: calc("max", d.years(n, "u", **k)), tenth, " percent", -1),
    )  # fmt: skip
    better, worse = [], []
    longest: object = 1
    for k, (text, of, short, unit, good) in enumerate(results):
        y = len(results) - 1 - k
        new, old = of(), of(start=True)
        ratio = if_positive(old, calc("/", new, old), 1)
        longest = calc("most", longest, ratio)
        for value, place, color, shown, which in ((1, y - 0.02, GRAY, old, "without the plan"), (ratio, y - 0.27, BLUE, new, "with your plan")):  # fmt: skip
            d.data.append({"type": "bar", "orientation": "h", "x": [value], "y": [place], "width": 0.24, "marker": {"color": color}, "hovertemplate": words(f"{which}: ", short(shown), f"{unit}<extra></extra>")})  # fmt: skip
            inside = calc("-", 0.35, value)
            d.note(calc("most", 0, value), place, words(short(shown), unit), if_positive(inside, INK, "white"), xanchor=if_positive(inside, "left", "right"), xshift=if_positive(inside, 4, -5), bgcolor=CLEAR, font={"size": 12, "color": if_positive(inside, INK, "white")})  # fmt: skip
        d.note(0, y + 0.13, f"<b>{text}</b>", INK, xanchor="left", yanchor="bottom", yshift=1, bgcolor=CLEAR)
        moved = calc("*", calc("-", short(new), short(old)), good)  # what the bars show counts, and nothing smaller
        better.append(if_positive(calc("-", moved, 1e-9), 1, 0))
        worse.append(if_positive(calc("-", minus(moved), 1e-9), 1, 0))
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("", range=[0, level(1.25, calc("*", longest, 1.03))], showticklabels=False, showgrid=False, zeroline=False)  # fmt: skip
    d.layout["yaxis"] = axis("", range=[-0.55, len(results) - 0.45], showticklabels=False, showgrid=False, zeroline=False)  # fmt: skip
    d.layout["margin"] = {"l": 12, "r": 12, "t": 10, "b": 12}

    def count(parts: list) -> dict:
        found = parts[0]
        for one in parts[1:]:
            found = calc("+", found, one)
        return found

    up, down = count(better), count(worse)
    told = words(
        "With your plan, ", if_positive(up, up, "none"), " of the five results ", if_positive(calc("-", up, 1), "get", "gets"), " better, and ", if_positive(down, down, "none"), " ", if_positive(calc("-", down, 1), "get", "gets"), " worse. ",
        if_positive(up, if_positive(down, "Who gains, who pays, and when? The model cannot say whose life counts more.", "Look again: who pays for this plan before the 20 years are over?"), ""),
    )  # fmt: skip
    still = "You govern the island for 20 years, and the surprises are the same for every plan. Choose a plan: more new tools (s), lower taxes (deficit), or a strict bank (m). Which results get better, and which ones get worse?"  # fmt: skip
    d.source = "Lenders stay calm in this graph, whatever the debt is. When the government collects less, families consume the difference and less goes to other countries. The central bank keeps the output gap as it is."  # fmt: skip
    return d.finish(
        words("Your plan for 20 years on ", d.place()),
        d.story([], [], "", [], if_positive(when("any", 1, -1), told, still)),
        d.sliders(["s", "deficit", "m"]),
        [],
        f"gray: without the plan. Blue: with your plan. The surprises are those of game {number}.",
        height=470,
    )


__all__ = ["banks_graph", "crisis_graph", "plans_graph", "players_graph", "town_map"]
