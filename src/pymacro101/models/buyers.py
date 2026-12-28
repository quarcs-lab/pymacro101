"""What stands behind the curve of spending: projects, rounds, the parts of output, and saving. Rates are in percent."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, QUIET, axis
from pymacro101._model import Model
from pymacro101._say import minus, output, tenth
from pymacro101._words import typed
from pymacro101.models.crosssteps import saver_steps
from pymacro101.models.curvesteps import project_steps

HALF = 0.5  # the part of a change in income that people pass on, when the student writes none
PASSED = "part of a change in income that people pass on"
OFF = "#d9d9d9"
SHARE_LIMIT = (0, 0.95, "With 1 or more, the rounds do not get smaller, so their sum has no end.")
WHO = {1: "carpenters", 2: "fishers and bakers", 3: "their suppliers"}

# What each project brings in a year, in percent of its cost. The shed of the boatyard is the last but two.
PROJECTS = [9, 8.7, 8.4, 8.1, 7.9, 7.6, 7.4, 7.1, 6.9, 6.7, 6.4, 6.2, 6, 5.8, 5.5, 5.3, 5.1, 4.5, 3.5, 2.5, 1.5, 0.5]
SHED = 2.5


class Buyers(Model):
    """Output by its buyers, in percent of potential output. Without any change, the four parts are 60, 20, 18, and 2."""

    speak = "level"
    keywords = ("R", "families", "firms", "share")
    limits = {"share": SHARE_LIMIT}
    meaning = {
        "R": "real interest rate",
        "families": "first change of what families buy",
        "firms": "first change of what firms buy",
        "share": PASSED,
        "r": "normal real interest rate",
        "each": "new tools lost for each point of interest",
        "I": "new tools",
        "multiplier": "multiplier",
        "x": "output gap",
        "C": "consumption",
    }
    reach = {"R": (0.0, 6.0), "families": (-3.0, 3.0), "firms": (-3.0, 3.0), "share": (0.0, 0.8)}


def buyers(name: str, now: dict[str, float], before: dict[str, float] | None = None) -> Buyers:
    """The numbers of a curve of spending, divided into the people who decide."""

    def text(numbers: dict[str, float]) -> str:
        rows = [f"{i} = {typed(float(v))}" for i, v in numbers.items()]
        rules = ["I = 20 - each (R - r) + firms", "multiplier = 1 / (1 - share)"]
        return "\n".join([*rows, *rules, "x = multiplier (I - 20 + families)", "C = 60 + families + share x"])

    made = Buyers(text(before or now), name)
    new = {i: v for i, v in now.items() if before and v != before[i]}
    if new:
        made = made.change(**new)
        made.name = made.place = name
    return made


def projects_graph(m: Buyers) -> Graph:
    """A row of projects with the best one first. A project goes on when it brings more than its loan costs."""
    # up to 5 percent, each point of interest stops one project, as in the equation of the model
    m.reach = m.reach | {"R": (0.0, 5.0)}
    d = Drawing(m)
    d.shift = ["R"]
    rate, n = d.now("R"), len(PROJECTS)
    d.data.append(
        {
            "type": "bar",
            "x": list(range(1, n + 1)),
            "y": PROJECTS,
            "width": 0.78,
            "marker": {"color": [if_positive(calc("-", v, rate), BLUE, OFF) for v in PROJECTS]},
            "customdata": [if_positive(calc("-", v, rate), "is worth its loan", "has to wait") for v in PROJECTS],
            "hovertemplate": "project %{x} brings %{y} percent a year<br>and %{customdata}<extra></extra>",
        }
    )
    ends = [0.3, n + 0.7]
    before = d.old(ends, [d.start("R")] * 2, [rate] * 2, INK, "the price of a loan: %{y:.3~g} percent")
    d.line(ends, [rate] * 2, INK, words("the price of a loan: ", rate, " percent"), width=2.4)
    d.note(1, rate, words("a loan costs ", rate, " percent"), INK, xanchor="left", yanchor="bottom", yshift=3)
    higher = calc("-", d.start("R"), rate)  # the name of the dashed line stands on its free side
    d.old_name(before, n + 0.5, d.start("R"), words("before: ", d.start("R"), " percent"), INK, xanchor="right", yanchor=if_positive(higher, "bottom", "top"))  # fmt: skip
    shed = PROJECTS.index(SHED) + 1
    d.note(shed, SHED, "the shed<br>of the boatyard", ALONG, showarrow=True, ax=0, ay=-112, arrowcolor=ALONG, arrowwidth=1.4, arrowhead=0)  # fmt: skip
    d.layout["xaxis"] = axis(
        "Projects, with the best one first", range=ends, showgrid=False, tickvals=[1, 5, 10, 15, 20]
    )
    d.layout["yaxis"] = axis("What it brings a year (percent of its cost)", range=[0, 10])
    d.layout["margin"] |= {"r": 20}
    go = _count([calc("above", v, rate) for v in PROJECTS])
    project_steps(d, lambda price: _count([calc("above", v, price) for v in PROJECTS]))
    first = words(go, f" of {n} projects bring more than their loan costs. Each one costs 1 percent of potential output, so new tools are ", go, " percent.")  # fmt: skip
    still = "The real interest rate R goes to 3. How many projects stop, and which ones? Say a number, and then move R."
    known = calc("-", SHED, rate)
    shed_waits = if_positive(known, "The boatyard builds its shed.", "The boatyard leaves its shed in the drawer.")
    return d.finish(
        words("Which projects are worth a loan in ", d.place(), "?"),
        d.story(
            [], [], "", [], if_positive(when("any", 1, -1), words(first, " ", shed_waits), words(first, " ", still))
        ),
        d.sliders(["R"]),
        [],
        "a project goes on when it brings more than the real interest rate",
    )


def _count(parts: list) -> object:
    found = parts[0]
    for one in parts[1:]:
        found = calc("+", found, one)
    return found


def parts_graph(m: Buyers) -> Graph:
    """What each part of output does: the first change in blue, and the rounds after it in orange."""
    d = Drawing(m)
    letters = ["R", "families", "firms", "share"]
    d.shift = letters
    started = [d.now("families"), d.now("I - 20"), 0, 0, d.now("families + I - 20")]
    later = [d.now("share x"), 0, 0, 0, d.now("share x")]
    levels = [d.now("C"), d.now("I"), 18, 2, d.now("100 + x")]
    names = ["families", "new<br>tools", "government", "net<br>exports", "<b>output</b>"]
    places = list(range(len(names)))
    for base, tall, color, what in (([0] * 5, started, BLUE, "first change"), (started, later, ALONG, "later rounds")):
        d.data.append(
            {
                "type": "bar",
                "x": places,
                "y": tall,
                "base": base,
                "width": 0.6,
                "marker": {"color": color},
                "hovertemplate": f"{what}: %{{y:.2~f}} percent of potential output<extra></extra>",
            }
        )
    size = level(3, calc("*", calc("most", calc("size", d.now("x")), calc("size", d.now("I - 20"))), 1.15))
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis(
        "",
        range=[-0.55, 4.55],
        tickvals=places,
        ticktext=[words(tenth(v), "<br>", n) for n, v in zip(names, levels, strict=True)],
        showgrid=False,
        zeroline=False,
        tickangle=0,
        tickfont={"size": 11},  # the five names fit on a small phone, too
    )
    d.layout["yaxis"] = axis("Change from a calm year (percent)", range=[minus(size), size], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20}
    d.note(2.5, calc("*", size, 0.86), "the first change", BLUE, xanchor="center")
    d.note(2.5, calc("*", size, 0.7), "what the later rounds add", ALONG, xanchor="center")
    d.note(2, 0, "a calm year: no change", QUIET, yanchor="bottom", yshift=4, visible=when(letters, False, True))
    r, each = d.number("r"), d.number("each")
    still = f"This is a calm year, and the parts add up to 100. Move R to {r + 1:g}. Then go back to the start, and move families to −{typed(each)}. The output gap is the same: which bars are different?"  # fmt: skip
    if not each:
        still = "This is a calm year, and the parts add up to 100. Firms do not react to the interest rate here (b = 0). Move R, and then move families. Which bars change?"  # fmt: skip
    parts = words("Families buy ", tenth(d.now("C")), " percent of potential output, and firms buy new tools for ", tenth(d.now("I")), " percent.")  # fmt: skip
    return d.finish(
        words("Who buys less, and who buys more, in ", d.place(), "?"),
        d.story([], letters, still, [{"moved": letters, "text": parts}], tell=[output(d, d.now("x"))]),
        d.sliders(letters),
        [*d.equation("I"), *d.equation("x"), *d.equation("C")],
        "the numbers above the names are percent of potential output",
    )


def saving_graph(m: Buyers) -> Graph:
    """New tools that firms want, and what saving leaves for them, at every output gap."""
    d = Drawing(m)
    letters = ["R", "families", "firms", "share"]
    d.shift = letters
    size = level(6, calc("*", calc("size", d.now("x")), 1.25))
    ends = [minus(size), size]

    def saved(at: object, **more) -> dict:
        """100 + x − C − 18 − 2, with C = 60 + families + share × x."""
        return calc("+", d.now("20 - families", **more), calc("*", d.now("1 - share", **more), at))

    wants, leaves = [d.now("I")] * 2, [saved(e) for e in ends]
    at = calc("*", size, 0.97)
    was_wanted = d.old(ends, [d.start("I")] * 2, wants, BLUE, "firms want new tools for %{y:.3~g} percent")
    was_left = d.old(ends, [saved(e, start=True) for e in ends], leaves, GAP, "output gap %{x:.3~g}<br>saving leaves %{y:.3~g} percent for new tools")  # fmt: skip
    d.line(ends, wants, BLUE, "firms want new tools for %{y:.3~g} percent")
    d.line(ends, leaves, GAP, "output gap %{x:.3~g}<br>saving leaves %{y:.3~g} percent for new tools")
    with d.part("was"):
        d.old_dot(d.start("x"), d.start("I"), (d.now("x"), d.now("I")), hover=words("output gap ", d.start("x")))
    with d.part("point"):
        d.dot(d.now("x"), d.now("I"), words("x = ", d.now("x")), if_positive(calc("-", -0.05, d.now("x")), "top left", "bottom right"), hover=words("output gap ", d.now("x"), "<br>new tools ", d.now("I")))  # fmt: skip
    # each name stands on the side without the other line of its color
    up = calc("+", calc("-", d.now("I"), d.start("I")), 1e-9)
    d.note(minus(at), d.now("I"), "what firms want", BLUE, xanchor="left", yanchor=if_positive(up, "bottom", "top"))
    d.old_name(was_wanted, minus(at), d.start("I"), "before", BLUE, xanchor="left", yanchor=if_positive(up, "top", "bottom"))  # fmt: skip
    ends_moved = [calc("-", saved(e), saved(e, start=True)) for e in ends]
    up = calc("+", ends_moved[1], 1e-9)
    place = {"xanchor": "right", "xshift": -6}
    d.note(at, saved(at), "what saving leaves", GAP, **place, yanchor=if_positive(up, "bottom", "top"), yshift=if_positive(up, 10, -14))  # fmt: skip
    d.old_name(was_left, at, saved(at, start=True), "before", GAP, **place, yanchor=if_positive(up, "top", "bottom"), yshift=if_positive(up, -10, 4))  # fmt: skip
    d.told("what firms want", BLUE, calc("-", d.now("I"), d.start("I")), 0.02)
    d.told("what saving leaves", GAP, ends_moved[0], 0.02, other=ends_moved[1], steeper=calc("-", d.now("1 - share"), d.start("1 - share")))  # fmt: skip
    low = calc("least", d.now("I"), saved(ends[0]))
    high = calc("most", d.now("I"), saved(ends[1]))
    d.layout["xaxis"] = axis("Output gap, x (percent)", range=ends, zerolinewidth=1.6)
    d.layout["yaxis"] = axis("Percent of potential output", range=[calc("least", 15, calc("-", low, 1)), calc("most", 25, calc("+", high, 1))])  # fmt: skip
    d.layout["margin"] |= {"r": 24}
    apart = calc("-", d.now("20 - families"), d.now("I"))
    at_zero = words("At a gap of zero, saving would leave ", tenth(d.now("20 - families")), " percent, and firms want ", tenth(d.now("I")), ". ")  # fmt: skip
    why = if_positive(
        calc("-", apart, 0.0005),
        words(at_zero, "Goods stay in the store, so output falls until both are equal."),
        if_positive(calc("-", minus(apart), 0.0005), words(at_zero, "The stores are empty, so output rises until both are equal."), ""),
    )  # fmt: skip
    saver_steps(d, saved)
    still = "Both lines meet at a gap of zero. Move R one point up: firms want fewer new tools. Which other line has to give way, and how?"  # fmt: skip
    if not d.number("each"):
        still = "Both lines meet at a gap of zero. Firms do not react to the interest rate here (b = 0). Move families to −1: which line moves, and what does output do?"  # fmt: skip
    return d.finish(
        words("Saving and new tools in ", d.place()),
        d.story([], letters, still, [{"moved": letters, "text": why}], tell=[output(d, d.now("x"))]),
        d.sliders(letters),
        [*d.equation("I")],
        "what saving leaves = output − consumption − government − net exports",
    )


class Rounds(Model):
    """A first change of spending, and all the rounds after it."""

    speak = "level"
    keywords = ("first", "share")
    limits = {"share": SHARE_LIMIT}
    meaning = {"first": "first change of spending", "share": PASSED, "multiplier": "multiplier", "x": "output gap"}
    rows = ["multiplier = 1 / (1 − share)", "x = multiplier × first"]
    positive = ()
    example = "x = multiplier × first"
    axes = (("first", "x"), ("share", "x"))
    reach = {"first": (-4.0, 4.0), "share": (0.0, 0.8)}
    graphs = {"rounds": "_draw_rounds"}

    def _draw_rounds(self) -> Graph:
        """Each bar stands on the rounds before it, and the orange line is the end of all rounds."""
        if not {"first", "share"} <= set(self._numbers):
            raise ValueError("The rounds of spending need two numbers, such as  first = -1  and  share = 1/2.")
        d = Drawing(self)
        d.shift = ["first", "share"]
        numbers = [float(n) for n in range(1, 11)]
        each = d.at("round", numbers, "first × share^(round − 1)")
        before = d.at("round", numbers, "first × (1 − share^(round − 1)) / (1 − share)")
        after = d.at("round", numbers, "first × (1 − share^round) / (1 − share)")
        end = d.now("first / (1 − share)")
        was_each, was_before = (d.at("round", numbers, i, start=True) for i in ("first × share^(round − 1)", "first × (1 − share^(round − 1)) / (1 − share)"))  # fmt: skip
        d.frame(numbers, was_each, each, was_before, before, width=0.86)
        d.layout["barmode"] = "overlay"
        d.data.append(
            {
                "type": "bar",
                "x": numbers,
                "y": each,
                "base": before,
                "width": 0.72,
                "marker": {"color": BLUE},
                "customdata": after,
                "text": [f": {WHO[n]}" if n in WHO and self.place == "Islandia" else "" for n in range(1, 11)],
                "textposition": "none",
                "hovertemplate": "round %{x}%{text}<br>adds %{y:.3~f}<br>all rounds until now: %{customdata:.3~f}<extra></extra>",
            }
        )
        was_end = d.start("first / (1 − share)")
        old = d.old([0.4, 10.6], [was_end] * 2, [end] * 2, ALONG, words("all rounds together: ", was_end))
        above = calc("-", was_end, end)
        d.old_name(old, 10.5, was_end, words("before: ", was_end), ALONG, xanchor="right", yanchor=if_positive(above, "bottom", "top"), yshift=if_positive(above, 3, -3))  # fmt: skip
        d.line([0.4, 10.6], [end, end], ALONG, words("all rounds together: ", end), width=2.4)
        up = if_positive(end, 1, -1)
        d.note(10.5, end, words("all rounds: ", end), ALONG, xanchor="right", yanchor=if_positive(up, "bottom", "top"), yshift=calc("*", up, 5))  # fmt: skip
        d.layout["xaxis"] = axis("Round of spending", range=[0.4, 10.6], tickvals=numbers, showgrid=False)
        size = level(max(1.5, 1.25 * abs(d.number("first / (1 − share)"))), calc("*", calc("size", end), 1.15))
        d.layout["yaxis"] = axis("Output gap, x (percent)", range=[if_positive(calc("least", end, was_end), 0, minus(size)), if_positive(calc("most", end, was_end), size, 0)])  # fmt: skip
        d.layout["margin"] |= {"r": 20}
        five = d.now("first × (1 − share^5) / (1 − share)")
        told = words("After five rounds, the sum is ", five, ", and all rounds together reach ", end, ".")
        if self.place == "Islandia":
            for n, who in WHO.items():
                middle = d.now(f"first × (1 − share^{n - 1}) / (1 − share) + (first × share^{n - 1}) / 2")
                wide = calc(
                    "-", calc("size", d.now(f"first × share^{n - 1}")), calc("*", size, 0.07)
                )  # no room for a word beside a thin bar
                d.note(n + 0.42, middle, who, QUIET, xanchor="left", yanchor="middle", visible=if_positive(wide, True, False))  # fmt: skip
        d.source = "The model puts all rounds into one year. In a real country, they need more time."
        still = words("The first change of spending is ", d.now("first"), ". Each round is ", d.now("share"), " times the round before it. How far do all rounds go? Read the orange line, and then move share.")  # fmt: skip
        return d.finish(
            words("Rounds of spending in ", d.place()),
            d.story([d.outcome("x")], d.shift, still, [{"moved": d.shift, "text": told}]),
            d.sliders(["first", "share"]),
            [*d.equation("multiplier"), *d.equation("x")],
            "each round = the round before it × share",
        )


class Years(Model):
    """Several years of one island, each with its own real interest rate R and its own demand shock a."""

    speak = "level"
    graphs = {"years": "_draw_years"}
    positive = ()

    @property
    def count(self) -> int:
        return sum(i.startswith("R") for i in self._numbers)

    def _draw_years(self) -> Graph:
        """What a visitor sees who knows only the interest rates and the new tools."""
        d, n = Drawing(self), self.count
        t = range(1, n + 1)
        letters = [f"{i}{k}" for k in t for i in "Ra" if k > 1]
        d.shift = letters
        rates, tools = [d.now(f"R{k}") for k in t], [d.now(f"I{k}") for k in t]

        def mean(i: str) -> str:
            return "(" + " + ".join(f"{i}{k}" for k in t) + f") / {n}"

        down = d.now(" + ".join(f"(R{k} - {mean('R')})^2" for k in t))
        across = d.now(" + ".join(f"(R{k} - {mean('R')}) × (I{k} - {mean('I')})" for k in t))
        slope = calc("/", across, calc("most", down, 1e-9))
        ends = [-1, 7]

        def seen_by(**more) -> list:
            """The best straight line through the three points."""
            down = d.now(" + ".join(f"(R{k} - {mean('R')})^2" for k in t), **more)
            across = d.now(" + ".join(f"(R{k} - {mean('R')}) × (I{k} - {mean('I')})" for k in t), **more)
            steep = calc("/", across, calc("most", down, 1e-9))
            return [calc("+", d.now(mean("I"), **more), calc("*", steep, calc("-", e, d.now(mean("R"), **more)))) for e in ends]  # fmt: skip

        each = d.number("each")
        d.line(ends, [20 - each * (e - d.number("r")) for e in ends], GRAY, "new tools when nobody is afraid", dash="dot", width=2)  # fmt: skip
        seen = seen_by()
        d.old(ends, seen_by(start=True), seen, ALONG, "the line of the visitor")
        d.line(ends, seen, ALONG, "the line of the visitor", visible=if_positive(calc("-", down, 1e-6), True, False))
        for k, x, y in zip(t, rates, tools, strict=True):
            d.old_dot(d.start(f"R{k}"), d.start(f"I{k}"), (x, y), hover=f"year {k}")
            d.dot(x, y, f"year {k}", ("top right", "bottom left", "bottom center")[(k - 1) % 3], hover=words(f"<b>year {k}</b><br>real interest rate ", x, "<br>new tools ", y, "<br>demand shock ", d.now(f"a{k}")))  # fmt: skip
        d.note(0.2, 20 - each * (0.2 - d.number("r")), "without fear", QUIET, xanchor="left", yanchor="bottom", yshift=2, xshift=6)  # fmt: skip
        all_ = [v for k in t for v in (d.now(f"I{k}"), d.start(f"I{k}"))]
        low, high = calc("least", 14, calc("-", calc("min", all_), 1)), calc("most", 24, calc("+", calc("max", all_), 1))
        # the name stands at the right end of the line, or where the line leaves the picture
        inside = calc("most", calc("+", low, 0.8), calc("least", calc("-", high, 0.8), seen[1]))
        steep = calc("-", calc("size", calc("-", seen[1], inside)), 1e-6)
        out = if_positive(steep, calc("-", ends[1], calc("/", calc("-", seen[1], inside), if_positive(steep, slope, 1))), ends[1])  # fmt: skip
        d.note(out, inside, "what the visitor sees", ALONG, xanchor=if_positive(steep, "left", "right"), yanchor=if_positive(steep, "middle", "top"), yshift=if_positive(steep, 0, -6), xshift=if_positive(steep, 8, -4))  # fmt: skip
        d.layout["xaxis"] = axis("Real interest rate, R (percent)", range=ends)
        d.layout["yaxis"] = axis("New tools (percent of potential output)", range=[low, high])
        d.layout["margin"] |= {"r": 24}
        points = if_positive(calc("size", calc("-", calc("size", slope), 1)), " points", " point")
        same = calc("-", 0.05, calc("size", slope))
        sees = if_positive(
            calc("-", down, 1e-6),
            if_positive(
                same,
                "A visitor who sees only the points says: interest rates do nothing.",
                words("A visitor who sees only the points says: one more point of interest moves new tools by ", tenth(slope), points, "."),
            ),
            "The rate is the same in every year, so a visitor learns nothing about it.",
        )  # fmt: skip
        truth = words(" In truth, the effect is ", minus(each) if each else 0, " in every year.")
        afraid = [f"a{k}" for k in t if d.number(f"a{k}")]
        still = " Why is the visitor wrong? " + (
            f"In one year, more than the interest rate changed. Take that away: move {afraid[-1]} to 0."
            if len(afraid) == 1 and afraid[0] in letters
            else "Look at the shocks a of the years, and move them."
        )
        right = f" This time the visitor is right, because {'the shocks do not go together with the rate' if afraid else 'only the interest rate changed'}. Move one of the shocks a: is the visitor still right?"
        wrong = calc("-", calc("size", calc("+", slope, each)), 0.05)  # the line of the visitor has another slope
        still = if_positive(calc("-", down, 1e-6), if_positive(wrong, still, right), " Move one of the rates. What does the visitor say then?")
        return d.finish(
            words("What the data of ", d.place(), " hide"),
            d.story(
                [], letters, "", [], if_positive(when("any", 1, -1), words(sees, truth), words(sees, truth, still))
            ),
            d.sliders(letters),
            [],
            f"new tools = 20 − {'' if each == 1 else f'{each:g} × '}(R − r) + what the shock changes for firms",
            height=430,
        )


def years_of(name: str, rates: list[float], shocks: list[float], b: float, r: float) -> Years:
    numbers = {f"{i}{k}": v for k, pair in enumerate(zip(rates, shocks, strict=True), 1) for i, v in zip("Ra", pair, strict=True)}  # fmt: skip
    rows = [f"{i} = {typed(float(v))}" for i, v in numbers.items()] + [f"b = {b:g}", f"r = {r:g}", "each = b / 2"]
    for k in range(1, len(rates) + 1):
        rows += [f"I{k} = 20 - each (R{k} - r) + a{k} / 2", f"x{k} = a{k} - b (R{k} - r)"]
    made = Years("\n".join(rows), name)
    for k in range(1, len(rates) + 1):
        made.meaning |= {f"R{k}": f"real interest rate in year {k}", f"a{k}": f"demand shock in year {k}"}
        made.meaning |= {f"I{k}": f"new tools in year {k}", f"x{k}": f"output gap in year {k}"}
        made.reach = made.reach | {f"R{k}": (0.0, 6.0), f"a{k}": (-8.0, 8.0)}
    return made
