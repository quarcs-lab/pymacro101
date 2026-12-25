"""Models of work: how many people search for a job, and what a person earns."""

from __future__ import annotations

from pymacro101._draw import Drawing, diamond
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import BLUE, GAP, GRAY, INK, QUIET, axis
from pymacro101._model import Model
from pymacro101._say import goes, tenth
from pymacro101._words import show
from pymacro101.models._make import fast


class Jobs(Model):
    """Each month some people lose a job, and some people find one."""

    keywords = ("s", "f", "u")
    example = "Δu = s (100 − u) − f u"
    positive = ("s", "f")
    parts = ("s", "f")
    meaning = {
        "s": "share of workers who lose their job each month",
        "f": "share of unemployed people who find a job each month",
        "u": "unemployment rate",
        "Δu": "change of the unemployment rate per month",
        "u*": "unemployment rate at rest",
        "search": "months until an unemployed person finds a job",
    }
    rows = ["Δu = s (100 − u) − f u", "u* = 100 s / (s + f)", "search = 1 / f"]
    axes = (("s", "u*"), ("f", "u*"))
    reach = {"s": (0.002, 0.04), "f": (0.02, 0.6), "u": (0.0, 30.0)}
    graphs = {"path": "_draw_path"}
    limits = {"u": (0, 100, "It is a percentage, so it goes from 0 to 100.")}
    speak = "level"
    time = "month"
    years = 36
    when = "rest"

    def _draw_path(self) -> Graph:
        """The unemployment rate by month."""
        d = Drawing(self)
        rest = d.now("u*") if "u*" in d.names else d.now("u", year=1500)
        old = d.start("u*") if "u*" in d.names else d.start("u", year=1500)
        first = when("any", "", words("The unemployment rate goes to ", tenth(rest), " percent and not to zero."))
        still = words(
            "An unemployed person searches for ",
            tenth(d.now("1 / f")),
            " months. Make s and f half as large. What changes for the island, and what changes for this person?",
        )
        tell = [
            goes(d, "the unemployment rate at rest", tenth(rest), tenth(old), " percent"),
            goes(d, "a search for a job", tenth(d.now("1 / f")), tenth(d.start("1 / f")), " months"),
        ]
        graph = d.path(
            "u",
            self.years,
            "month",
            rest=rest,
            first=first,
            still=still,
            label="Unemployment rate, u (percent)",
            tell=tell,
        )
        graph._picture.equations = d.equation("u*")
        return graph


def jobs(s: float = 0.01, f: float = 0.19, u: float = 10, name: str = "Islandia") -> Jobs:
    """Unemployment by month: pm.jobs(s=0.01, f=0.19, u=10).plot()

    s: share of workers who lose their job each month
    f: share of unemployed people who find a job each month
    u: the unemployment rate in month 0, in percent
    """
    return fast(Jobs, name, {"s": s, "f": f, "u": u})


class Labor(Model):
    """Firms want people, and people want work. The wage brings both together, or it stays where it was."""

    keywords = ("demand", "supply", "floor", "c", "h")
    positive = ("demand", "c", "h")
    meaning = {
        "demand": "size of the demand for workers",
        "supply": "size of the supply of workers",
        "floor": "lowest wage",
        "c": "jobs lost when the wage rises by 1",
        "h": "extra workers when the wage rises by 1",
        "market wage": "wage that brings demand and supply together",
        "w": "wage",
        "L": "number of people with a job",
        "without a job": "people who want a job at this wage and find none",
    }
    rows = [
        "market wage = (demand − supply) / (c + h)",
        "w = max(market wage, floor)",
        "L = demand − c w",
        "without a job = supply + h w − L",
    ]
    axes = (("demand", "w"),)
    reach = {"demand": (110.0, 290.0), "supply": (0.0, 80.0), "floor": (0.0, 10.0)}
    graphs = {"market": "_draw_market"}
    speak = "level"

    def _draw_market(self) -> Graph:
        """Demand and supply for work, with the wage on the vertical axis."""
        d = Drawing(self)
        d.shift = ["demand", "supply", "floor"]
        gap = d.now("without a job")
        some = calc("-", gap, 0.01)  # positive when people find no job
        top = level(1.6 * d.number("w"), calc("*", calc("most", d.now("w"), d.now("floor")), 1.15))
        for mine, source, color, name in (
            (["demand", "c"], "demand − c × height", BLUE, "demand"),
            (["supply", "h"], "supply + h × height", INK, "supply"),
        ):
            y = d.sweep("height", 0, top, "height", even=True)
            old, new = (d.sweep("height", 0, top, source, even=True, **more) for more in ({"start": True}, {}))
            d.line(old, y, GRAY, dash="dash", width=2, visible=when(mine, True, False))
            d.line(new, y, color, f"{name}<br>people: %{{x:.4~g}}<br>wage: %{{y:.3~g}}")
            at = calc("*", top, 0.12 if name == "demand" else 0.93)
            d.note(d.now(source, at={"height": at}), at, name, color, xanchor="left", xshift=8)
        wide = level(
            1.17 * d.number("demand"), calc("*", calc("most", calc("+", d.now("L"), gap), d.now("demand")), 1.02)
        )
        low = d.now("floor")
        d.line(
            [0, wide],
            [low, low],
            GAP,
            words("lowest wage: ", low),
            width=1.6,
            dash="dot",
            visible=if_positive(low, True, False),
        )
        d.note(
            calc("*", wide, 0.99),
            low,
            if_positive(low, "lowest wage", ""),
            GAP,
            xanchor="right",
            yanchor="top",
            yshift=-2,
        )
        d.line(
            [d.now("L"), calc("+", d.now("L"), gap)],
            [d.now("w")] * 2,
            GAP,
            words("without a job: ", gap),
            width=7,
            visible=if_positive(some, True, False),
        )
        d.note(
            calc("+", d.now("L"), calc("*", gap, 0.5)),
            d.now("w"),
            if_positive(some, words("without a job: ", gap), ""),
            GAP,
            yanchor="bottom",
            yshift=8,
        )
        d.dot(
            d.start("L"),
            d.start("w"),
            color=QUIET,
            hollow=True,
            hover=words("<b>start</b><br>w = ", d.start("w"), "<br>L = ", d.start("L")),
        )
        d.dot(
            d.now("L"),
            d.now("w"),
            words("w = ", d.now("w")),
            "middle left",
            hover=words("w = ", d.now("w"), "<br>L = ", d.now("L")),
        )
        d.layout["xaxis"] = axis("People, L", range=[0, wide])
        d.layout["yaxis"] = axis("Wage, w", range=[0, top])
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        letters = [*d.shift, "c", "h"]
        tell = [
            goes(d, "the wage", d.now("w"), d.start("w")),
            goes(d, "the number of people with a job", calc("round", d.now("L")), calc("round", d.start("L"))),
        ]
        nobody = "Everybody who wants a job at this wage has one."
        notes = [
            {
                "moved": letters,
                "text": if_positive(
                    some, words("At this wage, ", calc("round", gap), " more people want a job and find none."), nobody
                ),
            }
        ]
        still = if_positive(
            low,
            "Firms need fewer people: move demand to the left. The wage cannot fall below the dotted line. Who loses?",
            "Firms need fewer people: move demand to the left. Then set the lowest wage, floor, to the wage of the start. Who wins, and who loses?",
        )
        story = d.story([], letters, still, notes, tell=tell)
        lines = [f"L = demand − {show(d.now_numbers['c'])} w", f"L = supply + {show(d.now_numbers['h'])} w"]
        title = words("The market for work in ", d.place())
        return d.finish(
            title, story, d.sliders(d.shift), [], f"demand: {lines[0]} &nbsp; and &nbsp; supply: {lines[1]}"
        )

    def _predicted(self, y, guess, first):
        if y not in ("w", "L"):
            return None
        graph = self._draw_market()
        graph._picture.story |= {"first": first, "still": "", "tell": [], "notes": []}
        if guess is not None:
            d = Drawing(self)
            at = (d.now("L"), guess) if y == "w" else (guess, d.now("w"))
            graph._picture.data.append(diamond(*at, y, guess))
        return graph


def labor(
    demand: float = 200, supply: float = 20, floor: float = 0, c: float = 20, h: float = 10, name: str = "Islandia"
) -> Labor:
    """The market for work: pm.labor().plot()

    pm.labor().change(demand=170).plot()     demand falls, and the wage falls too
    pm.labor(floor=6).change(demand=170)     demand falls, and the wage cannot fall

    demand: size of the demand, in L = demand − c w
    supply: size of the supply, in L = supply + h w
    floor: the lowest wage. 0 means that the wage can move freely.
    c: the jobs that firms cut when the wage rises by 1
    h: the extra people who want to work when the wage rises by 1
    """
    made = fast(Labor, name, {"demand": demand, "supply": supply, "floor": floor, "c": c, "h": h})
    wage = max(made["market wage"], 1)
    made.reach = {
        "demand": (0.55 * made["demand"], 1.45 * made["demand"]),
        "supply": (
            min(max(made["supply"] - 0.3 * made["demand"], 0), made["supply"]),
            made["supply"] + 0.3 * made["demand"],
        ),
        "floor": (0.0, 1.6 * wage),
    }
    return made
