"""The steps of the other graphs in which two lines cross.

In each of them, a change that is not on the axes shifts or turns one line, the old point is no equilibrium any more, and
the economy moves along the line that stays. What differs is the reason why the economy moves, so each graph has its own words.

  labor      wage w and people L       demand and supply shift them, and the lowest wage is on the axis
  jobs       unemployment u, by month  s shifts the jobs lost, f turns the jobs found, and u is on the axis
  spending   gap x and real rate R     the bank shifts its flat line, a and r shift spending, and b turns it
  coin       the same, with the rate abroad and a coin that is fixed or can move
  saving     gap x and new tools       R and firms shift what firms want, families shift what saving leaves
  markets    tools and people          a fixed supply that stands upright, and a demand for each of them
"""

from __future__ import annotations

from pymacro101._live import calc, if_positive, words
from pymacro101._look import ALONG, GAP
from pymacro101._steps import (
    IN_ORDER,
    Steps,
    both,
    change,
    differ,
    goes,
    moves,
    neither,
    one_by_one,
    points,
    size,
    together,
)

AGAIN = "Now the next change."
THIS_YEAR = " The next steps compare it with the equilibrium after a change." + IN_ORDER
HELD = {"old": ("point",), "hide": ("was",)}


# Labor ---------------------------------------------------------------------------------------------


def labor_steps(d) -> None:
    w0, w1, n0, n1 = d.start("w"), d.now("w"), d.start("L"), d.now("L")
    cross = d.now("market wage")
    stuck0, stuck1 = (calc("-", f("floor"), calc("+", f("market wage"), 1e-6)) for f in (d.start, d.now))
    none1 = calc("round", d.now("without a job"))
    s = Steps(d, ("w", "L"))
    people = calc("round", n0)
    s.start("Start", words(if_positive(
        stuck0,
        words("The lowest wage of ", w0, " is higher than the wage at which both lines cross. Firms want ", people, " people, and ", calc("round", d.start("without a job")), " more people want a job and find none. So the market is not at its equilibrium."),
        words("Demand and supply cross at a wage of ", w0, " and ", people, " people. This is the equilibrium: everybody who wants a job at this wage has one."),
    ), " The next steps compare the market before and after a change.", IN_ORDER))  # fmt: skip
    free = both(neither(stuck0), neither(stuck1))
    asked = words("At the lowest wage, firms want ", if_positive(calc("-", n1, 0.5), words(calc("round", n1), " people, and ", none1, " more people want a job and find none."), words("nobody. ", none1, " people want a job, and nobody finds one.")))  # fmt: skip

    def shifted(letter: str, line: str, other: str, up: str, down: str, higher: tuple, lower: tuple) -> None:
        s.round([letter])
        far = calc("-", d.now(letter), d.start(letter))
        first = words(moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". ")))
        s.step("shift", f"Shift of the {line} line", words(first, f"The whole {line} line shifts to the ", if_positive(far, "right", "left"), " by ", calc("round", size(far)), f" people. The {other} line stays."), again=AGAIN, **HELD)  # fmt: skip
        firms, persons = calc("most", 0, d.now("demand − c × height", at={"height": w0})), d.now("supply + h × height", at={"height": w0})  # fmt: skip
        with s.drawn():
            d.line([firms, persons], [w0, w0], GAP, "", width=6)
        s.step("gap", "The old point is no equilibrium", words("At the old wage of ", w0, ", firms want ", calc("round", firms), " people now, and ", calc("round", persons), " people want a job. The wage cannot stay there."), free, hide=("was", "point"))  # fmt: skip
        with s.drawn():
            s.arrow([n0, n1], [w0, w1], "along", width=5)
        rises = calc("-", w1, w0)
        s.step("along", f"Movement along the {other} line", if_positive(rises, words("Firms look for more people than they find, so the wage rises. ", higher[0]), words("More people look for a job than firms need, so the wage falls. ", lower[0])), free, **HELD)  # fmt: skip
        s.step("plain", "The lowest wage does not stop the market now", words("At the lowest wage of ", w0, ", firms want ", calc("round", firms), " people now, and only ", calc("round", persons), " people want a job. Firms look for more people than they find, so the wage rises above the lowest wage."), both(stuck0, neither(stuck1), differ(w1, w0)), hide=("was", "point"))  # fmt: skip
        s.step("end", "New equilibrium", words("The market arrives at a new equilibrium: a wage of ", w1, ", and ", calc("round", n1), " people with a job. Everybody who wants a job at this wage has one."), neither(stuck1))  # fmt: skip
        s.step("gap", "The lowest wage stops the market", words(
            if_positive(
                both(neither(stuck0), differ(w0, w1)),
                words("More people look for a job than firms need, so the wage falls from ", w0, " to ", w1, ". This is the lowest wage, so it cannot fall further. Both lines cross at ", cross, ". "),
                words("Both lines now cross at a wage of ", cross, ", but the lowest wage is ", d.now("floor"), ", and the wage cannot fall further. "),
            ),
            asked, " So the market does not arrive at its equilibrium.",
        ), stuck1)  # fmt: skip

    shifted("demand", "demand", "supply", "Firms need more people at every wage", "Firms need fewer people at every wage", ("A higher wage brings more people to work.",), ("At a lower wage, fewer people want to work.",))  # fmt: skip
    shifted("supply", "supply", "demand", "More people want a job at every wage", "Fewer people want a job at every wage", ("At a higher wage, firms want fewer people.",), ("At a lower wage, firms want more people.",))  # fmt: skip

    s.round(["floor"])
    told = moves(d, "floor", words("The government raises the lowest wage: ", change(d, "floor"), ". "), words("The government lowers the lowest wage: ", change(d, "floor"), ". "))  # fmt: skip
    wage = differ(w1, w0)
    ends = [d.now("supply + h × height", at={"height": w}) for w in (w0, w1)]
    top = d.now("demand − c × height", at={"height": 0})  # above this wage, firms want nobody and the line has ended
    top = calc("/", top, calc("-", top, d.now("demand − c × height", at={"height": 1})))
    with s.drawn():
        s.arrow([n0, n1], [calc("least", w0, top), calc("least", w1, top)], "along", width=5)
        s.arrow(ends, [w0, w1], "along", width=5)
    s.step("along", "Movement along both lines", words(
        told, "The wage is on the axis, so neither line shifts. ", goes("The wage", w0, w1), ". ",
        if_positive(calc("-", w1, w0), words(if_positive(calc("-", n0, 0.5), if_positive(calc("-", n1, 0.5), "Firms move along the demand line and want fewer people.", "Firms move along the demand line to its end, where they want nobody."), "Firms already wanted nobody, and this stays so."), " People move along the supply line, and more of them want a job."), "Firms move along the demand line and want more people. People move along the supply line, and fewer of them want a job."),
    ), wage, hide=("was", "point", "gap"), again=AGAIN)  # fmt: skip
    s.step("gap", "The market is not at its equilibrium", words(asked, " Both lines cross at a wage of ", cross, ", but the wage cannot fall below the lowest wage, so both sides stay apart. In this model, a lowest wage above the crossing always costs jobs."), both(wage, stuck1))  # fmt: skip
    s.step("end", "New equilibrium", words("The lowest wage does not stop the market now. Both lines cross at a wage of ", w1, ", and everybody who wants a job at this wage has one."), both(wage, neither(stuck1)))  # fmt: skip
    s.step("plain", "Nothing changes", words(told, "The wage of the market is not below it, so it changes nothing."), neither(wage), again=AGAIN)  # fmt: skip
    together(s, d, ["demand", "supply", "floor"], goes("the wage", w0, w1), ", and ", goes("the number of people with a job", people, calc("round", n1)))
    s.finish()


# Jobs lost and jobs found --------------------------------------------------------------------------


def jobs_steps(d, lost: str, found: str, rest: object, old_rest: object) -> None:
    """The unemployment rate is on the axis, and the distance between the lines is its change in one month."""
    u0, u1 = d.start("u"), d.now("u")

    def at(source: str, u: object, start: object = ()) -> dict:
        return d.now(source, at={"u": u}, start=start)

    gain, loss = at(lost, u1), at(found, u1)
    up = calc("-", gain, loss)
    calm = calc("-", 0.005, size(calc("-", old_rest, u0)))
    calm_now = calc("-", 0.005, size(calc("-", rest, u1)))
    tenth, hundredth = (lambda x: _round(x, 10)), (lambda x: _round(x, 100))
    s = Steps(d, ("u",), "", 0, since=True)
    clean = ("rest", "was", "gap", "point")
    with s.drawn():
        d.mark(u0, d.start(lost), hover=words("u = ", tenth(u0)))
    s.start(if_positive(calm, "Start: unemployment is at rest", "Start: unemployment is on its way"), words(
        "At u = ", tenth(u0), " percent, of 100 people in the labor force, ", hundredth(d.start(lost)), " lose a job each month, and ", hundredth(d.start(found)), " find one. ",
        if_positive(calm, "So the unemployment rate stays the same. This rest is the equilibrium of the long run.", words("Both lines cross at u = ", tenth(old_rest), " percent, so unemployment is still on its way.")),
    ), hide=clean)  # fmt: skip

    s.round(["u"])
    path = d.sweep("u", u0, u1, "u", 20, even=True, start=True)
    with s.drawn():
        for source in (lost, found):
            s.arrow(path, d.sweep("u", u0, u1, source, 20, even=True, start=True), "jump", 20, 3)
        d.dot(u1, at(lost, u1, True), hover=words("u = ", tenth(u1)))
    s.step("plain", "Another unemployment rate", words(
        moves(d, "u", words("More people are unemployed at once: u goes from ", tenth(u0), " to ", tenth(u1), ". "), words("Fewer people are unemployed: u goes from ", tenth(u0), " to ", tenth(u1), ". ")),
        "The unemployment rate is on the axis, so neither line shifts. The island stands at once at another place on the same two lines. This is a jump: no month has passed yet.",
    ), hide=clean)  # fmt: skip

    def dot(y: object) -> None:
        with s.drawn():
            d.dot(u1, y, hover=words("u = ", tenth(u1)))

    s.round(["s"])
    dot(at(found, u1, ["f"]))
    s.step("shift", "Shift of the jobs lost line", words(
        moves(d, "s", words("More workers lose their job each month: ", change(d, "s"), ". At every unemployment rate, more people lose a job. The whole line shifts up, and a little less where unemployment is high, because fewer people have a job there. "), words("Fewer workers lose their job each month: ", change(d, "s"), ". At every unemployment rate, fewer people lose a job. The whole line shifts down, and a little less where unemployment is high, because fewer people have a job there. ")),
        "The jobs found line stays.",
    ), again=AGAIN, hide=clean)  # fmt: skip
    s.round(["f"])
    dot(gain)
    s.step("turn", "Turn of the jobs found line", words(
        moves(d, "f", words("The unemployed find a job more often: ", change(d, "f"), ". "), words("The unemployed find a job less often: ", change(d, "f"), ". ")),
        "The line still starts at zero, so it turns there and becomes ", if_positive(calc("-", d.now("f"), d.start("f")), "steeper", "flatter"), ". The jobs lost line stays.",
    ), again=AGAIN, hide=clean)  # fmt: skip

    s.round([], whole=True)
    stood = calc("-", 1e-9, size(calc("-", u1, u0)))
    with s.drawn():
        d.line([u1, u1], [loss, gain], GAP, "", width=6)
        d.dot(u1, gain, hover=words("u = ", tenth(u1)))
    s.step("gap", if_positive(both(calm, stood), "The old rest is no equilibrium", "Unemployment is not at rest"), words(
        "At u = ", tenth(u1), " percent, of 100 people in the labor force, ", hundredth(gain), " lose a job each month, and ", hundredth(loss), " find one. So the unemployment rate will be ",
        points(hundredth(size(up))), if_positive(up, " higher", " lower"), " after one month. Today it is still ", tenth(u1), " percent. The movement along the lines comes month by month.",
    ), neither(calm_now), hide=clean)  # fmt: skip
    u2 = d.now("u", year=1)
    with s.drawn():
        for source in (lost, found):
            s.arrow(d.sweep("u", u1, u2, "u", 6, even=True), d.sweep("u", u1, u2, source, 6, even=True), "along", 6, 4, short=True)
        d.line([u2, u2], [at(found, u2), at(lost, u2)], GAP, words("u = ", hundredth(u2)), width=6)  # a point would hide a short arrow
    s.step("along", "Month 1: a movement along both lines", words(
        "After one month, the unemployment rate ", if_positive(up, "rises", "falls"), " from ", hundredth(u1), " to ", hundredth(u2), " percent. It is on the axis, so the island moves along both lines, and neither line shifts. Now ", hundredth(at(lost, u2)), " lose a job each month, and ", hundredth(at(found, u2)), " find one, so the next change is ", if_positive(calc("-", size(up), size(calc("-", at(lost, u2), at(found, u2)))), "smaller", "larger"), ".",
    ), neither(calm_now), hide=clean, year=1)  # fmt: skip
    path = d.sweep("u", u1, rest, "u", 30, even=True)
    with s.drawn():
        for source in (lost, found):
            s.arrow(path, d.sweep("u", u1, rest, source, 30, even=True), "along", 30, 4)
    s.step("along", "All months together: along both lines", words(
        "Month after month, unemployment ", if_positive(up, "rises. More unemployed people look for a job, so more of them find one, and fewer people are left who can lose one.", "falls. Fewer unemployed people look for a job, so fewer of them find one, and more people have a job that they can lose."),
        " The unemployment rate is on the axis, so neither line shifts now.",
    ), neither(calm_now), hide=clean)  # fmt: skip
    new = calc("-", size(calc("-", rest, old_rest)), 1e-4)
    s.step("end", if_positive(new, if_positive(calm, "New equilibrium: at rest again", "New equilibrium: at rest"), "At rest, with the same unemployment rate"), words(
        "Month after month, unemployment comes closer and closer to ", if_positive(new, "a new equilibrium, ", "the same rate as at the old rest, "), "u = ", tenth(rest), " percent. There, as many people find a job as lose one. People still lose and find jobs, but both numbers are equal.",
    ), neither(calm_now), hide=("point", "gap"))  # fmt: skip
    s.step("plain", if_positive(both(calm, stood), "Unemployment stays at rest", "Unemployment is at rest now"), words("At u = ", tenth(u1), " percent, as many people find a job as lose one, so the unemployment rate does not change.", if_positive(both(differ(d.now("s"), d.start("s"), 1e-9), differ(d.now("f"), d.start("f"), 1e-9)), if_positive(calc("-", d.now("s"), d.start("s")), " But more people lose a job each month than before, and more people find one.", " But fewer people lose a job each month than before, and fewer people find one."), "")), calm_now, hide=("gap",))  # fmt: skip
    ok = calc("-", 0.95, calc("+", d.now("s"), d.now("f")))  # with more, one month is too long: the rate jumps over the rest
    s.finish(both(ok, calc("-", d.now("s"), 1e-6), calc("-", d.now("f"), 1e-6)), "The steps need s and f above zero, and together below 0.95.")  # fmt: skip


def _round(x: object, to: int) -> dict:
    return calc("/", calc("round", calc("*", x, to)), to)


# Spending and the central bank ---------------------------------------------------------------------


def _flat_and_sloped(s: Steps, d, x0: object, x1: object, r0: object, r1: object, wants: object) -> dict:
    """Pieces that the graphs with a flat line of the bank share."""
    return {
        "bank": differ(r1, r0), "people": differ(wants, x0), "output": differ(x1, x0),
        "end": words("The economy arrives at a new equilibrium for this year: a real interest rate of ", r1, " percent and an output gap of ", x1, " percent. Both lines cross here."),
        "more": words("With the changes so far, the new equilibrium would be a real interest rate of ", r1, " percent and an output gap of ", x1, " percent. But something else changed too."),
    }  # fmt: skip


def bank_steps(s: Steps, d, letter: str, first: object, x0: object, x1: object, r0: object, r1: object, test: object, reasons: tuple, deaf: str = "People do not react to the interest rate (b = 0), so the spending line is upright, and output stays.") -> None:
    """The flat line of the bank shifts, and the economy moves along the line of spending."""
    rises = calc("-", r1, r0)
    s.step("shift", "Shift of the central bank line", words(first, goes("The real interest rate", r0, r1, " percent"), ", so the whole line of the central bank shifts ", if_positive(rises, "up", "down"), ". The spending line stays."), test, again=AGAIN, **HELD)  # fmt: skip
    with s.drawn():
        d.line([x0, x0], [r0, r1], GAP, "", width=5)
    s.step("gap", "The old point is no equilibrium", words("At a real interest rate of ", r1, " percent, people want to buy ", if_positive(rises, "less", "more"), " than before. The old point is not on the new line of the central bank."), both(test, differ(x1, x0)), **HELD)  # fmt: skip
    with s.drawn():
        s.arrow([x0, x1], [r0, r1], "along", width=5)
    s.step("along", "Movement along the spending line", if_positive(differ(x1, x0), if_positive(rises, words(reasons[0], " Output falls."), words(reasons[1], " Output rises.")), deaf), test, **HELD)  # fmt: skip


def spending_shifts(s: Steps, d, first: object, x0: object, x1: object, r0: object, test: object, keeps: object = "The central bank keeps its interest rate") -> None:
    """The line of spending shifts, and the economy moves along the flat line of the bank."""
    more = calc("-", x1, x0)
    s.step("shift", "Shift of the spending line", words(first, "At every interest rate, people buy ", if_positive(more, "more", "less"), ". The whole spending line shifts to the ", if_positive(more, "right", "left"), ". The line of the central bank stays."), test, again=AGAIN, **HELD)  # fmt: skip
    with s.drawn():
        s.arrow([x0, x1], [r0, r0], "along", width=5)
    s.step("along", "Movement along the central bank line", words("The old point is not on the new spending line, so the economy cannot stay there. ", keeps, ", so its line is flat, and nothing takes back a part of the change. Output ", if_positive(more, "rises", "falls"), " by ", points(more), "."), test, **HELD)  # fmt: skip


def policy_steps(d, spend) -> None:
    """`spend` gives the output gap at a real interest rate."""
    x0, x1, r0, r1 = d.start("x"), d.now("x"), d.start("R"), d.now("R")
    s = Steps(d, ("x", "R"))
    s.start("Start: the equilibrium", words("The line of the central bank shows its real interest rate, ", r0, " percent. The spending line shows how much people buy at each rate. They cross at an output gap of ", x0, " percent. This is the equilibrium of this year.", THIS_YEAR))  # fmt: skip
    p = _flat_and_sloped(s, d, x0, x1, r0, r1, spend(r0))
    s.round(["b"])
    s.step("turn", "Turn of the spending line", words(
        moves(d, "b", words("People react more strongly to the interest rate: ", change(d, "b"), ". "), words("People react less strongly to the interest rate: ", change(d, "b"), ". ")),
        "The spending line turns around the point where the real interest rate is normal, ", d.now("r"), " percent, and ", if_positive(calc("-", d.now("b"), 1e-9), if_positive(calc("-", d.now("b"), d.start("b")), "becomes flatter", "becomes steeper"), "is upright now"), ". The line of the central bank stays.",
    ), again=AGAIN, **HELD)  # fmt: skip
    s.step("plain", "The equilibrium stays", "The point where the line turned is the point where the economy already was. So output stays, and only the answer to a change of the interest rate is different now.", neither(p["output"]))  # fmt: skip
    with s.drawn():
        s.arrow([x0, x1], [r0, r0], "along", width=5)
    s.step("along", "Movement along the central bank line", words("The old point is not on the new spending line. ", if_positive(calc("-", r0, d.now("r")), moves(d, "b", "The rate is above normal, and people now react more strongly, so they buy even less. ", "The rate is above normal, but people now react less strongly, so they buy more than before. "), moves(d, "b", "The rate is below normal, and people now react more strongly, so they buy even more. ", "The rate is below normal, but people now react less strongly, so they buy less than before. ")), "At the same interest rate, ", goes("the output gap", x0, x1, " percent"), "."), p["output"], **HELD)  # fmt: skip
    s.step("end", "New equilibrium", "", p["output"], last=p["end"], more=p["more"])
    slow = ("Loans cost more, so people and firms buy less.", "Loans cost less, so people and firms buy more.")
    # first what happens to people, and then the answer of the bank
    for letter, up, down in (("a", "People want to buy more, for example because more tourists come", "People want to buy less, for example because they lose confidence"), ("r", "The normal interest rate is higher", "The normal interest rate is lower")):  # fmt: skip
        s.round([letter])
        why = ("", "") if letter == "a" else (if_positive(p["output"], "More projects are worth a loan. ", ""), if_positive(p["output"], "Fewer projects are worth a loan. ", ""))
        first = moves(d, letter, words(up, ": ", change(d, letter), ". ", why[0]), words(down, ": ", change(d, letter), ". ", why[1]))
        spending_shifts(s, d, first, x0, x1, r0, p["output"])
        s.step("end", "New equilibrium", "", p["output"], last=p["end"], more=p["more"])
        s.step("plain", "The spending line stays", words(first, "But people do not react to the interest rate (b = 0), so nothing changes."), neither(p["output"]), again=AGAIN)  # fmt: skip
    for letter, up, down in (("expected π", "People expect a higher inflation", "People expect a lower inflation"), ("i", "The central bank raises its interest rate", "The central bank lowers its interest rate")):  # fmt: skip
        s.round([letter])
        slowly = " This does not change what people expect, so the real rate moves too. "  # true also when expected π moved in the round before
        more = " A loan is paid back in coins that buy less, so it costs less in goods. " if letter == "expected π" else slowly
        less = " A loan is paid back in coins that buy more, so it costs more in goods. " if letter == "expected π" else slowly
        first = moves(d, letter, words(up, ": ", change(d, letter), ".", more), words(down, ": ", change(d, letter), ".", less))
        bank_steps(s, d, letter, first, x0, x1, r0, r1, p["bank"], slow)
        s.step("end", "New equilibrium", "", p["bank"], last=p["end"], more=p["more"])
        s.step("plain", "The line of the central bank stays", words(first, "But the real interest rate stays, so nothing changes."), neither(p["bank"]), again=AGAIN)  # fmt: skip
    together(s, d, ["b", "a", "r", "expected π", "i"], goes("the real interest rate", r0, r1, " percent"), ", and ", goes("the output gap", x0, x1, " percent"))
    s.finish(both(calc("+", d.now("b"), 1e-9), calc("+", d.start("b"), 1e-9)), "The steps need b of zero or more.")


def coin_steps(d) -> None:
    """The same two lines, with savings that cross the border, and a coin that is fixed or can move."""
    x0, x1, r0, r1 = d.start("x"), d.now("x"), d.start("R"), d.now("R")
    s = Steps(d, ("x", "R"))
    s.start("Start: the equilibrium", words("The line of the central bank shows the real interest rate, ", r0, " percent. The spending line shows how much people buy at each rate. They cross at an output gap of ", x0, " percent, the equilibrium of this year. The next steps explain a change within this year. Their order is not time."))  # fmt: skip
    p = _flat_and_sloped(s, d, x0, x1, r0, r1, x1)
    pinned, moving = calc("-", d.now("fixed × free"), 0.5), calc("-", d.now("(1 − fixed) × free"), 0.5)
    closed = calc("-", 0.5, d.now("free"))
    coin = goes("The coin", _round(d.start("E"), 10), _round(d.now("E"), 10), " notes")
    was_moving = calc("-", d.start("(1 − fixed) × free"), 0.5)
    lends, trades = calc("-", d.now("loans"), 1e-9), calc("-", d.now("trade"), 1e-9)

    def reasons(cost: str, less: str, rises: str) -> dict:
        """Why people buy less when the rate rises: loans, the coin, or both of them."""
        loans = f"Loans cost {cost}, so people and firms buy {less}"
        coin_ = if_positive(
            trades, if_positive(lends, words(loans, f". The coin {rises}, so foreign buyers buy {less} too."), f"The coin {rises}, so foreign buyers buy {less}."),
            f"{loans}. The coin {rises} too, but foreign buyers do not react (trade = 0).",
        )  # fmt: skip
        return if_positive(moving, coin_, loans + ".")

    slow = reasons("more", "less", "rises"), reasons("less", "more", "falls")
    deaf = "Loans do not react to the interest rate (loans = 0), so the spending line is upright, and output stays."

    s.round(["fixed", "free"])
    s.step("plain", "Another rule for the coin", words(
        if_positive(moving, if_positive(
            calc("-", 0.5, d.start("fixed")),
            "Money can cross the border now, so the interest rate moves the coin. The coin is flexible, so the island still chooses its own interest rate. ",
            if_positive(calc("-", d.start("free"), 0.5), "The value of the coin can change now, so the island can choose its own interest rate. ", "The value of the coin can change now, and money can cross the border, so the interest rate moves the coin. The island still chooses its own interest rate. "),
        ), if_positive(pinned, "The coin is fixed, and money can cross the border. So the island has to take the interest rate from abroad. ", if_positive(calc("-", d.now("fixed"), 0.5), "The coin is fixed, but money cannot cross the border freely. So the island can choose its own interest rate. ", "Money cannot cross the border freely, so savings do not move the coin. "))),
        if_positive(differ(d.now("E"), d.start("E"), 1e-6), words(coin, if_positive(trades, if_positive(calc("-", d.now("E"), d.start("E")), ", so foreign buyers buy less. ", ", so foreign buyers buy more. "), ", but foreign buyers do not react (trade = 0). ")), ""),
        if_positive(calc("most", moving, was_moving), if_positive(
            trades,
            words("The spending line turns around the real rate from abroad, ", d.now("foreign R"), " percent. ", if_positive(moving, "It is flatter now, because the interest rate also moves the coin. ", words("It is ", if_positive(lends, "steeper", "upright"), " now, because the interest rate works only through loans. "))),
            "The spending line stays, because foreign buyers do not react to the coin. ",
        ), "The spending line stays. "),
        if_positive(p["bank"], words("The line of the central bank shifts ", if_positive(calc("-", r1, r0), "up", "down"), ": ", goes("the real interest rate", r0, r1, " percent"), ". "), ""),
        goes("The output gap", x0, x1, " percent"), ".",
    ), again=AGAIN)  # fmt: skip

    s.round(["foreign i"])
    first = moves(d, "foreign i", words("The interest rate abroad rises: ", change(d, "foreign i"), ". "), words("The interest rate abroad falls: ", change(d, "foreign i"), ". "))  # fmt: skip
    follow = words(first, "The coin is fixed and money can cross the border, so the island has to follow. ")
    bank_steps(s, d, "foreign i", follow, x0, x1, r0, r1, both(pinned, p["bank"]), slow, deaf)
    drawn = words(first, moves(d, "foreign i", "Savings earn more abroad than before, so savers sell coins. ", "Savings earn less abroad than before, so savers buy coins. "), coin, ". ", moves(d, "foreign i", "The goods of the island are cheaper for foreign buyers now. ", "The goods of the island are more expensive for foreign buyers now. "))  # fmt: skip
    spending_shifts(s, d, drawn, x0, x1, r0, both(moving, p["output"]))
    s.step("end", "New equilibrium", "", calc("most", p["bank"], p["output"]), last=p["end"], more=p["more"])
    s.step("plain", if_positive(moving, "Output stays", "Nothing changes on the island"), words(first, if_positive(closed, "But money cannot cross the border freely, so this does not reach the island.", if_positive(moving, words(coin, ", but foreign buyers do not react (trade = 0). So the lines stay."), "The lines stay where they are."))), neither(calc("most", p["bank"], p["output"])), again=AGAIN)  # fmt: skip

    s.round(["own i"])
    first = if_positive(pinned, moves(d, "own i", words("The central bank of the island wants a higher interest rate: ", change(d, "own i"), ". "), words("The central bank of the island wants a lower interest rate: ", change(d, "own i"), ". ")), moves(d, "own i", words("The central bank of the island raises its interest rate: ", change(d, "own i"), ". "), words("The central bank of the island lowers its interest rate: ", change(d, "own i"), ". ")))  # fmt: skip
    bank_steps(s, d, "own i", first, x0, x1, r0, r1, p["bank"], slow, deaf)
    s.step("end", "New equilibrium", if_positive(moving, words(coin, "."), ""), p["bank"], last=p["end"], more=p["more"])
    s.step("plain", "Nothing changes", words(first, "But the coin is fixed and money can cross the border, so the island has to take the interest rate from abroad."), neither(p["bank"]), again=AGAIN)  # fmt: skip

    s.round(["a"])
    first = moves(d, "a", words("People want to buy more: ", change(d, "a"), ". "), words("People want to buy less: ", change(d, "a"), ". "))
    spending_shifts(s, d, first, x0, x1, r0, p["output"], if_positive(pinned, "The coin is fixed and money can cross the border, so the bank cannot change its rate to help. The interest rate stays", "The central bank keeps its interest rate"))  # fmt: skip
    s.step("end", "New equilibrium", "", p["output"], last=p["end"], more=p["more"])
    together(s, d, ["fixed", "free", "foreign i", "own i", "a"], goes("the real interest rate", r0, r1, " percent"), ", and ", goes("the output gap", x0, x1, " percent"))
    s.finish()


def spending_steps(d) -> None:
    """One line only: the interest rate is on the axis, and everything else moves the line."""
    r, x = d.now("R"), goes("The output gap", d.start("x"), d.now("x"), " percent")
    here = words(" At R = ", r, ", ", goes("the output gap", d.start("x"), d.now("x"), " percent"), ".")
    moved = differ(d.start("x"), d.now("x"))

    def why(letter: str, up: str, down: str) -> object:
        return moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))

    more = calc("-", d.now("x"), d.start("x"))

    def shift(letter: str) -> dict:
        return words(f"{letter} is not on the axes, so the whole line shifts to the ", if_positive(more, "right", "left"), ": at every interest rate, people buy ", if_positive(more, "more", "less"), ".", here)  # fmt: skip

    b = d.now("b")
    one_by_one(d, words("At a real interest rate of ", r, " percent, the output gap is ", d.now("x"), " percent. The interest rate is on the axis, so a change of R moves the point along the line. A change of a or r shifts the whole line, and a change of b turns it."), [  # fmt: skip
        (["b"], [("turn", "Turn of the spending line", words(why("b", "People react more strongly to the interest rate", "People react less strongly to the interest rate"), "b is not on the axes. The line turns around the point where the interest rate is normal, ", d.now("r"), " percent, and ", if_positive(calc("-", b, 1e-9), if_positive(calc("-", b, d.start("b")), "becomes flatter", "becomes steeper"), "is upright now"), ".", here))]),
        (["a"], [("shift", "Shift of the spending line", words(why("a", "People want to buy more, for example because more tourists come", "People want to buy less, for example because they lose confidence"), shift("a")))]),
        (["r"], [("shift", "Shift of the spending line", words(why("r", "More projects are worth a loan, so the normal interest rate is higher", "Fewer projects are worth a loan, so the normal interest rate is lower"), shift("r")), moved), ("plain", "The spending line stays", words(why("r", "The normal interest rate is higher", "The normal interest rate is lower"), "But people do not react to the interest rate (b = 0), so the line stays."), neither(moved))]),
        (["R"], [("along", "Movement along the spending line", words(why("R", "Loans cost more", "Loans cost less"), "R is on the axis, so the line stays, and the point moves along it. ", if_positive(moved, words(if_positive(more, "People and firms buy more. ", "People and firms buy less. "), x), "People do not react to the interest rate (b = 0), so output stays"), "."))]),
    ], words("Together, ", goes("the output gap", d.start("x"), d.now("x"), " percent"), "."), calc("+", calc("least", b, d.start("b")), 1e-9), "The steps need b of zero or more.", free=("x", "R"))  # fmt: skip


# Saving and new tools ------------------------------------------------------------------------------


def saver_steps(d, saved) -> None:
    """`saved` gives what saving leaves for new tools at an output gap."""
    x0, x1, t0, t1 = d.start("x"), d.now("x"), d.start("I"), d.now("I")
    s = Steps(d, ("x",))
    s.start("Start: the equilibrium", words("Both lines cross at an output gap of ", x0, " percent: firms want new tools for ", t0, " percent of potential output, and saving leaves as much. This is the equilibrium of this year.", THIS_YEAR))  # fmt: skip
    more = calc("-", x1, x0)
    end = words("The economy arrives at a new equilibrium for this year: an output gap of ", x1, " percent, and new tools of ", t1, " percent. Saving leaves as much as firms want again.")  # fmt: skip
    so_far = words("With the changes so far, the new equilibrium would be an output gap of ", x1, " percent, and new tools of ", t1, " percent. But something else changed too.")  # fmt: skip
    passed = calc("-", d.now("share"), 1e-9)

    wants = differ(t1, t0)  # with b = 0, firms do not react to R
    for letter, up, down in (("R", "Loans cost more", "Loans cost less"), ("firms", "Firms want to build more", "Firms want to build less")):
        s.round([letter])
        first = moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))
        s.step("shift", "Shift of what firms want", words(first, "At every output gap, firms want ", if_positive(calc("-", t1, t0), "more", "fewer"), " new tools. Their line shifts ", if_positive(calc("-", t1, t0), "up", "down"), " by ", size(calc("-", t1, t0)), ". What saving leaves stays."), wants, again=AGAIN, **HELD)  # fmt: skip
        with s.drawn():
            d.line([x0, x0], [t0, t1], GAP, "", width=5)
        s.step("gap", "The old point is no equilibrium", words("At the old output, saving leaves ", t0, " percent for new tools, and firms want ", t1, ". ", if_positive(more, "People want to buy more than firms make, and the stores are empty.", "Goods stay in the stores."), " So output cannot stay there."), wants, **HELD)  # fmt: skip
        with s.drawn():
            s.arrow([x0, x1], [t0, t1], "along", width=5)
        s.step("along", "Movement along the line of saving", words(
            if_positive(more, "Firms make more, so people earn more, and they save more. ", "Firms make less, so people earn less, and they save less. "), "The economy moves along the line of saving. ",
            if_positive(passed, words("People also pass on a part of the change, so output changes by ", size(more), ", more than the change of ", size(calc("-", t1, t0)), " in new tools."), ""),
        ), wants, **HELD)  # fmt: skip
        s.step("end", "New equilibrium", "", wants, last=end, more=so_far)
        s.step("plain", "What firms want stays", words(first, "But firms do not react to the interest rate (b = 0), so nothing changes."), neither(wants), again=AGAIN)  # fmt: skip

    s.round(["share"])
    s.step("turn", "Turn of what saving leaves", words(
        moves(d, "share", words("People pass on a larger part of a change in income: ", change(d, "share"), ". So they save a smaller part of it. "), words("People pass on a smaller part of a change in income: ", change(d, "share"), ". So they save a larger part of it. ")),
        "The line turns around the output gap of zero, and becomes ", if_positive(calc("-", d.now("share"), d.start("share")), "flatter", "steeper"), ". What firms want stays.", if_positive(calc("-", size(x0), 1e-9), if_positive(x0, moves(d, "share", " Income is above normal here. People now raise their buying by more, and their saving by less.", " Income is above normal here. People now raise their buying by less, and their saving by more."), moves(d, "share", " Income is below normal here. People now cut their buying by more, and their saving by less.", " Income is below normal here. People now cut their buying by less, and their saving by more.")), ""),
    ), again=AGAIN, **HELD)  # fmt: skip
    s.step("plain", "The equilibrium stays", "The line turned around the point where the economy already was, so output stays. Only the answer to a change is different now.", neither(differ(x1, x0)))  # fmt: skip

    def along() -> None:
        left = saved(x0)
        with s.drawn():
            d.line([x0, x0], [t0, left], GAP, "", width=5)
        s.step("gap", "The old point is no equilibrium", words("At the old output, saving now leaves ", left, " percent for new tools, and firms want ", t0, ". ", if_positive(more, "People want to buy more than firms make, and the stores are empty.", "Goods stay in the stores."), " So output cannot stay there."), differ(x1, x0), **HELD)  # fmt: skip
        with s.drawn():
            s.arrow([x0, x1], [t0, t1], "along", width=5)
        s.step("along", "Movement along what firms want", words(
            "Firms want the same new tools at every output, so their line is flat. ",
            if_positive(more, "Firms make more, so people earn more, and they save more, until saving leaves as much as firms want.", "Firms make less, so people earn less, and they save less, until saving leaves only as much as firms want."),
        ), differ(x1, x0), **HELD)  # fmt: skip
        s.step("end", "New equilibrium", "", differ(x1, x0), last=end, more=so_far)

    along()
    s.round(["families"])
    s.step("shift", "Shift of what saving leaves", words(
        moves(d, "families", words("Families buy more: ", change(d, "families"), ". At every output gap, saving leaves less for new tools. The whole line shifts down by ", size(calc("-", saved(x0), t0)), ". "), words("Families buy less, and want to save more: ", change(d, "families"), ". At every output gap, saving leaves more for new tools. The whole line shifts up by ", size(calc("-", saved(x0), t0)), ". ")),
        "What firms want stays.",
    ), again=AGAIN, **HELD)  # fmt: skip
    along()
    together(s, d, ["R", "firms", "share", "families"], goes("the output gap", x0, x1, " percent"), ", and ", goes("the part for new tools", t0, t1, " percent"))
    s.finish()


# Tools and people at work --------------------------------------------------------------------------


def market_steps(d) -> None:
    """Two markets at once. The number of tools and of people is given in a year, so both supply lines stand upright."""
    s = Steps(d, ("K", "L", "r", "w"))
    r0, r1, w0, w1 = d.start("r"), d.now("r"), d.start("w"), d.now("w")
    s.start("Start: the equilibrium", words("In each market, demand and supply cross: a tool earns ", r0, ", and a person earns ", w0, ". The numbers of tools and of people are given, so both supply lines stand upright.", " The next steps compare the two markets before and after a change.", IN_ORDER))  # fmt: skip

    def arrows(tools: tuple, people: tuple) -> None:
        for panel, (xs, ys) in (("", tools), ("2", people)):
            s.d.arrow(xs, ys, ALONG, 20 if isinstance(xs, dict) else 1, panel)
            t = s.d.data[-1]
            t["line"], t["long"] = {"color": ALONG, "width": 5}, 0.03

    def two(letter: str, own: str, other: str, pay: str, others: str, first: object, tools: tuple, people: tuple, why: tuple, mine: tuple, theirs: tuple) -> None:  # fmt: skip
        s.round([letter])
        up = calc("-", d.now(letter), d.start(letter))
        s.step("shift", f"Shift of the supply of {own}", words(first, f"In the market for {own}, the supply line shifts to the ", if_positive(up, "right", "left"), f". In the market for {other}, the demand curve shifts ", if_positive(up, "up", "down"), ": ", if_positive(up, *why)), again=AGAIN, **HELD)  # fmt: skip
        with s.drawn():
            arrows(tools, people)
        s.step("along", f"Movement along the demand for {own}", words(if_positive(up, *mine[0]), " ", goes(mine[1], mine[2], mine[3]), ". ", if_positive(up, *theirs[0]), " ", goes(theirs[1], theirs[2], theirs[3]), f". In the market for {other}, the point moves along the supply line."), **HELD)  # fmt: skip
        s.step("end", "New equilibrium", words("Demand and supply cross again in both markets: a tool earns ", r1, ", and a person earns ", w1, "."))  # fmt: skip

    k0, k1, l0, l1 = d.start("K"), d.now("K"), d.start("L"), d.now("L")
    two(
        "K", "tools", "people", "rent", "wage",
        moves(d, "K", words("The economy has more tools: ", change(d, "K"), ". "), words("The economy has fewer tools: ", change(d, "K"), ". ")),
        (d.sweep("K", k0, k1, "K", 20, even=True, start=True), d.sweep("K", k0, k1, "r", 20, even=True, start=True)), ([l1, l1], [w0, w1]),
        ("each person works with more tools and makes more.", "each person works with fewer tools and makes less."),
        (("More tools look for the same people, and each further tool adds less than the one before, so firms pay less for a tool.", "Tools are scarcer, and firms keep the uses that bring the most, so they pay more for a tool."), "The rent of a tool", r0, r1),
        (("Firms pay more for people who make more.", "Firms pay less for people who make less."), "The wage", w0, w1),
    )  # fmt: skip
    two(
        "L", "people", "tools", "wage", "rent",
        moves(d, "L", words("There are more people who work: ", change(d, "L"), ". "), words("There are fewer people who work: ", change(d, "L"), ". ")),
        ([k1, k1], [r0, r1]), (d.sweep("L", l0, l1, "L", 20, even=True, start=True), d.sweep("L", l0, l1, "w", 20, even=True, start=True)),
        ("each tool has more people who use it, so it brings more.", "each tool has fewer people who use it, so it brings less."),
        (("More people share the same tools, and each further person adds less than the one before, so firms pay less for a person.", "People are scarcer, and each one has more tools, so firms pay more for a person."), "The wage", w0, w1),
        (("Firms pay more for a tool that brings more.", "Firms pay less for a tool that brings less."), "The rent of a tool", r0, r1),
    )  # fmt: skip
    s.round(["A"])
    up = calc("-", d.now("A"), d.start("A"))
    s.step("shift", "Shift of both demand curves", words(moves(d, "A", words("Tools and people make more: ", change(d, "A"), ". "), words("Tools and people make less: ", change(d, "A"), ". ")), "Firms want to pay ", if_positive(up, "more", "less"), " for each tool and for each person. Both demand curves shift ", if_positive(up, "up", "down"), ". Both supply lines stay."), again=AGAIN, **HELD)  # fmt: skip
    with s.drawn():
        arrows(([k1, k1], [r0, r1]), ([l1, l1], [w0, w1]))
    s.step("along", "Movement along both supply lines", words("The numbers of tools and of people are given, so only the prices change. ", goes("The rent of a tool", r0, r1), ", and ", goes("the wage", w0, w1), "."), **HELD)  # fmt: skip
    s.step("end", "New equilibrium", words("Demand and supply cross again in both markets: a tool earns ", r1, ", and a person earns ", w1, ". Both change by the same percentage as A."))  # fmt: skip
    together(s, d, ["K", "L", "A"], goes("the rent of a tool", r0, r1), ", and ", goes("the wage", w0, w1))
    s.finish()

