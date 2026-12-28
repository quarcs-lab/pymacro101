"""The trade balance of a country: what it saves, what it invests, and what it owes to others."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GAP, INK, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import minus, tenth
from pymacro101._words import typed
from pymacro101.models._make import fast
from pymacro101.models.island import bars
from pymacro101.models.prices import _ask
from pymacro101.models.realtrade import RealBalance, balance_world, real_balance

TAXES, SOLD = 119.0, 140.0  # Islandia in year 0, in units: taxes, and exports
RETURN, CALM = 0.04, 14.0  # interest on loans abroad, and the trade balance of a calm year
YEARS = 10
SMALL = 0.0005


def _units(x: object) -> dict:
    return words(tenth(x), " units")


class Balance(Model):
    """Output, its uses, and the goods that are left for other countries."""

    keywords = ("Y", "C", "G", "I")
    positive = ("Y",)
    limits = dict.fromkeys(("C", "G", "I"), (0, None, "It is a number of units of goods."))
    example = "NX = S − I"
    meaning = {
        "Y": "output",
        "C": "consumption of families",
        "G": "goods for the government",
        "I": "new tools",
        "S": "saving of the country",
        "NX": "trade balance",
    }
    rows = ["S = Y − C − G", "NX = S − I"]
    axes = (("I", "NX"), ("C", "S"))
    reach = {"Y": (500.0, 900.0), "C": (300.0, 540.0), "G": (60.0, 200.0), "I": (60.0, 240.0)}
    graphs = {"balance": "_draw_balance", "uses": "_draw_uses", "tariff": "_draw_tariff", "loan": "_draw_loan", "world": "_draw_world"}  # fmt: skip
    speak = "level"

    def _now(self, graph: str) -> dict[str, float]:
        """The numbers for a graph that asks another question about the same island."""
        self._need(graph, "Y", "C", "G", "I", "S", "NX")
        now = {i: self[i] for i in ("Y", "C", "G", "I")}
        if abs(self["NX"] - (now["Y"] - now["C"] - now["G"] - now["I"])) > 1e-6:
            raise ValueError(f"The graph {graph!r} is for the equations S = Y − C − G and NX = S − I.")
        return now

    def _draw_balance(self) -> Graph:
        """Saving, new tools, and the trade balance."""
        self._need("balance", "S", "I", "NX")
        d = Drawing(self)
        order = [i for i in ("I", "C", "G", "Y") if i in d.now_numbers]
        letters = order + [i for i in d.now_numbers if i not in order]
        s, i, nx = (d.now(k) for k in ("S", "I", "NX"))
        olds = [d.start(k) for k in ("S", "I", "NX")]
        bars(d, ["saving, S", "new tools, I", "trade<br>balance, NX"], [0, 0, 0], [s, i, nx], [BLUE, SHIFT, GAP], start=([0, 0, 0], olds))  # fmt: skip
        d.data[-1]["marker"]["color"] = [BLUE, SHIFT, if_positive(nx, GAP, ALONG)]
        all_of = [s, i, nx, *olds]
        top = level(180, calc("*", calc("max", all_of), 1.2))
        low = minus(level(40, calc("*", minus(calc("min", all_of)), 1.6)))
        d.layout["xaxis"] = axis("", showgrid=False, zeroline=False, tickangle=0)
        d.layout["yaxis"] = axis("Units in one year", range=[low, top], zerolinewidth=1.6)
        d.layout["margin"] |= {"r": 20, "b": 58}
        place = d.place()
        told = words(
            _capital(self.place), " saves ", _units(s), " and builds new tools for ", _units(i), ". ",
            if_positive(
                calc("-", nx, SMALL),
                words("The other ", _units(nx), " go to other countries, so it has a trade surplus."),
                if_positive(
                    calc("-", minus(nx), SMALL),
                    words("The ", _units(minus(nx)), " that are missing come from other countries, so it has a trade deficit."),
                    "Nothing is left for other countries, and nothing is missing.",
                ),
            ),
        )  # fmt: skip
        more, less = calc("-", i, olds[1]), calc("-", olds[0], s)
        change = when(
            "any",
            words(
                if_positive(calc("-", more, SMALL), words(" The island has ", _units(more), " more of new tools than before."), if_positive(calc("-", minus(more), SMALL), words(" The island has ", _units(minus(more)), " less of new tools than before."), "")),
                if_positive(calc("-", less, SMALL), words(" It saves ", _units(less), " less."), if_positive(calc("-", minus(less), SMALL), words(" It saves ", _units(minus(less)), " more."), "")),
            ),
            "",
        )  # fmt: skip
        still = "Build a fleet: move I to 175. Then put it back, and give a feast: move C to 455. What is the same, and what is different?"  # fmt: skip
        return d.finish(
            words("What ", place, " saves, builds, and trades"),
            d.story([], [], "", [], _ask(words(told, change), still)),
            d.sliders(letters),
            [*d.equation("S"), *d.equation("NX")],
            "NX = S − I",
            height=400,
        )

    def _predicted(self, y, guess, first):
        bar = {"S": "saving, S", "NX": "trade<br>balance, NX"}.get(y)
        return self._own(self._draw_balance(), first, bar, guess, y, guess) if bar else None

    def _draw_uses(self) -> Graph:
        """Where the savings of families go."""
        return uses_graph(self.place, self._now("uses"))

    def _draw_tariff(self) -> Graph:
        """A tariff that keeps imports away, while saving and new tools stay."""
        return tariff_graph(self.place, self._now("tariff"))

    def _draw_loan(self) -> Graph:
        """What the country owns or owes abroad, year by year."""
        return loan_graph(self.place, self._now("loan"))

    def _draw_world(self, country: str = "China") -> Graph:
        """Saving and investment of real countries."""
        return balance_world(country)


def _capital(place: str) -> str:
    return place[0].upper() + place[1:]


class Harbor(Model):
    """The numbers of pm.balance() with other questions."""

    speak = "level"
    limits = dict.fromkeys(("C", "G", "I", "T"), (0, None, "It is a number of units of goods.")) | {
        "cut": (0, SOLD, f"The island sells {SOLD:g} units, so its exports cannot fall by more."),
    }
    parts = ("return",)
    meaning = Balance.meaning | {
        "T": "taxes",
        "cut": "imports that the tariff keeps away",
        "first": "trade balance in year 0",
        "later": "trade balance in each later year",
        "return": "interest that loans abroad earn or cost, as a part of one",
    }
    reach = Balance.reach | {
        "T": (60.0, 200.0),
        "cut": (0.0, 80.0),
        "first": (-60.0, 60.0),
        "later": (-30.0, 30.0),
        "return": (0.0, 0.1),
    }


def _side(name: str, numbers: dict[str, float], rows: list[str]) -> Harbor:
    return Harbor("\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows]), name)


def uses_graph(name: str, now: dict[str, float]) -> Graph:
    """Two columns of the same height: who gives goods to the pot of savings, and who takes them."""
    rows = ["F = Y − T − C", "D = G − T", "NX = Y − C − G − I"]
    d = Drawing(_side(name, now | {"T": TAXES}, rows))
    families, lack, nx = d.now("F"), d.now("D"), d.now("NX")

    def only(x: object) -> dict:
        return calc("most", x, 0)

    parts = (
        (0, only(families), "families", BLUE),
        (0, only(minus(lack)), "government", INK),
        (0, only(minus(nx)), "abroad", ALONG),
        (1, d.now("I"), "new tools", SHIFT),
        (1, only(nx), "abroad", GAP),
        (1, only(lack), "government", INK),
        (1, only(minus(families)), "families", BLUE),
    )
    under: dict[int, object] = {0: 0, 1: 0}
    thin: dict[int, list] = {0: [], 1: []}
    top = level(190, calc("*", calc("+", calc("+", only(families), only(minus(lack))), only(minus(nx))), 1.12))
    was = [d.start(i) for i in ("F", "D", "NX", "I")]
    was_parts = (only(was[0]), only(minus(was[1])), only(minus(was[2])), was[3], only(was[2]), only(was[1]), only(minus(was[0])))  # fmt: skip
    old_under: dict[int, object] = {0: 0, 1: 0}
    for (x, tall, *_), old in zip(parts, was_parts, strict=True):  # each part as it was, behind the column
        d.frame([x], [old], [tall], [old_under[x]], [under[x]], width=0.98, visible=if_positive(calc("-", old, SMALL), True, False))  # fmt: skip
        old_under[x], under[x] = calc("+", old_under[x], old), calc("+", under[x], tall)
    under = {0: 0, 1: 0}
    for x, tall, text, color in parts:
        d.data.append({"type": "bar", "x": [x], "y": [tall], "base": [under[x]], "width": 0.9, "marker": {"color": color, "line": {"color": "white", "width": 2}}, "hovertemplate": f"{text}: %{{y:.4~g}} units<extra></extra>"})  # fmt: skip
        middle = calc("+", under[x], calc("/", tall, 2))
        inside = calc("-", tall, calc("*", top, 0.05))
        d.note(x, middle, if_positive(inside, words(f"{text}: ", tenth(tall)), ""), "white", bgcolor="rgba(0,0,0,0)")
        # a part that is too thin for its name has it above the column
        thin[x].append(if_positive(inside, "", if_positive(calc("-", tall, SMALL), words(f"{text}: ", tenth(tall), " "), "")))  # fmt: skip
        under[x] = calc("+", under[x], tall)
    for x in (0, 1):
        d.note(x, under[x], words(*thin[x]), INK, yanchor="bottom", yshift=2)
    d.layout["barmode"] = "overlay"
    d.layout["xaxis"] = axis("", range=[-0.55, 1.55], tickvals=[0, 1], ticktext=["who saves<br>or lends", "where it goes"], showgrid=False, zeroline=False, tickangle=0)  # fmt: skip
    d.layout["yaxis"] = axis("Units in one year", range=[0, top])
    d.layout["margin"] |= {"r": 20, "b": 58}
    more = calc("-", d.now("T"), d.start("T"))  # with the same C, a tax does not reach the trade balance
    taxed = when(["T"], if_positive(more, "They consume as before, so they pay the higher tax from their savings. ", "They consume as before, so they save all of the lower tax. "))  # fmt: skip
    told = words(
        if_positive(calc("-", families, SMALL), words("Families save ", _units(families), ". ", when(["C"], "", taxed)), if_positive(calc("-", minus(families), SMALL), words("Families use ", _units(minus(families)), " more than their income after taxes. "), "Families save nothing. ")),
        if_positive(calc("-", lack, SMALL), words("The government uses ", _units(lack), " more than its taxes. "), if_positive(calc("-", minus(lack), SMALL), words("The government saves ", _units(minus(lack)), if_positive(calc("-", families, SMALL), " too. ", ". ")), "The government uses exactly its taxes. ")),
        "New tools take ", _units(d.now("I")), ". ",
        if_positive(calc("-", nx, SMALL), words("What is left, ", _units(nx), ", goes to other countries."), if_positive(calc("-", minus(nx), SMALL), words("This is more than the island saves, so ", _units(minus(nx)), " come from other countries."), "Nothing is left.")),
    )  # fmt: skip
    still = "Both columns are always equally high. Move C or I. When do other countries change to the left side?"
    return d.finish(
        words("Where the savings of ", d.place(), " go"),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["C", "I", "G", "T", "Y"]),
        [],
        "saving of families = Y − T − C",
        height=430,
    )


def tariff_graph(name: str, now: dict[str, float]) -> Graph:
    """Exports and imports, when a tariff keeps some goods away."""
    rows = ["NX = Y − C − G − I", f"imports = max(0, {SOLD:g} − cut − NX)", "exports = imports + NX"]
    d = Drawing(_side(name, now | {"cut": 0.0}, rows))
    out, into, nx = (d.now(i) for i in ("exports", "imports", "NX"))
    olds = [d.start("exports"), d.start("imports"), d.start("NX")]
    bars(d, ["exports", "imports", "trade<br>balance, NX"], [0, 0, 0], [out, into, nx], [INK, ALONG, GAP], start=([0, 0, 0], olds))  # fmt: skip
    d.data[-1]["marker"]["color"] = [INK, ALONG, if_positive(nx, GAP, ALONG)]
    all_of = [out, into, nx, *olds]
    top = level(190, calc("*", calc("max", all_of), 1.2))
    low = minus(level(40, calc("*", minus(calc("min", all_of)), 1.6)))
    d.layout["xaxis"] = axis("", showgrid=False, zeroline=False, tickangle=0)
    d.layout["yaxis"] = axis("Units in one year", range=[low, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20, "b": 58}
    moved = calc("-", nx, olds[2])
    cut = calc("least", d.now("cut"), calc("most", calc("-", SOLD, nx), 0))  # a tariff cannot keep away more than what comes
    built = calc("-", calc("size", calc("-", d.now("I"), d.start("I"))), SMALL)
    why = if_positive(built, ", because saving and new tools changed by the same amount.", ", because saving and new tools did not change.")
    stays = if_positive(calc("-", calc("size", moved), SMALL), words("The trade balance is ", tenth(nx), " instead of ", tenth(olds[2]), ", because saving or new tools changed."), words("The trade balance stays at ", tenth(nx), why))  # fmt: skip
    told = when(
        "any",
        words(if_positive(calc("-", cut, SMALL), words("The tariff keeps ", _units(cut), " of imports away. People now make these goods at home, so there are ", _units(cut), " less to sell to others. "), if_positive(d.now("cut"), "There are no imports that the tariff could keep away. ", "")), stays),
        words("The island sells ", _units(out), " and buys ", _units(into), "."),
    )  # fmt: skip
    still = "A tariff keeps imports away: move cut. Does the trade balance change? Then find a slider that really changes it."
    d.source = "In this graph, all people have work, and the tariff does not change what they save or invest. In real life it can, for example when many people have no work. A flexible coin becomes stronger, and this is how exports fall."  # fmt: skip
    return d.finish(
        words("A tariff and the trade balance of ", d.place()),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["cut", "I", "C", "G", "Y"]),
        [],
        "exports − imports = NX = S − I",
        height=410,
    )


def loan_graph(name: str, now: dict[str, float]) -> Graph:
    """Bars for the trade balance of each year, and a line for what the country owns or owes abroad."""
    first = now["Y"] - now["C"] - now["G"] - now["I"]
    numbers = {"first": first, "later": CALM, "return": RETURN, "grown": 0.0}
    d = Drawing(_side(name, numbers, ["assets = first + grown", "Δgrown = return × assets + later"]))
    years = list(range(YEARS + 1))
    path, old = d.years(YEARS, "assets"), d.years(YEARS, "assets", start=True)
    a, b = d.now("first"), d.now("later")
    heights = [a, *[b] * YEARS]
    d.timed = True
    d.frame(years, [d.start("first"), *[d.start("later")] * YEARS], heights, width=0.78)
    d.layout["barmode"] = "overlay"
    d.data.append({"type": "bar", "x": years, "y": heights, "width": 0.6, "marker": {"color": [if_positive(h, GAP, ALONG) for h in heights], "opacity": 0.75}, "hovertemplate": "year %{x}<br>trade balance: %{y:.3~g} units<extra></extra>"})  # fmt: skip
    d.old(years, old, path, BLUE, "year %{x}<br>assets abroad: %{y:.1f} units")
    d.line(years, path, BLUE, "year %{x}<br>assets abroad: %{y:.1f} units", mode="lines+markers", marker={"size": 7})
    top = level(60, calc("*", calc("most", calc("max", path), calc("most", calc("max", old), calc("most", a, b))), 1.15))  # fmt: skip
    low = minus(level(40, calc("*", minus(calc("least", calc("min", path), calc("least", calc("min", old), calc("least", a, b)))), 1.2)))  # fmt: skip
    d.layout["xaxis"] = axis("Year", range=[-0.6, YEARS + 0.6], dtick=1 if YEARS <= 10 else 5)
    d.layout["yaxis"] = axis("Units", range=[low, top], zerolinewidth=1.6)
    d.layout["margin"] |= {"r": 20, "t": 44}
    at = {"xref": "paper", "xanchor": "left", "yanchor": "bottom"}
    d.note(0, top, f'<span style="color:{BLUE}">line: assets abroad (owned minus owed)</span>', INK, **at, yshift=20)  # fmt: skip
    d.note(0, top, "bars: trade balance of each year", INK, **at, yshift=3)
    end = calc("last", path)
    owing = calc("sum", calc("above", calc("*", path, -1), SMALL))  # the number of years with a debt at their end
    paid = words(" The loan is gone in year ", owing, ". Until then, ", _units(calc("*", b, owing)), " more goods left than arrived.")  # fmt: skip
    told = words(
        "In year 0, ",
        if_positive(calc("-", minus(a), SMALL), words("the island uses ", _units(minus(a)), " more than it makes, and it owes them to others."), if_positive(calc("-", a, SMALL), words("the island gives ", _units(a), " to others, and it gets promises for them."), "the island owes nothing.")),
        if_positive(calc("-", minus(a), SMALL), if_positive(calc("-", minus(end), SMALL), "", paid), ""),
        f" After {YEARS} years, ",
        if_positive(calc("-", minus(end), SMALL), words("it owes ", _units(minus(end)), "."), words("it owns ", _units(end), " abroad.")),
    )  # fmt: skip
    still = "How large does the later trade balance have to be, so that the loan is gone after five years?" if first < 0 else "What happens when year 0 has a deficit? Move first below zero."  # fmt: skip
    return d.finish(
        words("Goods now and goods later: ", d.place(), " and its loans"),
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["first", "later", "return"]),
        [],
        "each year, assets grow by return × assets + NX",
        height=420,
    )


USUAL = {"Y": 700, "C": 420, "G": 126, "I": 140}


def balance(
    Y: float = 700,
    C: float = 420,
    G: float = 126,
    I: float = 140,  # noqa: E741
    name: str | None = None,
    country: str | None = None,
    other: str | None = None,
) -> Balance | RealBalance:
    """The trade balance: what a country saves and does not invest at home goes to other countries.

    pm.balance().plot()                            saving, new tools, and the trade balance
    pm.balance().change(I=175).plot()              a new fleet
    pm.balance().plot("uses")                      where the savings go
    pm.balance(I=175).plot("tariff")               a tariff, and why the deficit can stay
    pm.balance(I=175).plot("loan")                 how the island pays its loan back
    pm.balance(country="Norway").plot()            saving and investment of a real country
    pm.balance().plot("world", country="India")    who saves more than it invests?

    Y: output, in units of goods
    C, G, I: what families consume, what the government uses, and the new tools
    country, other: real countries
    """
    numbers = {"Y": Y, "C": C, "G": G, "I": I}
    if country is not None or other is not None:
        if numbers != USUAL or country is None:
            raise ValueError('A real country has its own numbers, so write only pm.balance(country="Norway").')
        return real_balance(country, other, name)
    return fast(Balance, name or "Islandia", numbers)
