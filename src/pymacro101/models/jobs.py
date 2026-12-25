"""Models of work: how many people search for a job, and what a person earns."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import BLUE, GRAY, QUIET, SHIFT, axis
from pymacro101._model import Model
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
        "Δu": "change of the unemployment rate",
        "u*": "unemployment rate at rest",
        "search": "months until an unemployed person finds a job",
    }
    rows = ["Δu = s (100 − u) − f u", "u* = 100 s / (s + f)", "search = 1 / f"]
    axes = (("s", "u*"), ("f", "u*"))
    reach = {"s": (0.002, 0.04), "f": (0.02, 0.6), "u": (0.0, 30.0)}
    graphs = {"path": "_draw_path"}
    speak = "level"
    time = "month"
    years = 36

    def _draw_path(self) -> Graph:
        """The unemployment rate by month."""
        d = Drawing(self)
        rest = d.now("u*") if "u*" in d.names else d.now("u", year=1500)
        first = words(
            "The unemployment rate goes to ",
            rest,
            " percent, and not to zero. An unemployed person searches for ",
            d.now("1 / f"),
            " months.",
        )
        graph = d.path(
            "u", self.years, "month", rest=rest, first=first, still="", label="Unemployment rate, u (percent)"
        )
        graph._picture.equations = d.equation("u*")
        graph._picture.story["outcomes"] = []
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
        top = level(1.6 * d.number("w"), calc("*", d.now("w"), 1.15))
        for mine, source, color, name in (
            (["demand", "c"], "demand − c × height", BLUE, "demand"),
            (["supply", "h"], "supply + h × height", SHIFT, "supply"),
        ):
            y = d.sweep("height", 0, top, "height", even=True)
            d.line(
                d.sweep("height", 0, top, source, start=True, even=True),
                y,
                GRAY,
                dash="dash",
                width=2,
                visible=when(mine, True, False),
            )
            d.line(
                d.sweep("height", 0, top, source, even=True),
                y,
                color,
                f"{name}<br>people: %{{x:.4~g}}<br>wage: %{{y:.3~g}}",
            )
            at = calc("*", top, 0.12 if name == "demand" else 0.93)
            d.note(d.now(source, at={"height": at}), at, name, color, xanchor="left", xshift=8)
        gap = d.now("without a job")
        wanted = calc("+", d.now("L"), gap)
        d.line(
            [d.now("L"), wanted],
            [d.now("w")] * 2,
            "#d95f02",
            words("without a job: ", gap),
            width=7,
            visible=if_positive(calc("-", gap, 0.01), True, False),
        )
        d.note(
            calc("+", d.now("L"), calc("*", gap, 0.5)),
            d.now("w"),
            if_positive(calc("-", gap, 0.01), words("without a job: ", gap), ""),
            "#b34a00",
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
        d.layout["xaxis"] = axis(
            "People, L",
            range=[0, level(1.17 * d.number("demand"), calc("*", calc("most", wanted, d.now("demand")), 1.02))],
        )
        d.layout["yaxis"] = axis("Wage, w", range=[0, top])
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        notes = [
            {
                "moved": d.shift,
                "text": if_positive(
                    calc("-", gap, 0.01),
                    words("At this wage, ", gap, " people want a job and find none."),
                    "Everybody who wants a job at this wage has one.",
                ),
            }
        ]
        story = d.story(
            [d.outcome("w"), d.outcome("L")],
            d.shift,
            "Move the demand for workers. Then raise the lowest wage to the wage of the start, and move it again.",
            notes,
        )
        return d.finish(
            words("The market for work in ", d.place()),
            story,
            d.sliders(d.shift),
            [],
            "demand: L = demand − c w &nbsp; and &nbsp; supply: L = supply + h w",
        )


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
        "supply": (made["supply"] - 0.3 * made["demand"], made["supply"] + 0.3 * made["demand"]),
        "floor": (0.0, 1.6 * wage),
    }
    return made
