"""The whole economy: tools, ideas, prices, the central bank, and shocks in one model.

Rates, gaps, and growth are in percent, as in the models of the short run. The saving rate is a part of one.
"""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._equations import ALWAYS
from pymacro101._live import Graph, calc, if_positive, level, words
from pymacro101._look import BLUE, GAP, GRAY, INK, axis
from pymacro101._model import Model, Result
from pymacro101._say import goes, minus, tenth, total
from pymacro101.models._make import fast
from pymacro101.models.realcrisis import RealEconomy, crises_world, real_economy
from pymacro101.models.steering import banks_graph, crisis_graph, plans_graph, players_graph, town_map
from pymacro101.models.together import TURNS, draw_game, game, play, shock_plan


class Economy(Model):
    """The long run and the short run in one model: saving moves the path, and shocks move output around it."""

    keywords = (
        "e", "a", "years of a", "premium", "s", "A", "m", "growth", "target", "d", "b", "v", "r", "past π", "K", "path",
        "potential Y",
    )  # fmt: skip
    arguments = {"past π": "start", "years of a": "years", "potential Y": "path"}
    also = {"y": "Y", "k": "K"}
    parts = ("s", "d")
    positive = ("A", "K", "path")
    waits = {"years of a": "a"}
    whole = ("years of a",)
    limits = {"premium": (0, 20, "Worried banks add it to the rate of the central bank.")}
    example = "Y = potential Y (1 + x / 100)"
    columns = ("potential Y", "Y", "x")
    main = "Y"
    meaning = {
        "e": "price shock in year 1",
        "a": "demand shock from year 1",
        "years of a": "years that the demand shock and the premium last",
        "premium": "extra interest of worried banks from year 1",
        "s": "share of the path that becomes new tools",
        "A": "productivity, compared with year 0",
        "growth": "growth of the path from people and ideas, percent a year",
        "d": "share of tools that wear out",
        "K": "tools",
        "path": "output of a calm year, without better ideas",
        "m": "how strongly the central bank answers",
        "v": "how strongly inflation answers to the gap",
        "b": "interest sensitivity",
        "r": "normal real interest rate",
        "target": "inflation target",
        "past π": "inflation of last year",
        "potential Y": "potential output, the path",
        "loan rate": "real interest rate of a loan",
        "x": "output gap",
        "π": "inflation",
        "Y": "output",
        "new tools": "new tools of this year",
        "ΔK": "new tools minus worn tools",
        "Δpath": "growth of the path in units",
        "y": "income per person",
        "k": "tools per person",
        "potential y": "potential income per person",
    }
    rows = [
        "potential Y = A × path",
        "loan rate = r + m (π − target) + premium",
        "x = a − b (loan rate − r)",
        "π = past π + v x + e",
        "Y = potential Y (1 + x / 100)",
        "new tools = (s − (loan rate − r) / 100) potential Y",
        "ΔK = new tools − d K",
        "Δpath = (growth / 100 + ΔK / (3 K)) path",
    ]
    axes = (("s", "Y"), ("e", "π"), ("s", "y"))
    reach = {
        "s": (0.05, 0.5),
        "A": (0.8, 1.5),
        "e": (-4.0, 4.0),
        "a": (-4.0, 4.0),
        "premium": (0.0, 6.0),
        "years of a": (1.0, 8.0),
        "growth": (-1.0, 5.0),
        "m": (0.0, 2.5),
        "target": (0.0, 6.0),
    }
    graphs = {
        "path": "_draw_path",
        "map": "_draw_map",
        "prices": "_draw_prices",
        "banks": "_draw_banks",
        "crisis": "_draw_crisis",
        "game": "_draw_game",
        "players": "_draw_players",
        "plans": "_draw_plans",
        "world": "_draw_world",
    }
    speak = "level"
    years = 40
    when = "rest"
    surprises: int | None = None  # the number of a game: 20 years with shocks that nobody expects

    def _plan(self) -> dict:
        last = "years of a" if "years of a" in self._numbers else 1
        old = "past π" if "past π" in self._numbers else (self._before or self)._numbers.get("target", 0.0)
        some_years = {"first": 1, "last": last, "rest": 0.0}
        plan = {
            "target": {"first": 1, "last": ALWAYS, "rest": old},
            "a": some_years,
            "premium": some_years,
            "e": {"first": 1, "last": 1, "rest": 0.0},
        }
        if "path" in self._numbers:  # better ideas come in year 1
            plan["A"] = {"first": 1, "last": ALWAYS, "rest": 1.0}
        if self.surprises is not None:
            plan |= shock_plan(self.surprises)
        return {i: p for i, p in plan.items() if i in self._numbers}

    def _output(self) -> str:
        """Y for the whole island, or y for one person, as the student typed it."""
        return "Y" if "Y" in self._values or "y" not in self._values else "y"

    def _moment(self, y: str, after: int | str | None):
        """Output of a growing island never rests, so a prediction without a year is for year 40."""
        if after is None and "K" in self._numbers and y in ("Y", "potential Y", "K", "path"):
            after = self.years
        return super()._moment(y, after)

    def _predicted(self, y, guess, first):
        if guess is not None or y not in ("Y", "y", "π", "x"):
            return None
        made = self._draw_prices() if y in ("π", "x") else self._draw_path()
        return self._own(made, first, None, None, y, None)

    # Graphs ---------------------------------------------------------------------------------------

    def _draw_map(self) -> Graph:
        """Year 1 of the island: each part hands a number to the next one."""
        return town_map(self.place, self._usual_numbers())

    def _draw_banks(self) -> Graph:
        """The books of all banks, before and after a loss."""
        return banks_graph(self.place)

    def _draw_crisis(self) -> Graph:
        """A crisis of banks over the years, with the rate of the central bank at zero."""
        return crisis_graph(self.place, self._usual_numbers())

    def _draw_players(self) -> Graph:
        """What different players reach in the game, and your own point."""
        return players_graph(self.place, self._usual_numbers(), self._game_number())

    def _draw_plans(self) -> Graph:
        """Twenty years with your plan, beside the same years without it."""
        return plans_graph(self.place, self._usual_numbers(), self._game_number())

    def _draw_world(self, country: str = "Thailand") -> Graph:
        """Output of real countries after a crisis of their banks."""
        return crises_world(country)

    def _draw_game(self) -> Graph:
        """You are the central bank: a surprise can come in each year, and then you decide."""
        return draw_game(*game(self, self._game_number()))

    def _game_number(self) -> int:
        return 1 if self.surprises is None else self.surprises

    def _usual_numbers(self) -> dict[str, float]:
        """A typed model can have fewer numbers. A side graph then uses those of the library."""
        return USUAL | {i: v for i, v in self._numbers.items() if i in USUAL}

    def python(self, *args, **more):
        if self.surprises is not None:
            raise ValueError("python() shows the model without surprises, so write pm.economy().python().")
        return super().python(*args, **more)

    def simulate(self, years: int | None = None, **values) -> Result:
        """Many values of one letter, or many years, as in the other models.

        islandia.simulate(years=20, R=[2, 2, 3])    the game: your interest rate in each year
        """
        if "R" in values and "R" not in self._numbers:
            if len(values) > 1:
                raise ValueError("The game brings its own surprises, so write only R, for example R=[2, 2, 3].")
            return play(self, self._game_number(), TURNS if years is None else years, values["R"])
        return super().simulate(years, **values)

    def _draw_path(self) -> Graph:
        """Output and its path, beside the distance from the old path."""
        big = self._output()
        self._need("path", big, "potential " + big)
        d = Drawing(self, plan=self._plan())
        surprised = self.surprises is not None
        letters = ("m", "s", "A") if surprised else ("e", "a", "premium", "years of a", "s", "A", "m")
        d.shift = [i for i in letters if i in self._numbers]
        n, path = self.years, "potential " + big
        time = list(range(n + 1))
        moved = {"$": "when", "moved": [*d.now_numbers, "equation"], "then": True, "else": False}
        new, old = d.years(n, big), d.years(n, big, start=True)
        new_path, old_path = d.years(n, path), d.years(n, path, start=True)
        what = "output" if big == "Y" else "income per person"
        d.line(time, old, GRAY, f"<b>before</b>, year %{{x}}<br>{what}: %{{y:,.5~r}}", width=2, dash="dash", visible=moved)  # fmt: skip
        d.line(time, new_path, INK, "year %{x}<br>path: %{y:,.5~r}", width=1.6)
        d.line(time, new, BLUE, f"year %{{x}}<br>{what}: %{{y:,.5~r}}")
        first = d.value_of(d.start(path, year=0))
        most = calc("most", calc("max", new), calc("max", old))
        grows = d.value_of(calc("last", old_path)) > 1.5 * first
        low = 0 if grows else calc("least", 0.93 * first, calc("*", calc("least", calc("min", new), calc("min", old)), 0.98))  # fmt: skip
        top = level((1.25 * d.value_of(calc("last", old_path))) if grows else 1.06 * first, calc("*", most, 1.03))
        d.layout["xaxis"] = axis("Year", range=[0, n])
        d.layout["yaxis"] = axis(f"{what.capitalize()}, {big}" + (" (units)" if big == "Y" else ""), range=[low, top])
        for k, (text, color) in enumerate(((f"<b>{what}</b>", BLUE), ("its path", INK), (if_moved("dashed: before the change"), GRAY))):  # fmt: skip
            d.note(0, top, text, color, xanchor="left", yanchor="top", xshift=6, yshift=-4 - 18 * k)
        # how far output and its path are from the output of the same year without the change
        far = calc("*", calc("-", calc("/", new, old), 1), 100)
        base = calc("*", calc("-", calc("/", new_path, old_path), 1), 100)
        d.line([0, n], [0, 0], INK, "", panel="2", width=1.2, dash="dot")
        d.line(time, base, INK, "year %{x}<br>the path moved by %{y:.2f} percent", panel="2", width=1.6)
        d.line(time, far, BLUE, "year %{x}<br>output moved by %{y:.2f} percent", panel="2")
        up, down = calc("most", 0, calc("max", far)), calc("most", 0, minus(calc("min", far)))
        room = calc("*", calc("+", up, down), 0.12)
        d.layout["xaxis2"] = axis("Year", range=[0, n], anchor="y2")
        d.layout["yaxis2"] = axis("Distance from before the change (percent)", range=[minus(level(1, calc("+", down, room))), level(1, calc("+", up, room))], anchor="x2")  # fmt: skip
        d.two_panels()
        d.layout["margin"] |= {"r": 20}
        end, old_end = calc("last", new), calc("last", old)
        at_end = calc("last", far)
        size = calc("size", far)
        worst = calc("where", size, far)
        year = calc("where", size, time)
        nothing = calc("-", 0.005, calc("max", size))
        most_words = if_positive(
            nothing,
            f"{what} stays on its old path",
            words(
                f"{what} is at most ", _two(calc("size", worst)),
                if_positive(worst, " percent above its old path (year ", " percent below its old path (year "), year, "),",
            ),
        )  # fmt: skip
        unit = " units" if big == "Y" else ""
        tell = [
            most_words,
            words(f"in year {n}, it is ", end, unit, if_positive(nothing, "", words(" and not ", old_end))),
        ]
        gaps = d.years(n, "x")
        rest = calc("-", 0.1, calc("size", at_end))
        scar = calc("min", base)
        notes = [
            {"moved": ["e", "a", "years of a", "premium", "target"], "text": total(d, gaps, n)},
            {
                "moved": ["e", "a", "premium", "target"],
                "text": if_positive(rest, "The shock passes, and the path stays.", ""),
            },
            {
                "moved": ["e", "premium"],
                "text": if_positive(
                    calc("-", minus(scar), 0.05),
                    words("Loans were expensive, so the island built fewer tools: at most, the path itself is ", calc("/", calc("round", calc("*", minus(scar), 100)), 100), " percent lower."),
                    "",
                ),
            },
            {"moved": ["s", "A", "growth"], "text": if_positive(rest, "", "This change stays, because it moves the path.")},
        ]  # fmt: skip
        still = "Fuel becomes expensive in year 1: move e to 3. Then go back to the start, and move s to 0.3. Which change passes, and which one stays?"
        if surprised:
            still = "Twenty years with surprises. Can a central bank keep inflation at its target and the output gap at zero, both at the same time? Move m."  # fmt: skip

            def usual(source: str, **more) -> dict:
                return tenth(calc("/", calc("sum", calc("size", d.years(n, source, first=1, **more))), n))

            tell = [
                goes(d, f"the usual distance of {one}", usual(source), usual(source, start=True), " points")
                for one, source in (("inflation from its target", "π - target"), ("output from its path", "x"))
            ]
            notes = [{"moved": ["m"], "text": "A strong answer to a price shock helps inflation and hurts output. After a demand shock, it helps both."}]  # fmt: skip
        return d.finish(
            words("The whole economy of ", d.place()),
            d.story([], d.shift, still, notes, tell=tell),
            d.sliders(d.shift),
            [],
            f"{big} = {path} × (1 + x / 100): the path of many years, and the gap of one year",
            height=400,
        )

    def _draw_prices(self) -> Graph:
        """Inflation and the output gap of the first years."""
        self._need("prices", "π", "x")
        d = Drawing(self, plan=self._plan())
        letters = ("e", "a", "premium", "years of a", "m", "target")
        d.shift = [i for i in letters if i in self._numbers]
        n = 12
        d.time(["π"], n, colors=(INK,), label="Inflation, π (percent)", room=1.6)
        d.layout["annotations"] = []
        d.line([0, n], [d.now("target") if "target" in d.names else 2] * 2, INK, "", width=1.2, dash="dot")
        d.time(["x"], n, panel="2", colors=(GAP,), label="Output gap, x (percent)", also=[1, -2.5])
        d.two_panels()
        d.layout["margin"] |= {"r": 20}

        def three(source: str) -> dict:
            return words(*(p for y in (1, 2) for p in (_two(d.now(source, year=y)), ", ")), "and ", _two(d.now(source, year=3)))  # fmt: skip

        tell = [
            words("inflation is ", three("π"), " percent in the first three years"),
            words("the output gap is ", three("x"), " percent"),
        ]
        still = (
            "Which shock moves both lines in the same direction, and which one pulls them apart? Move a, and then e."
        )
        return d.finish(
            words("Inflation and the output gap of ", d.place()),
            d.story([], d.shift, still, [], tell=tell),
            d.sliders(d.shift),
            [],
            "the dashed lines are the years without the change",
        )


def if_moved(text: str) -> dict:
    return {"$": "when", "moved": "any", "then": text, "else": ""}


def _two(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


USUAL = {
    "e": 0.0, "a": 0.0, "years of a": 1.0, "premium": 0.0, "s": 0.2, "A": 1.0, "m": 0.5, "growth": 2.0, "target": 2.0,
    "d": 0.1, "b": 2.0, "v": 0.5, "r": 2.0, "past π": 2.0, "K": 1077.0, "path": 700.0,
}  # fmt: skip


def economy(
    e: float = 0,
    a: float = 0,
    years: int = 1,
    premium: float = 0,
    s: float = 0.2,
    A: float = 1,
    m: float = 0.5,
    growth: float = 2,
    target: float = 2,
    d: float = 0.1,
    b: float = 2,
    v: float = 0.5,
    r: float = 2,
    start: float = 2,
    K: float = 1077,
    path: float = 700,
    name: str | None = None,
    surprises: int | None = None,
    country: str | None = None,
    since: int | None = None,
    trust: bool = False,
) -> Economy | RealEconomy:
    """The whole economy: tools and ideas, prices, the central bank, and shocks together.

    pm.economy().plot()                                output and its path over 40 years
    pm.economy(e=3).plot()                             a price shock
    pm.economy().change(s=0.3).plot()                  more new tools in every year
    pm.economy(e=3).plot("map")                        one year: each part hands a number to the next one
    pm.economy(e=3).plot("prices")                     inflation and the output gap
    pm.economy().plot("banks")                         a small loss, and the money of the owners of the banks
    pm.economy().plot("crisis")                        a crisis with a rate of zero, and help that comes early or late
    pm.economy(surprises=7).plot("game")               you are the central bank for 20 years
    pm.economy(surprises=7).plot("players")            different players, and your own point
    pm.economy(surprises=7).plot("plans")              your plan for 20 years: what gets better, and what gets worse
    pm.economy().plot("world", country="Thailand")     real countries after a crisis of their banks
    pm.economy(country="Sweden", since=1991).plot()    a real country beside your simulation

    e, a, premium: a price shock, a demand shock, and the extra interest of worried banks
    years: how long the demand shock and the premium last
    s, d, K: share of the path that becomes new tools, share of tools that wear out, and tools in year 0
    A: productivity from year 1 on, compared with year 0. A = 1.1 means better ideas, by 10 percent.
    growth: growth of the path that comes from people and ideas, in percent a year
    path: output of year 0
    m, target: how strongly the central bank answers, and its inflation target
    b, v, r: how strongly spending and inflation answer, and the normal real interest rate
    start: inflation in year 0
    surprises: any whole number. The same number always brings the same 20 years, so a class can play one game.
    country, since, trust: a real country, the year in which the shock hits it, and if people trust the central bank
    """
    from pymacro101.models.shortrun import _calm

    if country is not None:
        if surprises is not None:
            raise ValueError("A real country brings its own years, so leave out surprises.")
        return real_economy(country, since, {"e": e, "a": a, "premium": premium, "years": years, "trust": trust, "target": target, "m": m, "b": b, "v": v}, name)  # fmt: skip
    if since is not None or trust:
        raise ValueError('since= and trust= belong to a real country, for example pm.economy(country="Sweden", since=1991).')  # fmt: skip
    if surprises is not None and (e, a, years, premium) != (0, 0, 1, 0):
        raise ValueError("The surprises bring their own shocks, so leave out e, a, premium, and years.")
    numbers = {"e": 0, "a": 0, "years of a": years, "premium": 0, "s": s, "A": A, "m": m, "growth": growth}
    numbers |= {"target": target, "d": d, "b": b, "v": v, "r": r, "past π": start, "K": K, "path": path}
    made = _calm(fast(Economy, name or "Islandia", numbers), e=e, a=a, premium=premium)
    return with_surprises(made, surprises)


def plain_economy(**given) -> Economy:
    """The same model as a student types it: potential Y is a number of year 0, and nothing is hidden behind A."""
    name = given.pop("name", "Islandia")
    words_ = {word: letter for letter, word in Economy.arguments.items()}
    numbers = {i: v for i, v in USUAL.items() if i not in ("A", "path")} | {"potential Y": USUAL["path"]}
    numbers |= {words_.get(i, i): v for i, v in given.items()}
    rows = [i.replace("path", "potential Y") for i in Economy.rows if not i.startswith("potential Y")]
    return fast(Economy, name, numbers, rows)


def with_surprises(made: Economy, number: int | None) -> Economy:
    if number is not None:
        shock_plan(number)  # it checks the number
        made.surprises, made.years = number, TURNS
    return made
