"""Real countries beside the whole economy: one country next to a simulation, and output after a crisis of banks."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from pymacro101._data import BANK, CRISES, PENN, data
from pymacro101._draw import Drawing
from pymacro101._live import NAME, THE_NAME, Graph, calc, if_positive, level, pick, when, words
from pymacro101._look import ALONG, BLUE, GRAY, INK, axis
from pymacro101._model import Model, Result
from pymacro101._say import minus, tenth
from pymacro101._words import clean, the, typed
from pymacro101.models._make import fast
from pymacro101.models.countries import _cloud, _cycles, _find

BEFORE, AFTER, PEOPLE = 10, 10, 1.0  # years around a crisis, and millions of people in 2000
# the World Bank shows no crisis for these two, and its source has some
WITHOUT = ("Romania", "Democratic Republic of the Congo")
PLACES = list(range(10, 91, 5))  # from the unlucky countries to the lucky ones
FIRST, LAST, NEWEST = 1981, 2023, 2024
SHOWN, SCORED = 6, 3  # years of the simulation, and the years that the words compare


# Output after a crisis of banks ------------------------------------------------------------------------


@lru_cache
def _distances() -> pd.DataFrame:
    """Output of each country around each possible year, compared with the path of the nine years before."""
    d = data("penn")
    people = d[d.year == 2000].set_index("country").pop_millions
    logs = np.log(d.pivot(index="year", columns="country", values="output_millions"))
    rows = {}
    for c in logs:
        if c in WITHOUT or not people.get(c, 0) >= PEOPLE:
            continue
        s = logs[c]
        for t in range(int(s.index[0]) + BEFORE, int(s.index[-1]) - AFTER + 1):
            part = s.loc[t - BEFORE : t + AFTER]
            if part.notna().all():
                growth = (s[t - 1] - s[t - BEFORE]) / (BEFORE - 1)
                rows[c, t] = [100 * (np.exp(s[y] - s[t - 1] - growth * (y - t + 1)) - 1) for y in range(t - 1, t + AFTER + 1)]  # fmt: skip
    index = pd.MultiIndex.from_tuples(rows, names=["country", "start"])
    return pd.DataFrame(list(rows.values()), index=index, columns=range(-1, AFTER + 1))


@lru_cache
def _after() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The crises, and for each of them the country in the middle among those without a crisis in the same years."""
    every, crises = _distances(), data("bank crises")
    starts = {(c, int(t)) for c, t in zip(crises.country, crises.start, strict=True)}
    near = {(c, t + k) for c, t in starts for k in range(-AFTER, AFTER + 1)}
    calm = every[[k not in near for k in every.index]].groupby(level="start").median()
    hit = every[[k in starts for k in every.index]]
    others = pd.DataFrame([calm.loc[t] for _, t in hit.index], index=hit.index)
    return hit, others


def crises_world(country: str) -> Graph:
    """The country in the middle after a crisis of banks, or another place in the line of all countries."""
    hit, others = _after()
    names = [f"{c}, {t}" for c, t in hit.index]
    found = _find(country, sorted({c for c, _ in hit.index}), "bank crises", f" with a crisis, output for ten years before it and ten years after it, and at least {PEOPLE:g} million people") if country not in names else None  # fmt: skip
    me = country if found is None else max(i for i in names if i.startswith(found + ", "))
    model, d, places = _cloud(me, names, {"place": 50.0}, 0)
    places["label"] = "Find a crisis"
    model.reach = model.reach | {"place": (10.0, 90.0)}
    model.limits = model.limits | {"place": (10, 90, "50 is the middle of all crises.")}
    model.whole = ("place",)
    model.meaning = model.meaning | {"place": "place in the line of all crises, from the worst to the best"}
    d.meaning["place"] = model.meaning["place"]
    d.shift = ["place"]
    years, spot = list(range(-1, AFTER + 1)), calc("/", calc("-", d.now("place"), PLACES[0]), 5)

    def lines(t: pd.DataFrame) -> list[list[float]]:
        return [[round(float(v), 2) for v in np.percentile(t, p, axis=0)] for p in PLACES]

    line, calm = pick(spot, lines(hit)), [round(float(v), 2) for v in others.median()]
    mine = pick(d.now("me"), d.table("one", [[round(float(v), 2) for v in row] for row in hit.to_numpy()]))
    d.line([-1, AFTER], [0, 0], INK, "", width=1.2, dash="dot")
    d.line(years, calm, GRAY, "no crisis of banks<br>year %{x}: %{y:.1f} percent", width=2.4)
    d.line(years, mine, BLUE, words(NAME, "<br>year %{x}: %{y:.1f} percent"), width=1.8)
    d.line(years, line, ALONG, "after a crisis of banks<br>year %{x}: %{y:.1f} percent", width=3)
    top = level(15, calc("*", calc("most", calc("max", line), calc("max", mine)), 1.1))
    top = calc("+", top, calc("*", top, 0.5))
    low = level(15, calc("*", minus(calc("least", calc("min", line), calc("min", mine))), 1.1))
    d.layout["xaxis"] = axis("Years after the start of the crisis", range=[-1.2, AFTER + 0.2], dtick=1, zeroline=False)
    d.layout["yaxis"] = axis("Distance of output from its old path (percent)", range=[minus(low), top])
    d.layout["margin"] |= {"r": 20}
    middle = calc("-", 0.5, calc("size", calc("-", d.now("place"), 50)))
    place = words("place ", d.now("place"), " of 100")
    who, key = if_positive(middle, "the middle of all crises", place), if_positive(middle, "the middle", place)
    for k, (text, color) in enumerate(((words("<b>after a crisis: ", key, " in each year</b>"), ALONG), ("no crisis: the middle in each year", GRAY), (NAME, BLUE))):  # fmt: skip
        d.note(-1.2, top, text, color, xanchor="left", yanchor="top", xshift=6, yshift=-4 - 18 * k)
    below = int((hit[AFTER] < 0).sum())
    first = words(
        "One year after the start, output is ", _side(pick(2, line)), " the old path in ", who, ", and after ten years ", _side(calc("last", line)), " it. ",
        f"After ten years, output was below the old path in {below} of the {len(hit)} crises.",
    )  # fmt: skip
    still = "Does output come back to its old path, as in the model? Move place: how different are the lucky and the unlucky countries?"  # fmt: skip
    d.source = f"The orange line is not one country, because another crisis can stand at this place in each year. To draw the old path, each country keeps the growth that it had in nine earlier years. Other things happened in the same years, so not all of the distance comes from the crisis. Countries with at least one million people. Data: {CRISES}. {PENN}."  # fmt: skip
    return d.finish(
        f"What happens after a crisis of banks? {len(hit)} crises since {min(t for _, t in hit.index)}",
        d.story([], [], still, [], first),
        d.sliders(["place"]),
        [],
        "distance of output from the path that the country had before",
        places=places,
        height=430,
    )


def _side(x: object) -> dict:
    return words(tenth(calc("size", x)), if_positive(x, " percent above", " percent below"))


# One country beside a simulation -----------------------------------------------------------------------


@lru_cache
def _facts() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The output gap and inflation: one column for each country."""
    gaps = _cycles()[1]
    rates = data("prices").pivot(index="year", columns="country", values="inflation")
    good = [c for c in gaps if c in rates and rates[c].notna().sum() >= 20]
    return gaps[good].loc[FIRST - 1 :], rates[good].loc[FIRST - 1 :]


class RealEconomy(Model):
    """A real country, and a simulation that starts in a year of your choice."""

    speak = "level"
    dates = ("since",)
    whole = ("since", "years of a")
    switches = {"trust": ("people expect the inflation of last year", "people trust the target of the bank")}
    limits = {
        "since": (FIRST, NEWEST - SCORED, "The simulation needs some years of data after it."),
        "years of a": (1, 8, "It is a number of years."),
        "premium": (0, 20, "It is the extra interest that worried banks ask for."),
        "b": (0.01, 10, "This graph needs people who answer to the interest rate."),
    }
    reach = {
        "since": (float(FIRST), float(NEWEST - SCORED)),
        "a": (-10.0, 6.0),
        "e": (-4.0, 8.0),
        "premium": (0.0, 8.0),
        "years of a": (1.0, 6.0),
        "target": (0.0, 10.0),
    }
    meaning = {
        "me": "the country",
        "since": "year in which the shock hits the island",
        "a": "demand shock",
        "e": "price shock in the first year",
        "premium": "extra interest of worried banks",
        "years of a": "years that the demand shock and the premium last",
        "trust": "people trust the bank and expect its target",
        "target": "inflation in a normal year",
        "m": "how strongly the central bank answers",
        "b": "interest sensitivity",
        "v": "how strongly inflation answers to the gap",
    }
    arguments = {"years of a": "years"}
    graphs = {"path": "_draw_path", "world": "_draw_world"}
    worlds = ()
    country = ""

    @property
    def data(self) -> pd.DataFrame:
        gaps, rates = _facts()
        made = pd.DataFrame({"output gap": gaps[self.country], "inflation": rates[self.country]}).round(1)
        made.index = pd.Index([str(i) for i in made.index], name="year")
        return made.dropna()

    def solve(self) -> Result:
        return Result(f"{self.name}: the output gap and inflation, in percent", self.data, self.plot)

    def _nothing(self, *_args, **_values):
        raise ValueError("A real country is past, so only the simulation beside it can change: .change(a=-2) or the sliders in .plot(). For a prediction, start with pm.economy().")  # fmt: skip

    predict = simulate = check = compare = equations = steps = python = _nothing

    def _draw_path(self) -> Graph:
        """The gap and inflation of the country, and of the island with your shocks."""
        return _beside(self)

    def _draw_world(self) -> Graph:
        """This country among all countries with a crisis of banks."""
        return crises_world(self.country)


def real_economy(country: str, since: int | None, given: dict[str, float], name: str | None) -> RealEconomy:
    names = sorted(_facts()[0])
    found = _find(country, names, "prices", ", output for each year since 1970, or at least one million people")
    since = 2009 if since is None else since
    if isinstance(since, bool) or not isinstance(since, (int, np.integer)) or not FIRST <= since <= NEWEST - SCORED:
        raise ValueError(f"since= needs a year from {FIRST} to {NEWEST - SCORED}, such as since=1997, not {since!r}.")
    numbers = {"me": float(names.index(found)), "since": float(since), "a": 0.0, "premium": 0.0, "e": 0.0}
    numbers |= {"years of a": given["years"], "trust": float(bool(given["trust"])), "target": given["target"]}
    numbers |= {i: given[i] for i in ("m", "b", "v")}
    made = fast(RealEconomy, name or found, numbers, [])
    made.country = found
    shocks = {i: given[i] for i in ("a", "e", "premium") if given[i]}
    if shocks:
        made = made.change(**shocks, name=name or found)
        made.country = found
    return made


def _beside(real: RealEconomy) -> Graph:
    gaps, rates = _facts()
    names, years = sorted(gaps), [int(t) for t in range(FIRST - 1, NEWEST + 1)]
    letters = ["since", "a", "e", "premium", "years of a", "trust", "target"]
    others = {i: real[i] for i in letters}
    before = {i: (real._before or real)[i] for i in letters}
    b, v, m = (typed(real[i]) for i in ("b", "v", "m"))
    rows = [
        "past drift = 0",  # inflation of last year, compared with a normal year
        "expected = target + (1 − trust) × past drift",
        # the bank sees a demand shock and a premium in time, follows its rule for prices, and stops at zero
        f"free = 0 − {b} × {m} × (expected + e − target) / (1 + {b} × {m} × {v})",
        f"wants = 2 + (a − free) / {b} − premium",
        "R = max(wants, 0 − expected)",
        "i = R + expected",
        f"x = a − {b} (R + premium − 2)",
        f"π = expected + {v} x + e",
        "drift = π − target",
    ]

    def text(numbers: dict[str, float]) -> str:
        me = {"me": float(names.index(real.country))}
        return "\n".join([*(f"{i} = {typed(float(n))}" for i, n in (me | numbers).items()), *rows])

    once = {"first": 1, "last": 1, "rest": 0.0}
    plan = {"e": once, "a": once | {"last": "years of a"}, "premium": once | {"last": "years of a"}}
    model, old = Model(text(others), real.name), Model(text(before), real.name)
    for one in (model, old):
        for word in ("speak", "dates", "whole", "switches", "limits", "reach", "meaning"):
            setattr(one, word, getattr(RealEconomy, word))
    d = Drawing(model, before=old, plan=plan)
    here = {i: float(n) for n, i in enumerate(names)}
    places = {"label": "Find a country", "stays": True, "list": [{"name": i, "the": the(i), "numbers": {"me": here[i]}} for i in names]}  # fmt: skip
    since, me = d.now("since"), d.now("me")
    offset = calc("-", since, FIRST - 1)
    xs = [calc("+", since, k - 1) for k in range(SHOWN + 1)]
    window = calc("*", calc("above", years, calc("-", since, 2.5)), calc("above", calc("+", since, SHOWN - 0.5), years))
    facts, scores = [], []
    panels = (("", gaps, "x", 0, "Output gap, x (percent)"), ("2", rates, "π", 1, "Inflation, π (percent)"))
    for panel, table, letter, k, title in panels:
        values = table.reindex(years)
        seen = [[None if pd.isna(n) else clean(round(float(n), 2)) for n in values[c]] for c in names]
        full = [[clean(round(float(n), 2)) for n in values[c].bfill().ffill()] for c in names]
        row, whole = pick(me, d.table(f"seen {letter}", seen)), pick(me, d.table(f"full {letter}", full))
        model_line = d.years(SHOWN, letter)
        d.line(years, row, INK, words(NAME, ", %{x}: %{y:.1f} percent"), panel=panel, mode="lines+markers", marker={"size": 6})  # fmt: skip
        d.line(xs, model_line, BLUE, "island, %{x}: %{y:.1f} percent", panel=panel, dash="dot", mode="lines+markers", marker={"size": 7})  # fmt: skip
        inside = calc("*", whole, window)
        up = level(4, calc("*", calc("most", calc("max", inside), calc("max", model_line)), 1.75))
        down = level(4 if not k else 1, calc("*", calc("most", 0, minus(calc("least", calc("min", inside), calc("min", model_line)))), 1.12))  # fmt: skip
        d.layout["xaxis" + panel] = axis("Year", range=[calc("-", since, 2.3), calc("+", since, SHOWN - 0.7)], dtick=2, zeroline=False) | ({"anchor": "y2"} if panel else {})  # fmt: skip
        d.layout["yaxis" + panel] = axis(title, range=[minus(down), up], zerolinewidth=1.6) | ({"anchor": "x2"} if panel else {})  # fmt: skip
        left = {"xanchor": "left", "yanchor": "top", "xshift": 5}
        d.note(calc("-", since, 2.3), up, words("<b>", NAME, "</b>"), INK, panel, **left, yshift=-3)
        d.note(calc("-", since, 2.3), up, "dotted: the island", BLUE, panel, **left, yshift=-21)
        real_ones = [pick(calc("+", offset, j), whole) for j in range(SCORED)]
        island = d.years(SCORED, letter, first=1)
        facts.append((real_ones, island))
        scores.append(calc("/", calc("sum", calc("size", calc("-", real_ones, island))), SCORED))
    d.two_panels()
    d.layout["margin"] |= {"r": 20}

    def three(values: object) -> dict:
        return words(tenth(pick(0, values)), ", ", tenth(pick(1, values)), ", and ", tenth(pick(2, values)))

    told = words(
        "In the three years from ", words(pick(offset, [str(t) for t in years])), ", the output gap was ", three(facts[0][0]), " percent in ", THE_NAME, ", and it is ", three(facts[0][1]), " on the island. ",
        "Inflation was ", three(facts[1][0]), " percent, and on the island it is ", three(facts[1][1]), ". ",
        "The usual distance between the two is ", tenth(scores[0]), " for the gap and ", tenth(scores[1]), " for inflation.",
    )  # fmt: skip
    moved = when(["a", "e", "premium"], 1, -1)
    shocked = calc("+", calc("size", d.now("a")), calc("+", calc("size", d.now("e")), d.now("premium")))
    still = "The island has no shock yet. Which shock hit this country, and how large was it? Write down your prediction, and then move the sliders."  # fmt: skip
    d.source = f"The output gap depends on the trend that one draws. A line that fits does not prove that the story is right. Data: {PENN}. {BANK}."  # fmt: skip
    return d.finish(
        words("Can the island explain ", THE_NAME, "?"),
        d.story([], [], "", [], if_positive(calc("+", shocked, calc("most", moved, 0)), told, still)),
        d.sliders(letters),
        [],
        "the central bank of this island cancels demand shocks at once, follows its rule for prices, and stops at a rate of zero",
        places=places,
        height=430,
    )
