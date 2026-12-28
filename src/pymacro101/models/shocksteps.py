"""The steps of demand and supply in year 1: one line moves, and the economy walks along the other one.

What is on the axes: the output gap x and inflation π. What moves a line:
  supply  π = past π + v x + e            e and past π shift it up or down, and v turns it around x = 0
  demand  x = a − b m (π − target)        a and target shift it to the side, and m and b turn it around π = target
Both lines are straight, so they have one crossing when m, v, and b are not negative. The slopes are told first and the
shifts after them, so each round is a pure turn or a pure shift.

These steps compare two equilibria of year 1. The model is dynamic, so the next years are told as years: past π is the
inflation of the year before, so supply moves again every year, and demand moves when its shock ends. When only one of
them moves, the economy moves along the other one. When both move, no line holds both points, and the steps say so.
"""

from __future__ import annotations

from pymacro101._live import CLOCK, calc, if_positive, words
from pymacro101._look import GAP, INK, PALE, QUIET
from pymacro101._steps import IN_ORDER, Steps, both, change, differ, goes, moves, neither, one_or_more, points, size

DUST = 1e-6


def wants_of(model) -> tuple[str, str]:
    """Why people want to buy more, or less. The graph of the bill from abroad has its own reason."""
    usual = "People want to buy more, for example because more tourists come", "People want to buy less, for example because fewer tourists come"
    return getattr(model, "words_of_a", usual)


def shock_steps(d, buys, sells, spans: tuple, years: int) -> None:
    """d is the drawing of pm.shocks(), `buys` its demand line, and `sells` its supply line."""
    at = {"year": 1}
    x0, p0, x1, p1 = d.start("x", **at), d.start("π", **at), d.now("x", **at), d.now("π", **at)
    s = Steps(d, ("x", "π"), "", 1, hide=("tags",))
    far = calc("-", calc("+", size(calc("-", x1, x0)), size(calc("-", p1, p0))), DUST)
    answers = calc("*", d.now("b"), d.now("m"))  # how much less people buy when inflation is one point higher
    old = {"old": ("point",), "hide": ("was", "name")}
    again = "Now the next change."

    def place(ends: tuple, share: float) -> object:
        return calc("+", ends[0], calc("*", calc("-", ends[1], ends[0]), share))

    wide, tall = sells.ends, buys.ends  # the picture: from left to right, and from low to high

    def here(text: str = "old point") -> None:
        """The names of the lines and of the old point: to its right, both lines leave a free place."""
        s.names(sells, place(wide, 0.97), place(wide, 0.7), (place(tall, 0.1), place(tall, 0.9)))
        s.names(buys, place(tall, 0.2), place(tall, 0.1), (place(wide, 0.08), place(wide, 0.7)), -1)
        d.note(x0, p0, text, INK, xanchor="left", yanchor="middle", xshift=13, yshift=0)

    with s.drawn():
        here("equilibrium")
    s.start("Start: the equilibrium", words("Demand and supply cross at inflation ", p0, " percent and an output gap of ", x0, " percent. This is the equilibrium of year 1 without a change. The next steps compare it with year 1 after a change.", IN_ORDER, " After that, the steps go on year by year."), hide=("was", "name"))  # fmt: skip

    # The next years: which line moves in year 2, and why
    a_ends, e_ends = differ(d.now("a"), d.now("a", year=2)), calc("-", size(d.now("e")), DUST)
    supply_goes = differ(p1, calc("+", d.now("past π"), d.now("e")), 1e-2)  # a smaller move cannot be seen
    goes_on = calc("most", a_ends, supply_goes)
    lasts = both(calc("-", size(d.now("a")), DUST), calc("-", d.now("years of a"), 1.5)) if "years of a" in d.now_numbers else -1
    after = if_positive(
        goes_on,
        "This is year 1 only. The next step is year 2.",
        if_positive(
            lasts, words("This is year 1. Year 2 looks the same. The demand line moves back when the demand shock ends, after year ", d.now("years of a") if "years of a" in d.now_numbers else 1, "."),
            if_positive(e_ends, "This is year 1. The price shock ends, but people remember this inflation, so the next years look the same.", "The next years look the same."),
        ),
    )  # fmt: skip
    other = getattr(d.model, "words_of_more", "But you changed something else too.")
    there = words("inflation ", p1, " percent and an output gap of ", x1, " percent.")

    def gone(line: str, told: object, did: dict, none: object) -> None:
        """The numbers changed, and the line is where it was."""
        with s.drawn():
            here("equilibrium")
        s.step("plain", f"The {line} line stays", words(told, none, f", so the {line} line does not move. Inflation and output stay as they are."), neither(did["moves"]), hide=("was", "name"), again=again, last=after, more=other)  # fmt: skip

    def still(line: str, did: dict) -> None:
        with s.drawn():
            here("equilibrium")
        s.step("plain", "The equilibrium stays", f"The {line} line turned around the point where the economy already was. This point is still on both lines, so inflation and output stay as they are. Only the answer to a shock is different now.", both(neither(far), did["moves"]), hide=("was", "name"), last=after, more=other)  # fmt: skip

    def end() -> None:
        with s.drawn():
            d.dot(x0, p0, color=INK, hollow=True, hover="the old point")
            here("old")
            d.note(x1, p1, "new equilibrium", INK, xanchor="left", yanchor="middle", xshift=13, yshift=0)
        s.step(
            "end", "New equilibrium",
            "", far, hide=("was", "name"),
            last=words("The economy arrives at a new equilibrium for year 1: ", there, " Both lines cross here. ", after),
            more=words("With the changes so far, the new equilibrium would be ", there, " ", other),
        )  # fmt: skip

    def supply_round(letters: list[str], kind: str, told: object, none: object, did: dict) -> None:
        """Supply moves, and the economy moves along the demand line."""
        s.round(letters)
        gone("supply", told, did, none)
        with s.drawn():
            s.shifts(sells, tall)
            here()
        moved = words(one_or_more(d, letters, "The whole supply line shifts ", "Both changes together: the whole supply line shifts "), did["goes"], " by ", points(did["jump"]), ".") if kind == "shift" else words("The supply line turns around the point where the output gap is zero, and ", did["tilts"], ".")  # fmt: skip
        s.step(kind, f"{kind.capitalize()} of the supply line", words(told, moved, " The demand line stays."), did["moves"], again=again, **old)  # fmt: skip
        still("supply", did)

        asks = sells.at("now", x0)
        with s.drawn():
            d.line([x0, x0], [p0, asks], GAP, "", width=5)
            here()
        s.step("gap", "The old point is no equilibrium", words("At the old output gap of ", x0, " percent, ", if_positive(calc("+", calc("least", asks, p0), 1e-9), words("firms would now raise prices by ", asks, " percent, and not by ", p0), words("inflation would now be ", asks, " percent, and not ", p0)), ". The old point is not on the new supply line, so the economy cannot stay there."), far, **old)  # fmt: skip

        up = calc("-", p1, p0)
        same = "so people buy as much as before. The demand line is upright, and only inflation changes."
        along = if_positive(
            calc("-", answers, 1e-9),
            words(
                if_positive(up, "Inflation rises. The central bank answers with a higher interest rate, so people buy less, and output falls.", "Inflation falls. The central bank answers with a lower interest rate, so people buy more, and output rises."),
                if_positive(calc("-", d.now("v"), 1e-9), words(if_positive(up, " Fewer buyers also slow prices down", " More buyers also push prices up"), ", so inflation is ", p1, " percent, and not ", asks, "."), ""),
            ),
            words(if_positive(up, "Inflation rises. ", "Inflation falls. "), if_positive(calc("-", 1e-9, d.now("m")), "This central bank does not answer (m = 0), ", "The central bank answers, but people do not react to the interest rate (b = 0), "), same),
        )  # fmt: skip
        with s.drawn():
            s.arrow([x0, x1], [p0, p1], "along", width=5)
            here()
        s.step("along", "Movement along the demand line", along, far, **old)
        end()

    def demand_round(letters: list[str], kind: str, told: object, none: object, did: dict) -> None:
        """Demand moves, and the economy moves along the supply line."""
        s.round(letters)
        gone("demand", told, did, none)
        with s.drawn():
            s.shifts(buys, wide)
            here()
        moved = words(if_positive(calc("-", answers, 1e-9), one_or_more(d, letters, "The whole demand line shifts ", "Both changes together: the whole demand line shifts "), "The whole demand line shifts "), did["goes"], " by ", points(did["jump"]), ".") if kind == "shift" else words("The demand line turns around the point where inflation is on target, and ", did["tilts"], ".")  # fmt: skip
        s.step(kind, f"{kind.capitalize()} of the demand line", words(told, moved, " The supply line stays."), did["moves"], again=again, **old)  # fmt: skip
        still("demand", did)

        wants = buys.at("now", p0)
        bank = calc("most", differ(d.now("m"), d.start("m")), differ(d.now("target"), d.start("target")))  # it has another rule
        people = calc("most", differ(d.now("a"), d.start("a")), differ(d.now("b"), d.start("b")))
        only_bank = both(bank, neither(people))
        with s.drawn():
            d.line([x0, wants], [p0, p0], GAP, "", width=5)
            here()
        s.step("gap", "The old point is no equilibrium", words("At the old inflation of ", p0, " percent, ", if_positive(only_bank, if_positive(calc("-", wants, x0), "the central bank now sets a lower interest rate, so people want to buy more", "the central bank now sets a higher interest rate, so people want to buy less"), if_positive(calc("-", wants, x0), "people now want to buy more", "people now want to buy less")), ": the output gap would be ", wants, " percent, and not ", x0, ". The old point is not on the new demand line, so the economy cannot stay there."), far, **old)  # fmt: skip

        more = calc("-", x1, x0)
        part = words(" So the output gap changes by ", points(more), ", and not by the full ", size(calc("-", wants, x0)), ".")
        help_ = if_positive(
            calc("-", calc("*", answers, d.now("v")), 1e-9),
            words(
                if_positive(
                    neither(bank),
                    if_positive(more, " The central bank answers with a higher interest rate.", " The central bank answers with a lower interest rate."),
                    if_positive(
                        only_bank,
                        if_positive(more, " As inflation rises, the central bank takes back a part of its lower interest rate.", " As inflation falls, the central bank takes back a part of its higher interest rate."),
                        if_positive(more, " The higher inflation is, the higher is the interest rate of the central bank.", " The lower inflation is, the lower is the interest rate of the central bank."),
                    ),
                ),
                if_positive(more, " This takes back a part of the new demand.", " This brings back a part of the lost demand."), part,
            ),
            "",
        )  # fmt: skip
        along = if_positive(
            calc("-", d.now("v"), 1e-9),
            words(if_positive(more, "People buy more, so output rises, and firms with more buyers than before raise their prices faster: inflation rises too.", "People buy less, so output falls, and firms with fewer buyers than before raise their prices more slowly: inflation falls too."), help_),
            words(if_positive(more, "People buy more, so output rises.", "People buy less, so output falls."), " Prices do not answer to the output gap (v = 0), so the supply line is flat, and inflation stays."),
        )  # fmt: skip
        with s.drawn():
            s.arrow([x0, x1], [p0, p1], "along", width=5)
            here()
        s.step("along", "Movement along the supply line", along, far, **old)
        end()

    cancel = "The two changes cancel out"
    supply, demand = sells.did(0, spans[1]), buys.did(d.now("target"), spans[0])
    supply_round(["v"], "turn", moves(d, "v", words("Prices answer more strongly to the output gap: ", change(d, "v"), ". "), words("Prices answer less strongly to the output gap: ", change(d, "v"), ". ")), "", supply)  # fmt: skip

    deaf = if_positive(calc("-", 1e-9, calc("most", d.now("m"), d.start("m"))), "But the central bank does not answer to inflation (m = 0)", if_positive(calc("-", 1e-9, calc("most", d.now("b"), d.start("b"))), "But people do not react to the interest rate (b = 0)", if_positive(calc("-", 1e-9, answers), "But inflation does not change what people buy", cancel)))  # fmt: skip
    less = "bove the target, people now buy less at the same inflation, and below the target, they buy more. "
    more = "bove the target, people now buy more at the same inflation, and below the target, they buy less. "
    swing = if_positive(demand["turns"], if_positive(calc("-", answers, calc("*", d.start("b"), d.start("m"))), less, more), "")
    demand_round(["m", "b"], "turn", words(
        moves(d, "m", words("The central bank answers more strongly to inflation: ", change(d, "m"), ". "), words("The central bank answers less strongly to inflation: ", change(d, "m"), ". ")),
        moves(d, "b", words("People react more strongly to the interest rate: ", change(d, "b"), ". "), words("People react less strongly to the interest rate: ", change(d, "b"), ". ")),
        if_positive(demand["turns"], one_or_more(d, ["m", "b"], "A", "Both changes together: a"), ""), swing,
    ), deaf, demand)  # fmt: skip

    supply_round(["e", "past π"], "shift", words(
        moves(d, "e", words("Firms face higher costs, for example for fuel: ", change(d, "e"), ". "), words("Firms face lower costs, for example for fuel: ", change(d, "e"), ". ")),
        moves(d, "past π", words("People remember a higher inflation: ", change(d, "past π"), ". "), words("People remember a lower inflation: ", change(d, "past π"), ". ")),
        if_positive(supply["shifts"], one_or_more(d, ["e", "past π"], if_positive(supply["jump"], "Firms raise their prices more at every output gap. ", "Firms raise their prices less at every output gap. "), ""), ""),
    ), cancel, supply)  # fmt: skip

    # a new target does nothing when nobody answers to inflation, and then only a moves the line
    idle = moves(d, "a", *[if_positive(calc("-", 1e-9, d.now("m")), "But it does not answer to inflation (m = 0), so the new target changes nothing here. ", "But people do not react to the interest rate (b = 0), so the new target changes nothing here. ")] * 2)
    demand_round(["a", "target"], "shift", words(
        moves(d, "a", *(words(i, ": ", change(d, "a"), ". ") for i in wants_of(d.model))),
        moves(d, "target", words("The central bank accepts a higher inflation: ", change(d, "target"), ". ", if_positive(answers, "At every inflation, its interest rate is lower than before, so people buy more. ", idle)), words("The central bank wants a lower inflation: ", change(d, "target"), ". ", if_positive(answers, "At every inflation, its interest rate is higher than before, so people buy less. ", idle))),
    ), one_or_more(d, ["a", "target"], deaf, cancel), demand)  # fmt: skip

    s.round([], whole=True)
    _next_years(s, d, buys, sells, wide, tall, answers, goes_on, years)
    least = 0
    for i in ("m", "b", "v"):
        least = calc("least", least, calc("least", d.now(i), d.start(i)))
    s.finish(calc("+", least, 1e-9), "The steps need m, v, and b of zero or more.", ("years of a",))


def _next_years(s: Steps, d, buys, sells, wide: tuple, tall: tuple, answers: object, goes_on: object, years: int) -> None:
    """Year 2, year 3, and where the way leads. In each year, the dashed line is the line of the year before."""
    before = calc("-", CLOCK, 1)
    at, was = {"year": CLOCK}, {"year": before}
    (x0, p0), (x1, p1) = ((d.now("x", **t), d.now("π", **t)) for t in (was, at))
    demand, supply = (type(i)({"now": i.trees["now"], "old": {**i.trees["now"], **was}}, i.free, i.ends, span, i.name, i.color, i.panel, i.turned) for i, span in ((buys, calc("-", wide[1], wide[0])), (sells, calc("-", tall[1], tall[0]))))  # fmt: skip
    did_d, did_s = demand.did(d.now("target"), calc("-", wide[1], wide[0])), supply.did(0, calc("-", tall[1], tall[0]))
    d_moves, s_moves = did_d["shifts"], differ(d.now("past π + e", **at), d.now("past π + e", **was), 1e-2)
    two = both(d_moves, s_moves)

    def place(ends: tuple, share: float) -> object:
        return calc("+", ends[0], calc("*", calc("-", ends[1], ends[0]), share))

    def lines() -> None:
        for one, high, low, inside, side in ((supply, 0.97, 0.7, (place(tall, 0.1), place(tall, 0.9)), 1), (demand, 0.2, 0.1, (place(wide, 0.08), place(wide, 0.7)), -1)):
            ends = {"$": "sweep", "x": one.free, "from": one.ends[0], "to": one.ends[1], "n": 1, "even": True}
            for key in ("old", "now"):
                across, up = {**ends, **one.trees[key], "of": one.free}, {**ends, **one.trees[key]}
                style = {"width": 2, "dash": "dash", "visible": if_positive(one.moved, True, False)} if key == "old" else {"width": 2.4}
                d.line(*((up, across) if one.turned else (across, up)), PALE[one.color] if key == "old" else one.color, **style)
            s.names(one, place(one.ends, high), place(one.ends, low), inside, side, now=words(", year ", CLOCK), old=words("year ", before))

    old = {"past π": d.now("past π", **was), "e": d.now("e", **was), "a": d.now("a", **was)}
    over = lambda letter, name: if_positive(both(differ(d.now(letter, **at), old[letter], DUST), calc("-", DUST, size(d.now(letter, **at)))), f"The {name} shock is over: {letter} is 0 again. ", "")  # noqa: E731  # fmt: skip
    past, e_gone = d.now("past π", **at), calc("-", d.now("e", **at), old["e"])
    more = calc("-", past, old["past π"])
    learnt = words("irms now start from the inflation of last year, ", past, " percent and not ", old["past π"])
    up = lambda x: if_positive(x, "up", "down")  # noqa: E731
    supply_told = if_positive(
        s_moves,
        if_positive(
            both(calc("-", size(e_gone), DUST), differ(past, old["past π"], 5e-4)),
            words("The price shock is over: this takes the supply line ", up(e_gone), " by ", points(e_gone), ". ", if_positive(calc("*", calc("*", e_gone, more), -1), "But f", "And f"), "irms now start from an inflation of ", past, " percent and not ", old["past π"], ": ", up(more), " by ", points(more), ". Together, the"),
            words(over("e", "price"), if_positive(differ(past, old["past π"], 5e-4), words("F", learnt, ". So the"), "The")),
        ),
        "",
    )  # fmt: skip
    shift_s = words(" supply line shifts ", did_s["goes"], " by ", points(did_s["jump"]), ". ")
    shift_d = words("The demand line shifts ", did_d["goes"], " by ", points(did_d["jump"]), ". ")
    to = words(goes("inflation", p0, p1, " percent"), ", and ", goes("the output gap", x0, x1, " percent"), ".")
    for t in range(2, 10):  # after year 3, only the year in which the demand shock ends
        with s.drawn():
            lines()
            s.shifts(supply, tall)
            s.shifts(demand, wide)
            s.arrow([x0, x1], [p0, p1], "along", width=5)
            s.d.data[-1] |= {"visible": if_positive(two, False, True)}
            d.arrow([x0, x1], [p0, p1], QUIET, 1, visible=if_positive(two, True, False))
            s.d.data[-1]["line"] = {"color": QUIET, "width": 2, "dash": "dot"}
            s.d.data[-1]["marker"] |= {"size": [0, 11]}
            d.dot(x0, p0, color=INK, hollow=True, hover=words("year ", before))
            d.dot(x1, p1, color=INK, hover=words("year ", CLOCK))
            d.note(x1, p1, words("year ", CLOCK), INK, xanchor="left", yanchor="middle", xshift=13, yshift=0)
        s.step(
            "year", words("Year ", CLOCK, ": ", if_positive(two, "both lines shift", if_positive(s_moves, "the supply line shifts", "the demand line shifts"))),
            words(
                over("a", "demand"), supply_told, if_positive(s_moves, shift_s, ""), if_positive(d_moves, shift_d, ""),
                if_positive(two, "Both lines move, so this is no movement along one line. The new crossing: ", if_positive(s_moves, "The demand line stays, and the economy moves along it: ", "The supply line stays, and the economy moves along it: ")),
                to,
            ),
            calc("most", d_moves, s_moves) if t < 4 else d_moves, hide="all", year=t,
        )  # fmt: skip

    last_p = d.now("π", **at)
    path = [d.years(years, i) for i in ("x", "π")]
    for one in path:
        one["first"] = 1
    still = calc("-", size(d.now("a", **at)), DUST)  # the demand shock has no end in this picture
    calm = calc("-", DUST, size(calc("-", d.now("a", year=1), d.now("a", **at))))  # demand never moved after year 1
    ended = d.now("π", year=if_positive(size(d.now("a", year=1)), d.now("years of a"), 1) if "years of a" in d.now_numbers else 1)  # in the last year with a shock
    flat = calc("-", 1e-9, d.now("v"))
    with s.drawn():
        for one in (supply, demand):
            ends = {"$": "sweep", "x": one.free, "from": one.ends[0], "to": one.ends[1], "n": 1, "even": True, **one.trees["now"]}
            d.line(*((ends, {**ends, "of": one.free}) if one.turned else ({**ends, "of": one.free}, ends)), one.color, width=2.4)
        s.names(supply, place(wide, 0.97), place(wide, 0.97), (place(tall, 0.1), place(tall, 0.9)), 1, now="", old="")
        s.names(demand, place(tall, 0.1), place(tall, 0.1), (place(wide, 0.08), place(wide, 0.7)), -1, now="", old="")
        d.line(*path, QUIET, width=1.4, dash="dot")
        d.data[-1] |= {"mode": "lines+markers", "marker": {"size": 8, "color": INK}}
        for t in (1, 2):
            d.note(d.now("x", year=t), d.now("π", year=t), f"year {t}", INK, xanchor="left", yanchor="middle", xshift=11, yshift=0)
    why = if_positive(calc("-", 1e-9, d.now("m")), "The central bank does not answer (m = 0)", if_positive(calc("-", 1e-9, d.now("b")), "People do not react to the interest rate (b = 0)", "Prices do not answer to the output gap (v = 0)"))  # fmt: skip
    s.step("end", "The years after", words(
        "Each point is one year. ",
        if_positive(calm, "The demand line did not move after year 1, so all points lie on it, and the economy moves along it. ", if_positive(flat, "The supply line did not move after year 1, so all points lie on it. ", "Both lines moved, so the points do not lie on one line. ")),
        if_positive(
            still, words("The demand shock is still there in year ", CLOCK, "."),
            if_positive(
                both(calc("-", answers, 1e-9), neither(flat)),
                if_positive(
                    differ(ended, d.now("target"), 5e-4),
                    words(if_positive(both(calm, calc("-", DUST, size(d.now("e", year=1)))), "Year after year", "Once the shock is over"), ", inflation comes closer and closer to the target of ", d.now("target"), " percent, and the output gap to zero."),
                    words("The shock leaves nothing behind. Inflation is on its target of ", d.now("target"), " percent, and the output gap is zero."),
                ),
                words(why, if_positive(differ(last_p, d.now("target"), 5e-4), ", so nothing brings inflation back to the target. It stays at ", ", but inflation is on its target. It stays at "), last_p, " percent."),
            ),
        ),
    ), goes_on, hide="all", year=years)  # fmt: skip
