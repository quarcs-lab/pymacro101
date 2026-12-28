"""The steps of the model of saving: new tools and worn tools for each number of tools k.

What is on the axis: k, the tools per person. What moves a line:
  new tools   s y = s A k^(1/3)    s and A lift the whole curve (it still starts at zero)
  worn tools  d k                  d turns the straight line around zero
The two lines do not decide what happens today. Today k is what it is, and the distance between the lines at this k is
the change of k. A shift is a jump straight up or down at this k, and no movement along a line. After it the lines stand
still, and k changes year by year: that is the movement along both lines, and it never quite ends.
"""

from __future__ import annotations

from pymacro101._live import CLOCK, calc, if_positive, words
from pymacro101._look import GAP, INK
from pymacro101._steps import Steps, both, change, differ, moves, neither, one_or_more, size


def saving_steps(d, new, worn, rest: tuple, incomes: tuple, high: object, tall: object) -> None:
    """`new` and `worn` are the two lines, `rest` the resting points before and now, and `incomes` the incomes there."""
    k0, k1 = d.start("k"), d.now("k")
    r0, r1 = rest
    s = Steps(d, ("k", "y"), "", 0, since=True, hide=("tags",))
    old = {"hide": ("rest", "gap", "point", "was")}
    g0, w0 = d.start("s y"), d.start("d k")
    g1, w1 = d.now("s y"), d.now("d k")
    up = calc("-", g1, w1)
    calm = calc("-", calc("*", r0, 1e-3), size(calc("-", r0, k0)))  # the island rested before the change
    calm_now = calc("-", calc("*", r1, 1e-3), size(calc("-", r1, k1)))
    again = "Now the next change."

    inside = calc("*", tall, 0.1), calc("*", tall, 0.88)

    def name(x: object, y: object, text: object) -> None:
        """The names of the lines, and the name of the point: below it and to its right, both lines leave a free place."""
        s.names(new, calc("*", high, 0.97), calc("*", high, 0.68), inside, side=-1)
        s.names(worn, calc("*", high, 0.93), calc("*", high, 0.6), inside, side=1, old_low=calc("*", high, 0.78))
        d.note(x, calc("most", y, calc("*", tall, 0.1)), text, INK, xanchor="left", yanchor="top", xshift=8, yshift=-6)

    with s.drawn():
        d.mark(k0, g0, hover=words("k = ", k0))
        name(k0, w0, if_positive(calm, "at rest", "the island now"))
    s.start(
        if_positive(calm, "Start: the island is at rest", "Start: the island is on its way"),
        if_positive(
            calm,
            words("New tools and worn tools cross at k = ", k0, ": each person gets ", g0, " new tools a year, and ", w0, " wear out. So the number of tools stays the same. This rest is the equilibrium of the long run."),
            words("Each person has k = ", k0, " tools, gets ", g0, " new tools a year, and loses ", w0, ". The two lines cross at k = ", r0, ". The island would rest there, so it is still on its way."),
        ),
        hide=("rest", "was", "gap", "point"),
    )  # fmt: skip

    # Another number of tools: k is on the axis, so no line moves ----------------------------------
    s.round(["k"])
    with s.drawn():
        d.dot(k0, w0, color=INK, hollow=True, hover=words("before: k = ", k0))
        d.mark(k1, g1, hover=words("k = ", k1))
        name(k1, d.now("d k"), "the island now")
    s.step(
        "plain", "Another number of tools",
        words(moves(d, "k", words("Each person suddenly has more tools: ", change(d, "k"), ". "), words("Each person suddenly has fewer tools, for example after a storm: ", change(d, "k"), ". ")), "The number of tools is on the axis, so neither line shifts. This happens at once: the island only stands at another place on the same two lines, and no year has passed yet."),
        hide=("rest", "gap", "point", "was"),
    )  # fmt: skip

    def dot(gain: object, loss: object) -> None:
        """The island stands on the line of new tools."""
        d.dot(k1, gain, hover=words("k = ", k1))
        name(k1, calc("least", gain, loss), "the island now")

    # Saving or productivity: the curve of new tools shifts ----------------------------------------
    s.round(["s", "A"])
    did = new.did(high, high)
    lift = calc("-", d.now("s A"), d.start("s A"))
    moved = calc("-", size(lift), 1e-9)
    earned = d.now("y", start=["A"]), d.now("y")
    income = words("Income ", if_positive(calc("-", earned[1], earned[0]), "rises", "falls"), " at once from ", earned[0], " to ", earned[1], ". ")
    why = words(
        moves(d, "s", words("People save a larger part of their income: ", change(d, "s"), ". "), words("People save a smaller part of their income: ", change(d, "s"), ". ")),
        moves(d, "A", words("People produce more with the same tools: ", change(d, "A"), ". ", income), words("People produce less with the same tools: ", change(d, "A"), ". ", income)),
    )  # fmt: skip
    with s.drawn():
        s.shifts(new, (0, tall), (0.3, 0.8))
        s.arrow([k1, k1], [d.now("s y", start=["s", "A"]), d.now("s y")], "jump")
        dot(d.now("s y"), w1)
    s.step(
        "shift", "Shift of the new tools line",
        words(why, one_or_more(d, ["s", "A"], "At", "Both changes together: at"), " every k, each person gets ", if_positive(did["jump"], "more", "fewer"), " new tools, so the new tools line shifts ", did["goes"], ". The worn tools line stays. The tools of today are still there, so the island jumps to the new line at the same k. This is not yet a movement along a line."),
        moved, again=again, **old,
    )  # fmt: skip
    s.step("plain", "The new tools line stays", words(why, "The two changes cancel out, so the new tools line does not move."), neither(moved), hide=("rest", "gap"), again=again)  # fmt: skip

    # Wear: the straight line turns around zero -----------------------------------------------------
    s.round(["d"])
    did = worn.did(0, high)
    with s.drawn():
        s.shifts(worn, (0, tall), (0.3, 0.55, 0.8))
        dot(g1, d.now("d k", start=["d"]))
    s.step(
        "turn", "Turn of the worn tools line",
        words(moves(d, "d", words("Tools wear out faster: ", change(d, "d"), ". "), words("Tools wear out more slowly: ", change(d, "d"), ". ")), "The line still starts at zero, so it turns there and ", did["tilts"], ". The new tools line stays. The tools of today are still there, k = ", k1, ", so this is not yet a movement along a line."),
        again=again, **old,
    )  # fmt: skip

    # All changes together: k needs years -----------------------------------------------------------
    s.round([], whole=True)
    with s.drawn():
        d.line([k1, k1], [w1, g1], GAP, words("Δk = ", d.now("Δk")), width=6)
        dot(g1, w1)
    moved_rest = calc("-", size(calc("-", r1, r0)), calc("*", r0, 1e-4))
    stood = calc("-", 1e-9, size(calc("-", k1, k0)))
    s.step(
        "gap", if_positive(both(calm, stood), "The old rest is no equilibrium", "The island is not at rest"),
        words("At k = ", k1, ", each person gets ", g1, " new tools a year and loses ", w1, if_positive(up, words(". New tools are more than worn tools, so k grows by ", up, " in the first year."), words(". Worn tools are more than new tools, so k falls by ", size(up), " in the first year."))),
        neither(calm_now), hide=("rest", "gap", "was", "point"),
    )  # fmt: skip
    at, was = d.now("k", year=CLOCK), d.now("k", year=calc("-", CLOCK, 1))
    gain, loss, new_k = (d.now(i, year=CLOCK) for i in ("s y", "d k", "Δk"))
    several = one_or_more(d, ["k", "s", "A", "d"], 1, -1)
    for t in (1, 2):
        with s.drawn():
            for source in ("s y", "d k"):
                s.arrow(d.sweep("k", was, at, "k", 6, even=True), d.sweep("k", was, at, source, 6, even=True), "along", 6, 4, short=True)
            name(at, calc("least", gain, loss), words("year ", CLOCK))
        s.step(
            "along", words("Year ", CLOCK, ": a movement along both lines"),
            words("In year ", CLOCK, ", the number of tools ", if_positive(up, "rises", "falls"), " from ", was, " to ", at, ". k is on the axis, so the island moves along both lines, and neither line shifts. Each person now gets ", gain, " new tools a year and loses ", loss, ", so k ", if_positive(up, "grows", "falls"), " by ", size(new_k), " in the next year."),
            neither(calm_now) if t == 1 else both(neither(calm_now), several), hide=("rest", "was", "point"), year=t,
        )  # fmt: skip
    path = d.sweep("k", k1, r1, "k", 40, even=True)
    with s.drawn():
        for source in ("s y", "d k"):
            s.arrow(path, d.sweep("k", k1, r1, source, 40, even=True), "along", 40, 4)
        name(k1, calc("least", g1, w1), "year 0")
    s.step(
        "along", "All years together: along both lines",
        if_positive(up, "Year after year, each person has more tools. The number of tools is on the axis, so the island moves along both lines, and neither line shifts now. Worn tools catch up with new tools, so k grows less and less near the end.", "Year after year, each person has fewer tools. The number of tools is on the axis, so the island moves along both lines, and neither line shifts now. Worn tools fall faster than new tools, so k falls less and less near the end."),
        neither(calm_now), hide=("rest", "gap", "point", "was"),
    )  # fmt: skip
    y0, y1 = incomes
    there = d.now("k", year=20)
    with s.drawn():
        name(r1, d.now("d k", at={"k": r1}), "at rest")
    lines_moved = calc("most", moved, differ(d.now("d"), d.start("d"), 1e-9))
    other_income = differ(d.now("A"), d.start("A"), 1e-9)
    earns = words("Income per person is ", y1, " there", if_positive(calm, words(", and it was ", y0, " at the old rest. "), words(". Without the change, it would come closer and closer to ", y0, ". ")))
    s.step(
        "end", if_positive(moved_rest, if_positive(calm, "New equilibrium: at rest again", "New equilibrium: at rest"), "At rest, with the same number of tools"),
        words(
            "Year after year, the island comes closer and closer to ", if_positive(moved_rest, "a new equilibrium of the long run, ", "the old number of tools at rest, "), "k = ", r1, ". There, new tools and worn tools are equal, so an island with this k rests. ",
            if_positive(
                moved_rest,
                words(earns, if_positive(up, "In this model, income stops growing there. ", "In this model, income stops falling there. ")),
                words(if_positive(lines_moved, "Both lines moved, but they cross at the same number of tools again. ", "No line moved, so they cross at the same place. "), if_positive(other_income, earns, "")),
            ),
            if_positive(calc("-", size(calc("-", there, r1)), calc("*", r1, 0.005)), words("The way is long: after 20 years, k is ", there, "."), ""),
        ),
        neither(calm_now), hide=("point", "gap"),
    )  # fmt: skip
    s.step("plain", if_positive(both(calm, stood), "The island stays at rest", "The island is at rest now"), words("At k = ", k1, ", each person gets ", g1, " new tools a year and loses as many. The lines cross here, so the number of tools does not change."), calm_now, hide=("gap",))  # fmt: skip

    good = calc("least", *(calc("least", calc("least", f("s"), f("d")), calc("least", f("A"), f("k"))) for f in (d.now, d.start)))  # fmt: skip
    s.finish(good, "The steps need numbers above zero.")


