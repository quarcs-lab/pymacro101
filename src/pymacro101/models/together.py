"""Two models in one graph: growth from saving beside growth from ideas, and your own central bank beside a rule."""

from __future__ import annotations

import pandas as pd

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing
from pymacro101._live import CLOCK, Engine, Graph, calc, if_positive, level, pick, when, words
from pymacro101._look import ALONG, BLUE, GAP, GRAY, INK, axis
from pymacro101._model import Model, Result
from pymacro101._say import tenth
from pymacro101._steps import both
from pymacro101._words import clean, show, typed


def rename(tree: object, new: dict[str, str]) -> object:
    """The same equation with other names."""
    if isinstance(tree, eq.Name):
        return eq.Name(new.get(tree.name, tree.name))
    if isinstance(tree, eq.Minus):
        return eq.Minus(rename(tree.inside, new))
    if isinstance(tree, eq.Two):
        return eq.Two(tree.sign, rename(tree.left, new), rename(tree.right, new), tree.spoken)
    if isinstance(tree, eq.Call):
        return eq.Call(tree.function, tuple(rename(p, new) for p in tree.parts))
    return tree


def _rows(m: Model, new: dict[str, str]) -> list[str]:
    """The lines of a model as text, with other names for some letters."""
    rows = []
    for x in m._lines:
        name = new.get(x.name or "", x.name)
        if x.name in m._numbers:
            rows.append(f"{name} = {typed(m._numbers[x.name])}")
        else:
            left = name or eq.text(rename(x.left, new))
            rows.append(f"{left} = {eq.text(rename(x.right, new)) if x.right is not None else '?'}")
    return rows


def _names(letters: set[str], word: str) -> dict[str, str]:
    """y becomes "your y", and Δk becomes "Δyour k"."""
    found = {}
    for i in letters:
        for start in ("Δ", "past ", "next "):
            if i.startswith(start):
                found[i] = f"{start}{word} {i[len(start) :]}"
                break
        else:
            found[i] = f"{word} {i}"
    return found


# Growth that fades, and growth that goes on ------------------------------------------------------------------


class TwoWays(Model):
    """An island that saves for tools, beside an island that looks for ideas."""

    speak = "level"
    reach = {"s": (0.02, 0.8), "share": (0.0, 0.5), "z": (0.0, 2.0), "n": (0.0, 0.03)}
    parts = ("share", "n", "s", "d")
    years = 150


def two_ways(ideas: Model, saving: Model) -> Result:
    """Income of both islands, and how fast it grows."""
    for m, row in ((ideas, "ΔA"), (saving, "Δk")):
        if "y" not in m._values or row not in m._values:
            raise ValueError(f"This comparison needs a line for y and a line for {row} in both models.")
    same = {x.name for x in ideas._lines if x.name} & {x.name for x in saving._lines if x.name}
    new = _names(same, "tools")
    made = TwoWays("\n".join([*_rows(ideas, {}), *_rows(saving, new)]), "Two islands")
    made.meaning |= {i: type(ideas).meaning.get(i, "") for i in ("share", "z", "n")}
    made.meaning |= {"s": "saving rate of the first island"}
    paths = Engine(made._lines, made._numbers).path(made._numbers, made.years)
    ys = {"saving": [v[new["y"]] for v in paths], "ideas": [v["y"] for v in paths]}
    index = pd.Index(range(made.years + 1), name="year")
    table = pd.DataFrame({f"income, {i}": [clean(100 * v / y[0]) for v in y] for i, y in ys.items()}, index=index)
    for i, y in ys.items():
        table[f"growth, {i}"] = [float("nan"), *(clean(100 * (b / a - 1)) for a, b in zip(y, y[1:], strict=False))]
    title = "Saving and ideas: income (year 0 = 100), and its growth in percent a year"
    return Result(title, table, lambda: _draw_ways(made, new["y"], ideas._as_taught()))


def _draw_ways(m: Model, tools: str, taught: bool) -> Graph:
    d, n = Drawing(m), m.years
    d.shift = [i for i in ("s", "share", "z", "n") if i in m._numbers]
    d.timed = True
    time, rates = list(range(n + 1)), {}
    incomes, olds, growths = [], [], []
    for y, color, name in ((tools, INK, "saving"), ("y", BLUE, "ideas")):
        two: list = []
        for old in ((), True):
            path = d.years(n, y, start=old)
            income = calc("*", calc("/", path, d.now(y, year=0, start=True)), 100)  # one base for both, so that a loss at once can be seen
            growth = calc("*", calc("-", calc("/", d.years(n, y, start=old, first=1), d.years(n - 1, y, start=old)), 1), 100)  # fmt: skip
            income_hover, growth_hover = f"{name}, year %{{x}}<br>income: %{{y:.0f}}", f"{name}, year %{{x}}<br>growth: %{{y:.2f}} percent"  # fmt: skip
            two.append((income, growth))
            (olds if old else incomes).append(income)
            growths.append(growth)
            if not old:
                rates[name] = calc("last", growth)
        d.old(time, two[1][0], two[0][0], color, income_hover)
        d.old(time[1:], two[1][1], two[0][1], color, growth_hover, "2")
        d.line(time, two[0][0], color, income_hover)
        d.line(time[1:], two[0][1], color, growth_hover, "2")
    a, b = (calc("last", i) for i in incomes)
    higher = calc("-", a, b)
    for end, color, name, up in ((a, INK, "saving", higher), (b, BLUE, "ideas", calc("-", b, a))):
        d.note(n, end, name, color, xanchor="right", yanchor=if_positive(up, "bottom", "top"), yshift=if_positive(up, 6, -6), xshift=-4)  # fmt: skip
    d.layout["xaxis"] = axis("Year", range=[0, n])
    d.layout["yaxis"] = axis(when(d.shift, "Income (100 = year 0 without the change)", "Income per person, year 0 = 100"), range=d.range(olds, incomes, 1.12))
    d.layout["xaxis2"] = axis("Year", range=[0, n], anchor="y2")
    most, least = calc("max", growths[0]), calc("min", growths[0])
    for one in growths[1:]:
        most, least = calc("most", most, calc("max", one)), calc("least", least, calc("min", one))
    ends = [calc("*", level(1, calc("*", least, -1.1)), -1), level(5, calc("*", most, 1.08))]
    d.layout["yaxis2"] = axis("Growth (percent a year)", range=ends, anchor="x2")
    d.two_panels()
    d.layout["margin"] |= {"r": 20}

    def rate(x: dict) -> dict:
        return calc("/", calc("round", calc("*", x, 100)), 100)

    end = words(f"income in year {n} grows by ", rate(rates["saving"]), " percent a year with saving, and by ", rate(rates["ideas"]), " percent with ideas")  # fmt: skip
    if taught:  # only n changes the growth of the very long run, and without new ideas nothing grows
        found, had = (calc("-", f("z × share"), 1e-9) for f in (d.now, d.start))
        people = calc("-", calc("most", d.now("n"), d.start("n")), 1e-9)
        late = [
            {"moved": ["share", "z"], "text": if_positive(found, if_positive(had, when(["n"], "", "Income with ideas takes another path, but in the very long run it grows as fast as before."), "Now there are new ideas, so income grows."), "Without new ideas, income does not grow at all.")},
            {"moved": ["n"], "text": if_positive(both(found, people), "Another growth of the number of people changes the growth from ideas for ever.", "")},
        ]  # fmt: skip
    else:
        late = [{"moved": ["n", "share", "z"], "text": if_positive(calc("-", calc("size", calc("-", rates["ideas"], calc("last", growths[3]))), 0.005), f"The growth from ideas is still different in year {n}.", "")}]  # fmt: skip
    notes = [
        {"moved": ["s"], "text": if_positive(calc("-", d.now("s"), d.start("s")), "More saving lifts income, but the growth fades again.", "Less saving lowers income, and later income comes to rest again.")},
        *late,
    ]  # fmt: skip
    still = "One path grows fast and then stops. Can more saving keep it growing? Move s, and then n."
    story = d.story([], d.shift, still, notes, None, [end])
    return d.finish(
        "Growth that fades, and growth that goes on",
        story,
        d.sliders(d.shift),
        [],
        "tools wear out, but an idea can be used by everybody at the same time",
        ratio="offer",
    )


# A central bank in your hands -----------------------------------------------------------------------------------

TURNS = 20


def surprises(number: int, years: int = TURNS) -> dict[str, dict[str, float]]:
    """The shocks of one game. The same number always brings the same years, so a class can play the same game."""
    if isinstance(number, bool) or not isinstance(number, int) or number < 0:
        raise ValueError("surprises needs a whole number such as 7. The same number always brings the same surprises.")
    state = (number * 2654435761 + 1013904223) % 2**32

    def choose(n: int) -> int:  # a small generator of our own, so that no version of Python changes a game
        nonlocal state
        state = (1664525 * state + 1013904223) % 2**32
        return (state >> 16) % n

    prices, demand = {}, {}
    t, kind = 2 + choose(2), choose(2)
    while t <= years:
        if kind == 0:
            prices[str(t)] = float((3, 2, 4, -2, 3, 2)[choose(6)])
            last = t
        else:
            size, last = float((-4, -3, 3, 2, -2, 4)[choose(6)]), t + choose(3)
            demand |= {str(i): size for i in range(t, min(last, years) + 1)}
        t, kind = last + 2 + choose(2), 1 - kind if choose(4) else kind
    return {"e": prices, "a": demand}


def shock_plan(number: int) -> dict[str, dict]:
    return {i: {"years": years, "rest": 0.0} for i, years in surprises(number).items()}


def _news(number: int) -> list[str]:
    """What people read in the newspaper at the beginning of each year. The last text belongs to the end."""
    found, plan = [], surprises(number)
    for t in range(1, TURNS + 1):
        e, a = plan["e"].get(str(t)), plan["a"].get(str(t))
        if e:
            what = "Fuel becomes expensive" if e > 0 else "Fuel becomes cheap"
            said = f"{what}, and this alone moves inflation by {show(e)} points."
        elif a:
            again = plan["a"].get(str(t - 1)) == a
            what = "want to buy more" if a > 0 else "are afraid and buy less"
            said = f"People {'still ' if again else ''}{what}, and this alone moves output by {show(a)} percent."
        else:
            said = "No news."
        found.append(f"News of year {t}: {said} Choose R.")
    return [*found, ""]


class Game(Model):
    """Twenty years of an economy with two central banks: the rule of the model, and you."""

    speak = "level"
    number = 1


def game(m: Model, number: int, rates: dict[int, float] | None = None) -> tuple[Game, dict[str, dict]]:
    """The model twice, with the same surprises. In your copy, you choose the real interest rate R each year."""
    for i in ("a", "e", "b", "target", "past π"):
        if i not in m._numbers:
            raise ValueError(f"The game needs the number {i} in your model, for example  {i} = {show(NEEDED[i])}")
    for i in ("x", "π"):
        if i not in m._values or i in m._numbers:
            raise ValueError(f"The game needs a line for {i} in your model.")
    stocks = set(eq.moves(m._lines))
    letters = {x.name for x in m._lines if x.name and (x.name not in m._numbers or x.name in stocks)}
    new = _names(letters, "your")
    neutral = m._numbers.get("r", 2.0)
    loans = "loan rate" in new  # in the whole economy, spending answers to the rate of a loan
    own = "your loan rate =" if loans else "your x ="
    mine = [r for r in _rows(m, new) if r.split(" = ")[0] in new.values() and not r.startswith(own)]
    chosen = {f"R{t}": neutral for t in range(1, TURNS + 1)} | {f"R{t}": v for t, v in (rates or {}).items()}
    rows = [*_rows(m, {}), *mine, "R = 2", *(f"{i} = {typed(float(v))}" for i, v in chosen.items())]
    rows += [
        f"your loan rate = R{' + premium' if 'premium' in m._numbers else ''}" if loans else "your x = a - b (R - r)"
    ]
    rows += [] if "r" in m._numbers else ["r = 2"]
    made = Game("\n".join(rows), m.place)
    made.number = number
    return made, shock_plan(number) | {"R": {"letters": list(chosen), "rest": neutral}}


NEEDED = {"a": 0, "e": 0, "b": 2, "target": 2, "past π": 2}


def draw_game(made: Game, plan: dict, year: int = 0) -> Graph:
    d = Drawing(made, plan=plan, year=year)
    time = list(range(TURNS + 1))
    away = []
    points = {"mode": "lines+markers", "marker": {"size": 7}}
    for panel, letter, word, middle, shock in (("", "π", "inflation", "target", "e"), ("2", "x", "output gap", "0", "a")):  # fmt: skip
        rule, mine = d.years(CLOCK, letter), d.years(CLOCK, f"your {letter}")
        d.data.append(
            {"type": "bar", "x": time, "y": d.years(CLOCK, shock), "xaxis": "x" + panel, "yaxis": "y" + panel}
            | {"base": d.now(middle), "marker": {"color": ALONG, "opacity": 0.35}, "width": 0.5}
            | {"hovertemplate": "year %{x}<br>the surprise alone: %{customdata:.0f}<extra></extra>"}
            | {"customdata": d.years(CLOCK, shock)}
        )
        d.line([0, TURNS], [d.now(middle)] * 2, INK, width=1.2, dash="dot", panel=panel)
        d.line(time, rule, GRAY, f"the rule, year %{{x}}<br>{word}: %{{y:.1f}}", panel, width=2)
        d.line(time, mine, BLUE if letter == "π" else GAP, f"you, year %{{x}}<br>{word}: %{{y:.1f}}", panel, **points)
        far = [calc("size", d.years(CLOCK, f"{i} - {middle}")) for i in (letter, f"your {letter}")]
        away.append([calc("/", calc("sum", i), CLOCK) for i in far])
        size = level(5, calc("*", calc("most", calc("max", far[0]), calc("max", far[1])), 1.1))
        ends = [calc("-", d.now(middle), size), calc("+", d.now(middle), size)]
        d.layout["yaxis" + panel] = axis(f"{word.capitalize()} (percent)", range=ends) | ({"anchor": "x2"} if panel else {})  # fmt: skip
        d.layout["xaxis" + panel] = axis("Year", range=[0, TURNS + 0.5]) | ({"anchor": "y2"} if panel else {})
        d.note(0.4, ends[1], f"<b>you</b>, <span style='color:{GRAY}'>the rule</span>, and <span style='color:{ALONG}'>surprises</span>", BLUE if letter == "π" else GAP, panel, xanchor="left", yanchor="top", yshift=-2)  # fmt: skip
    d.two_panels()
    d.layout["margin"] |= {"r": 20}

    def one(source: str) -> dict:
        return tenth(d.now(source, year=CLOCK))

    (rule_π, your_π), (rule_x, your_x) = away
    target = d.now("target")
    hello = words("You are the central bank for 20 years, and you choose the real interest rate R. Can you keep the output gap near 0 and inflation near its target of ", target, " percent? R = ", d.now("r"), " neither pushes nor slows the economy. In this game, your rate has no lower limit.")  # fmt: skip
    now = words("Year ", CLOCK, ": you chose R = ", one("R"), ", so inflation is ", one("your π"), " and the output gap ", one("your x"), ". The rule chose ", one("(a - x) / b + r"), ", with inflation ", one("π"), " and a gap of ", one("x"), ".")  # fmt: skip
    small = 0.05  # one goal closer than the rule, or both, or none
    wins = [if_positive(calc("-", calc("-", r, y), small), 1, 0) for r, y in ((rule_π, your_π), (rule_x, your_x))]
    loses = [if_positive(calc("-", calc("-", y, r), small), 1, 0) for r, y in ((rule_π, your_π), (rule_x, your_x))]
    won, lost = calc("+", *wins), calc("+", *loses)
    verdict = if_positive(
        won,
        if_positive(
            lost,
            "You are closer to one goal, and the rule is closer to the other one. Which result do the families of the island like better?",
            "You are closer to the goals than the rule. Which surprises could you cancel completely?",
        ),
        if_positive(
            lost,
            "The rule is closer to the goals. Which surprises can a central bank cancel completely, and which ones can it not?",
            "You and the rule did equally well.",
        ),
    )
    end = words("After 20 years, your usual distances are ", _hundredth(your_x), " percent for output and ", _hundredth(your_π), " points for inflation. The rule has ", _hundredth(rule_x), " and ", _hundredth(rule_π), ". ", verdict)  # fmt: skip
    first = if_positive(CLOCK, if_positive(calc("-", CLOCK, TURNS - 0.5), end, now), hello)
    news = pick(CLOCK, _news(made.number))
    graph = d.finish(
        words("Your turn: steer the economy of ", d.place()),
        d.story([], [], news, [], first),
        [],
        [],
        "x = a − b (R − r), and inflation follows the gap",
    )
    graph._picture.game = {
        "letters": [f"R{t}" for t in range(1, TURNS + 1)],
        "values": [clean(-6 + i / 4) for i in range(73)],
        "words": "real interest rate, percent",
        "letter": "R",
    }
    return graph


def _hundredth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


def play(m: Model, number: int, years: int, rates: object) -> Result:
    """The same game in Python: a list of interest rates, one for each year."""
    if isinstance(rates, (int, float, str)) or rates is None:
        raise ValueError("Write one interest rate for each year in square brackets, for example R=[2, 2, 3].")
    if not isinstance(rates, dict):
        rates = dict(enumerate(rates, start=1))
    if years != TURNS or not all(isinstance(t, int) and 1 <= t <= TURNS for t in rates):
        raise ValueError(f"The game has {TURNS} years: .simulate(years={TURNS}, R=[2, 2, 3]). Years without a number get the last one.")  # fmt: skip
    last, every = m._numbers.get("r", 2.0), {}
    for t in range(1, TURNS + 1):
        last = every[t] = Model._number(m, "R", rates.get(t, last))
    made, plan = game(m, number, every)
    path = Engine(made._lines, made._numbers, plan).path(made._numbers, TURNS)
    names = {"e": "e", "a": "a", "R": "your R", "your π": "your π", "your x": "your x", "π": "rule π", "x": "rule x"}
    table = pd.DataFrame({new: [clean(v[i]) for v in path] for i, new in names.items()}, index=pd.Index(range(TURNS + 1), name="year"))  # fmt: skip
    return Result(
        f"{m.place}: 20 years with the surprises of game {number}", table, lambda: draw_game(made, plan, TURNS)
    )
