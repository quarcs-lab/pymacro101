"""The steps of the graphs in which one line, or two lines with the same question, show an answer for every number on the axis.

Nothing crosses here, so there is no equilibrium to speak of. What a student has to tell apart is a movement along the
line, when the number on the axis changes, and a shift or a turn of the line, when another number changes. Each step uses
the usual picture, with only one number changed.

A curve of resting points, or of the long run, is another thing. Each of its points needs many years, and on the way from
one to the other the economy is not on the curve. So these graphs compare two places and claim no movement along.
"""

from __future__ import annotations

from pymacro101._live import calc, if_positive, words
from pymacro101._steps import both, change, differ, goes, grows, instead, moves, neither, one_by_one, size


def why(d, letter: str, up: str, down: str) -> object:
    return moves(d, letter, words(up, ": ", change(d, letter), ". "), words(down, ": ", change(d, letter), ". "))


def _tenth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 10)), 10)


def _up(d, letter: str) -> dict:
    return calc("-", d.now(letter), d.start(letter))


def rest_lesson(d) -> dict:
    """What another saving rate brings in the long run: more saving can leave more or less to consume."""
    up, richer = _up(d, "s"), calc("-", d.now("c*"), d.start("c*"))
    told = if_positive(
        up,
        if_positive(richer, "Income grows so much that people can also consume more, although they save a larger part of it.", "Income grows, but people save so much of it that less is left to consume."),
        if_positive(richer, "Income falls, but people save so much less of it that they can consume more.", "Income falls so much that people also consume less, although they save a smaller part of it."),
    )  # fmt: skip
    return if_positive(calc("-", size(richer), calc("*", d.start("c*"), 5e-3)), told, "")


def rest_steps(d) -> None:
    """Income at rest and consumption at rest for every saving rate."""
    income = goes("Income at rest", d.start("y*"), d.now("y*"))
    use = goes("consumption at rest", d.start("c*"), d.now("c*"))
    result = words(income, ", and ", use, ".")
    one_by_one(d, words("With a saving rate of ", d.now("s"), ", income per person at rest is ", d.now("y*"), ", and people can consume ", d.now("c*"), " of it. The saving rate is on the axis, so another s is another place on the same curves. A change of A or d moves both curves."), [  # fmt: skip
        (["s"], [("plain", "Another place on the same curves", words(why(d, "s", "People save a larger part of their income", "People save a smaller part of their income"), "Both curves stay. ", result, " This compares two resting points. The way between them takes many years, and it is not on these curves."))]),
        (["A"], [("shift", "Shift of both curves", words(why(d, "A", "People produce more with the same tools", "People produce less with the same tools"), "A is not on the axes, so both curves shift ", if_positive(_up(d, "A"), "up", "down"), ": for every saving rate, the island rests with ", if_positive(_up(d, "A"), "more", "fewer"), " tools and ", if_positive(_up(d, "A"), "more", "less"), " income. ", result))]),
        (["d"], [("shift", "Shift of both curves", words(why(d, "d", "Tools wear out faster", "Tools wear out more slowly"), "d is not on the axes, so both curves shift ", if_positive(_up(d, "d"), "down", "up"), ": for every saving rate, the island rests with ", if_positive(_up(d, "d"), "fewer tools and less", "more tools and more"), " income. ", result))]),
    ], words("Together, ", goes("income at rest", d.start("y*"), d.now("y*")), ", and ", use, "."), free=("s",))  # fmt: skip


def never_an_idea(d) -> dict:
    """Why the point of the long run is at zero. Without researchers only this point is there, and without new ideas the whole curve."""
    return if_positive(calc("-", d.now("z"), 1e-9), "An island that never had a researcher has no ideas at all, so its income in the long run is zero.", "The whole curve of the long run is at zero, because an island that never found an idea has none.")  # fmt: skip


def share_steps(d) -> None:
    """Income this year and in the long run, for every share of researchers."""
    today = goes("Income this year", d.start("y"), d.now("y"))
    later = instead("income on an island that was always like this", d.start("y*"), d.now("y*"))
    late = words("With as many people as today, ", later, ".")
    up, better = _up(d, "share"), calc("-", d.now("y*"), d.start("y*"))
    ideas, found = calc("-", d.now("z"), 1e-9), calc("-", d.now("z × share"), 1e-9)
    none = words("Nobody finds new ideas now, but the old ones stay, so income stays at ", d.now("y"), ". ", never_an_idea(d))
    lesson = if_positive(
        up,
        if_positive(better, "more ideas: ", "more ideas, but fewer people make goods: "),
        if_positive(better, "fewer ideas, but more people make goods: ", "fewer ideas: "),
    )
    other = words("An island that always had this share has found ", lesson, instead("its income", d.start("y*"), d.now("y*")), ". This compares two islands. Here, the ideas need many years.")  # fmt: skip
    one_by_one(d, words("With a share of researchers of ", d.now("share"), ", income per person is ", d.now("y"), " this year. The other curve compares islands with as many people as today. It shows income on an island that has had its share for a long time: ", d.now("y*"), ". The share is on the axis, so another share is another place on the same curves. Other numbers move the curves."), [  # fmt: skip
        (["share"], [("plain", "Another place on the same curves", words(why(d, "share", "More people do research, and fewer make goods", "Fewer people do research, and more make goods"), "Both curves stay. ", today, ". ", if_positive(found, other, none)))]),
        (["z"], [("shift", "Shift of the curve of the long run", words(why(d, "z", "Each researcher finds more new ideas", "Each researcher finds fewer new ideas"), "z is not on the axes, so the curve of the long run shifts ", if_positive(_up(d, "z"), "up", "down"), ". The curve of this year stays, because its ideas are already there. ", if_positive(found, late, none)))]),
        (["n"], [
            ("shift", "Shift of the curve of the long run", words(why(d, "n", "The number of people grows faster", "The number of people grows more slowly"), "The curve of the long run shifts ", if_positive(_up(d, "n"), "down", "up"), ". It compares islands with the same number of people. ", if_positive(_up(d, "n"), "Where this number was reached faster, researchers had less time to collect ideas. ", "Where this number was reached more slowly, researchers had more time to collect ideas. "), if_positive(found, if_positive(_up(d, "n"), "But income then grows faster there. ", "But income then grows more slowly there. "), ""), late), ideas),
            ("plain", "The curves stay", words(why(d, "n", "The number of people grows faster", "The number of people grows more slowly"), "But without new ideas, the curve of the long run is at zero for every n."), neither(ideas)),
        ]),
        (["γ"], [("shift", if_positive(ideas, "Both curves change", "The curve of this year changes"), words(why(d, "γ", "Ideas matter more for output", "Ideas matter less for output"), "γ is not on the axes, so ", if_positive(ideas, "both curves change, and the best share moves too. ", "the curve of this year changes. Without new ideas, the curve of the long run stays at zero. "), today, if_positive(ideas, words(", and ", later), ""), "."))]),
    ], words("Together, ", goes("income this year", d.start("y"), d.now("y")), ", and ", later, "."), calc("-", calc("least", d.now("n"), d.start("n")), 1e-9), "The long run needs n above zero.", free=("share",))  # fmt: skip


def rule_steps(d) -> None:
    """The real rate that the bank wants, for every inflation."""
    rate = words(goes("The real rate", d.start("R"), d.now("R"), " percent"), ".")
    moved = differ(d.now("R"), d.start("R"))
    here = words(" At an inflation of ", d.now("π"), " percent, ", goes("the real rate", d.start("R"), d.now("R"), " percent"), ".")
    m = d.now("m")
    lesson = if_positive(
        calc("-", m, 1e-9), moves(d, "π", " This bank answers to more inflation with a higher real rate, so loans become more expensive.", " This bank answers to less inflation with a lower real rate, so loans become cheaper."),
        if_positive(calc("+", m, 1e-9), " This bank keeps the real rate, whatever inflation is.", moves(d, "π", " This rule works the wrong way (m is below zero): with more inflation, loans become cheaper.", " This rule works the wrong way (m is below zero): with less inflation, loans become more expensive.")),
    )  # fmt: skip
    wrong = if_positive(calc("+", m, 1e-9), "", " This rule works the wrong way (m is below zero).")
    answer = if_positive(
        calc("-", m, 1e-9), why(d, "m", "The bank answers more strongly to inflation", "The bank answers less strongly to inflation"),
        words(if_positive(calc("+", m, 1e-9), "The bank does not answer to inflation any more: ", "The bank now lowers the real rate when inflation is higher: "), change(d, "m"), ". "),
    )  # fmt: skip
    one_by_one(d, words("At an inflation of ", d.now("π"), " percent, the rule asks for a real rate of ", d.now("R"), " percent. Inflation is on the axis, so a change of π moves the point along the line. A change of target or r shifts the line, and a change of m turns it."), [  # fmt: skip
        (["π"], [("along", "Movement along the rule", words(why(d, "π", "Inflation is higher", "Inflation is lower"), "π is on the axis, so the rule stays, and the bank moves along its line. ", rate, lesson))]),
        (["m"], [("turn", "Turn of the rule", words(answer, "m is not on the axes. The line turns around the target, where the rule asks for the same rate as before", if_positive(size(m), "", ", and it is flat now"), ".", here))]),
        (["target"], [
            ("shift", "Shift of the rule", words(why(d, "target", "The bank accepts a higher inflation", "The bank wants a lower inflation"), "The whole line shifts to the ", if_positive(_up(d, "target"), "right", "left"), ": at every inflation, the bank wants a ", if_positive(calc("-", d.now("R"), d.start("R")), "higher", "lower"), " real rate than before.", here, wrong), moved),
            ("plain", "The rule stays", words(why(d, "target", "The bank accepts a higher inflation", "The bank wants a lower inflation"), "But this bank does not answer to inflation (m = 0), so its line stays."), neither(moved)),
        ]),
        (["r"], [("shift", "Shift of the rule", words(why(d, "r", "The normal real rate is higher", "The normal real rate is lower"), "The whole line shifts ", if_positive(_up(d, "r"), "up", "down"), ": at every inflation, the bank wants a ", if_positive(_up(d, "r"), "higher", "lower"), " real rate than before.", here))]),
        (["past π"], [("plain", "The rule stays", words(why(d, "past π", "People expect a higher inflation", "People expect a lower inflation"), "The rule is about the real rate, so the line and the point stay. But the bank has to announce another interest rate i to reach the same real rate: ", goes("i", d.start("i"), d.now("i"), " percent"), ".", if_positive(calc("*", d.now("i"), -1), " A real bank stops near zero, so it could not reach this real rate.", "")))]),
    ], words("Together, ", goes("the real rate", d.start("R"), d.now("R"), " percent"), "."), free=("π", "R"))  # fmt: skip


def goods_steps(d) -> None:
    """The real rate of a lender for every inflation of the year."""
    real = goes("the real rate of the lender", _tenth(d.start("R")), _tenth(d.now("R")), " percent")
    back = words(goes("What the lender gets back", _tenth(d.start("units back")), _tenth(d.now("units back")), " units"), ".")
    up = _up(d, "π")
    hoped, came = d.now("expected π"), d.now("π")
    meant = if_positive(differ(hoped, came), words(" Both sides wanted ", d.now("expected R"), " percent. The difference is the surprise in prices."), " This is also the real rate that both sides wanted.")  # fmt: skip
    wins = if_positive(differ(hoped, came), if_positive(calc("-", came, hoped), " Inflation is higher than both expected, so the lender gets less than agreed, and the borrower wins.", " Inflation is lower than both expected, so the lender gets more than agreed, and the borrower loses."), " This is the inflation that both expected, so both sides get what they agreed on.")  # fmt: skip
    agreed = lambda letter: words("So they agree on another rate: ", goes("i", d.start("i"), d.now("i"), " percent"), ". The whole line shifts ", if_positive(_up(d, letter), "up", "down"), ". At an inflation of ", d.now("π"), " percent, ", real, ".")  # noqa: E731  # fmt: skip
    one_by_one(d, words("The rate of the loan is ", d.now("i"), " percent. With an inflation of ", d.now("π"), " percent, the real rate of the lender is about ", _tenth(d.now("R")), " percent. Inflation is on the axis, so it moves the point along the line. Another agreement moves the line."), [  # fmt: skip
        (["expected R"], [("shift", "Shift of the line", words(why(d, "expected R", "Both sides agree on a higher real rate", "Both sides agree on a lower real rate"), agreed("expected R")))]),
        (["expected π"], [("shift", "Shift of the line", words(why(d, "expected π", "Both sides expect a higher inflation", "Both sides expect a lower inflation"), agreed("expected π"), meant))]),
        (["π"], [("along", "Movement along the line", words(why(d, "π", "Inflation in this year is higher", "Inflation in this year is lower"), "Both sides agreed on the rate of the loan before they knew this, so the line stays, and the point moves along it: ", real, ". ", back, if_positive(up, " Compared with before, the lender gets less, and the borrower keeps more.", " Compared with before, the lender gets more, and the borrower keeps less."), wins))]),
    ], words("Together, ", real, "."), free=("π", "R"))  # fmt: skip


def hole_steps(d, rises) -> None:
    """Inflation for every part of output that new coins pay for. `rises` gives it for a part."""
    coins, new = d.start("ΔM"), d.now("ΔM")
    was, now, growth = _tenth(rises(coins, start=True)), _tenth(rises(new)), d.now("output growth")
    could, can = (calc("-", calc("/", 100, f("V")), calc("+", f("ΔM"), 1e-9)) for f in (d.start, d.now))
    result = if_positive(can, if_positive(could, words(goes("Inflation", was, now, " percent"), "."), words("New coins can pay for this again. Inflation is ", now, " percent.")), "New coins cannot pay for so much, however high inflation is. So there is no point on the curve.")  # fmt: skip
    result = words(result, if_positive(both(can, calc("-", now, 500)), " The point is above the picture.", ""))
    none, below = calc("-", 0.005, size(new)), calc("-", -0.005, new)
    part = if_positive(
        none, words("So the government needs no new coins now. ", if_positive(size(growth), if_positive(growth, words("Output grows by ", growth, " percent, and more goods for the same coins make prices fall. "), "Output shrinks, and fewer goods for the same coins make prices rise. "), "Output stands still, so prices stand still too. ")),
        if_positive(
            below, words("The government gets more than it spends now, so it takes coins out: ", _tenth(size(new)), " percent of output. ", if_positive(calc("+", growth, 1e-9), "Fewer coins make prices fall. ", "")),
            if_positive(calc("+", coins, 0.005), words("So ", goes("the part that new coins pay for", _tenth(coins), _tenth(new), " percent of output"), ". "), words("So new coins now pay for ", _tenth(new), " percent of output. ")),
        ),
    )  # fmt: skip

    def along(letter: str, up: str, down: str) -> tuple:
        steep = if_positive(both(can, could, calc("-", new, 1e-9), calc("-", coins, 1e-9)), if_positive(calc("-", new, coins), " The curve becomes steeper to the right: each further percent brings more inflation than the one before.", " The curve is flatter on the left, so each percent less lowers inflation by less."), "")  # fmt: skip
        first = words(why(d, letter, up, down), part, "This part is on the axis, so the curve stays")
        return [letter], [
            ("along", "Movement along the curve", words(first, ", and the point moves along it. ", result, steep), both(can, could)),
            ("plain", if_positive(can, "The curve stays, and the point is back", "The curve stays, and the point is gone"), words(first, ". ", result), neither(both(can, could))),
        ]  # fmt: skip

    turns = "The curve turns around the place where new coins pay for nothing. "
    once = " In the year in which V changes, prices also jump once."

    def part_of_all(who: str, more: str, less: str) -> dict:  # whether prices rise or fall depends on the growth of output too
        return words(who, moves(d, "V", " larger", " smaller"), " part of all coins", if_positive(both(can, could), words(", so inflation is ", moves(d, "V", more, less)), ""), ". ", turns)

    one_by_one(d, words(if_positive(below, words("The government takes coins out, ", _tenth(size(new)), " percent of output"), words("New coins pay for ", _tenth(calc("most", new, 0)), " percent of output")), ", and inflation is ", now, " percent. A change of G, T, or ΔB moves the point along the curve. A change of V or of the growth of output moves the curve."), [  # fmt: skip
        along("G", "The government spends more", "The government spends less"),
        along("T", "Taxes bring in more", "Taxes bring in less"),
        along("ΔB", "The government takes more new loans", "The government takes fewer new loans"),
        (["V"], [("turn", "Turn of the curve", words(
            moves(d, "V", words("Each coin is spent more often in a year: ", change(d, "V"), ". "), words("Each coin is spent less often in a year: ", change(d, "V"), ". ")),
            if_positive(
                none, words("But there are no new coins. ", turns, "The point is at this place, so inflation stays at ", now, " percent."),
                words(if_positive(below, part_of_all("The coins that the government takes out are now a", "lower", "higher"), part_of_all("The same new coins are now a", "higher", "lower")), result),
            ),
            if_positive(can, once, ""),
        ))]),
        (["output growth"], [("shift", "Shift of the curve", words(grows(d, "output growth", "Output"), if_positive(_up(d, "output growth"), "There are more goods for the same coins than without this change. ", "There are fewer goods for the same coins than without this change. "), "The growth of output is not on the axes, so the curve moves ", if_positive(_up(d, "output growth"), "down", "up"), ". ", result))]),
    ], if_positive(can, if_positive(could, words("Together, ", goes("inflation", was, now, " percent"), "."), words("Together, inflation is ", now, " percent now. At the start, new coins could not pay for so much.")), "Together, the government asks for more than new coins can pay."))  # fmt: skip


def room_steps(d, here: object, before: object) -> None:
    """The best output gap that the bank can reach, for every demand shock."""
    gap = words(goes("The best output gap", before, here, " percent"), ".")
    room, old = d.now("room"), d.start("room")
    more = calc("-", room, old)
    side = if_positive(more, "left", "right")

    def shift(letter: str, up: str, down: str) -> tuple:
        first = why(d, letter, up, down)
        text = if_positive(
            calc("-", room, 1e-6),
            words("So the bank can now add ", if_positive(more, "up to ", "only "), room, " percent to output", if_positive(calc("-", old, 1e-6), words(", and not ", old), ""), ". The sloped part of the line shifts to the ", side, ". "),
            if_positive(
                calc("+", room, 1e-6),
                words("Now a rate of zero is the normal rate, so the bank cannot add anything to output. The sloped part of the line shifts to the ", side, ". "),
                words("Even a rate of zero is above the normal rate now, so it takes ", size(room), " percent away from output. The sloped part of the line shifts to the ", side, ". "),
            ),
        )  # fmt: skip
        still = if_positive(size(d.now("b")), "A rate of zero is the normal rate here, so the bank cannot add anything to output, whatever b is. The line stays.", "People do not react to the interest rate (b = 0), so the bank cannot add anything to output. The line stays.")  # fmt: skip
        return [letter], [("shift", "Shift of the line", words(first, text, gap), differ(room, old)), ("plain", "The line stays", words(first, still), neither(differ(room, old)))]  # fmt: skip

    a = d.now("a")
    short = calc("-", -1e-6, here)
    undone = if_positive(
        short, if_positive(calc("-", room, 1e-6), " Here the rate is already zero, so the bank cannot undo all of the shock.", " The rate is already zero, and output is still too low."),
        if_positive(size(a), if_positive(a, " The bank can undo the whole shock with a higher rate.", " The bank can still undo the whole shock."), " There is no shock to undo now."),
    )  # fmt: skip
    one_by_one(d, words(if_positive(size(a), words("After a demand shock of ", a, " percent"), "Without a demand shock"), ", the best output gap that the bank can reach is ", here, " percent. The shock is on the axis, so it moves the point along the line. The other numbers move the line."), [  # fmt: skip
        (["a"], [("along", "Movement along the line", words(why(d, "a", "People want to buy more than before", "People want to buy less than before"), "a is on the axis, so the line stays, and the point moves along it. ", gap, undone))]),
        shift("expected π", "People expect a higher inflation, so a rate of zero is a lower real rate", "People expect a lower inflation, so a rate of zero is a higher real rate"),
        shift("b", "People react more strongly to the interest rate", "People react less strongly to the interest rate"),
        shift("r", "The normal real rate is higher, so the bank can lower its rate further", "The normal real rate is lower, so the bank can lower its rate less"),
    ], words("Together, ", goes("the best output gap", before, here, " percent"), "."), free=("a",))  # fmt: skip


def ways_steps(d) -> None:
    """Spending with a coin that stands still, and with a coin that moves."""
    still = goes("With a coin that stands still, the output gap", d.start("still"), d.now("still"), " percent")
    moving = goes("With a coin that moves, it", d.start("moves"), d.now("moves"), " percent")
    both_ = words(still, ". ", moving, ".")
    one_by_one(d, words("At a real rate of ", d.now("R"), " percent, the output gap is ", d.now("still"), " percent with a coin that stands still, and ", d.now("moves"), " percent with a coin that moves. The rate is on the axis, so it moves both points along their lines. A change of loans turns both lines, and a change of trade only the line of the coin that moves."), [  # fmt: skip
        (["R"], [("along", "Movement along both lines", words(why(d, "R", "The real rate of the island is higher", "The real rate of the island is lower"), "R is on the axis, so both lines stay, and both points move along them. ", both_, if_positive(_up(d, "R"), " A higher rate also makes the coin stronger", " A lower rate also makes the coin weaker"), if_positive(calc("-", d.now("trade"), 1e-9), if_positive(_up(d, "R"), ", so foreign buyers buy less.", ", so foreign buyers buy more."), ", but foreign buyers do not react here (trade = 0). So both lines are the same.")))]),  # fmt: skip
        (["loans"], [("turn", "Turn of both lines", words(why(d, "loans", "Loans react more strongly to the interest rate", "Loans react less strongly to the interest rate"), "Both lines turn around the point where the rate is normal, because loans matter with both coins. They become ", if_positive(_up(d, "loans"), "flatter", "steeper"), ". ", both_))]),  # fmt: skip
        (["trade"], [("turn", "Turn of the line of the coin that moves", words(why(d, "trade", "Foreign buyers react more strongly to the coin", "Foreign buyers react less strongly to the coin"), "Only the line of the coin that moves turns, around the point where the rate is normal. It becomes ", if_positive(_up(d, "trade"), "flatter", "steeper"), ". The other line stays, because its coin does not move. ", goes("With a coin that moves, the output gap", d.start("moves"), d.now("moves"), " percent"), "."))]),  # fmt: skip
    ], both_, free=("R",))  # fmt: skip


def project_steps(d, count) -> None:
    """The price of a loan is on the vertical axis, and the row of projects is the demand for loans."""
    first, last = count(d.start("R")), count(d.now("R"))
    cost = words(why(d, "R", "Loans cost more", "Loans cost less"), "The interest rate is on the axis, so the row of projects stays. ")
    number = words(goes("The number of projects that are worth a loan", first, last), ". ")
    one_by_one(d, words("The projects stand in a row, with the best one first. A loan costs ", d.now("R"), " percent, so ", last, " projects bring more than their loan costs."), [  # fmt: skip
        (["R"], [
            ("along", "Movement along the row of projects", words(cost, "Only the price of a loan moves, and firms move along the row. ", number, if_positive(_up(d, "R"), "The projects with the lowest gain stop first.", if_positive(calc("-", calc("-", last, first), 1.5), "The next projects in the row are worth a loan now.", "The next project in the row is worth a loan now."))), differ(first, last)),
            ("plain", "The row of projects stays, and no firm moves", words(cost, "Only the price of a loan moves. ", number, "No project lies between the old price and the new one, so no firm changes its mind."), neither(differ(first, last))),
        ]),  # fmt: skip
    ])  # fmt: skip


def baskets(x: object) -> dict:
    return words(x, if_positive(differ(x, 1, 5e-4), " baskets", " basket"))


def trade_steps(d, own: str, other: str, deal: object, was_deal: object, nobody: object, low: object, high: object, best: dict) -> None:
    """What one worker of each country can have. `best` holds the ends of the lines with trade."""
    sells = calc("-", d.now("price here"), d.now("price there"))  # positive when the own country sells fish
    up = _up(d, "p")
    fishers, makers = (if_positive(sells, *names) for names in ((own, other), (other, own)))

    def alone(letter: str, who: str, more: str, less: str, good: str, end: str, price: str) -> tuple:
        fish, shoes = best[who]
        return [letter], [("turn", f"Turn of the line of {who}", words(
            why(d, letter, more, less), "Shoes are" if good == "fish" else "Fish is", f" as before, so the black line turns around its end at the axis of {end}. ",
            words("Without trade, a pair now costs ", baskets(d.now(price)), " there, and not ", d.start(price), ". "),
            if_positive(
                deal,
                if_positive(
                    was_deal,
                    words(if_positive(mine(who, good), words("The blue line shifts ", if_positive(_up(d, letter), "outward", "inward"), " and does not turn, because p stays. "), "The blue line stays, because this worker does the other work when there is trade. "), "It", have(fish, shoes)),
                    words("So trade begins: ", makers, " makes shoes, and ", fishers, " fishes. The blue line", have(fish, shoes)),
                ),
                words("At p = ", d.now("p"), ", ", nobody, "."),
            ),
        ))]  # fmt: skip

    def have(fish: object, shoes: object) -> dict:
        return words(" ends at ", baskets(_tenth(fish)), " and at ", _tenth(shoes), if_positive(differ(_tenth(shoes), 1), " pairs.", " pair."))

    def mine(who: str, good: str) -> object:
        """Positive when this good is the one that the worker makes with trade."""
        fishes = sells if who == own else calc("*", sells, -1)
        return fishes if good == "fish" else calc("*", fishes, -1)

    begins = both(deal, neither(was_deal))

    one_by_one(d, words(if_positive(deal, "The black line shows what one worker can have alone, and the blue line what this worker can have with trade. In each picture, a flatter line means that a pair of shoes costs more fish. ", "The black line shows what one worker can have alone. At this price, nobody trades, so there is no blue line. The flatter the black line, the more fish a pair of shoes costs. "), "The steps compare what a worker can have before and after a change."), [  # fmt: skip
        alone("fish", own, f"A worker of {own} catches more fish", f"A worker of {own} catches less fish", "fish", "shoes", "price here"),
        alone("shoes", own, f"A worker of {own} makes more shoes", f"A worker of {own} makes fewer shoes", "shoes", "fish", "price here"),
        alone("foreign fish", other, f"A worker of {other} catches more fish", f"A worker of {other} catches less fish", "fish", "shoes", "price there"),
        alone("foreign shoes", other, f"A worker of {other} makes more shoes", f"A worker of {other} makes fewer shoes", "shoes", "fish", "price there"),
        (["p"], [
            ("turn", "Turn of the lines with trade", words(why(d, "p", "Shoes become more expensive in the world", "Shoes become cheaper in the world"), if_positive(up, "A pair costs more fish now, so the lines with trade become flatter. ", "A pair costs less fish now, so the lines with trade become steeper. "), "Each of them turns around its end at the axis of the good that its workers make. The black lines stay, because a price does not change what a worker can make alone. ", makers, if_positive(up, " gets more fish for each pair that it sells, and ", " gets less fish for each pair that it sells, and "), fishers, if_positive(up, " gives more fish for each pair that it buys.", " gives less fish for each pair that it buys.")), both(deal, was_deal)),
            ("plain", "Trade begins", words(why(d, "p", "Shoes become more expensive in the world", "Shoes become cheaper in the world"), "This price lies between the two prices without trade, ", low, " and ", high, ", so now both countries win from trade. The blue lines show what a worker can have with trade. ", makers, " makes shoes, and ", fishers, " fishes. The black lines stay."), begins),
            ("plain", "Nobody trades at this price", words(why(d, "p", "Shoes become more expensive in the world", "Shoes become cheaper in the world"), "At p = ", d.now("p"), ", ", nobody, ". So nobody has more than alone."), neither(deal)),
        ]),
    ], if_positive(deal, "Compare the blue lines with the black ones to see how much more each worker can have than alone.", "At this price, nobody trades, so each worker can have only what is on the black line."))  # fmt: skip


def limit_steps(d, own: str, other: str, deal: object, was_deal: object, nobody: object, low: object, high: object) -> None:
    """How much each country wins, for every world price between their own prices."""
    here, there = (f"100 × (max({k} / p, p / {k}) − 1)" for k in ("price here", "price there"))
    share = words(goes(f"The largest gain of {own}", _tenth(d.start(here)), _tenth(d.now(here)), " percent"), ", and ", goes(f"the largest gain of {other}", _tenth(d.start(there)), _tenth(d.now(there)), " percent"), ".")  # fmt: skip
    can = words(f"A worker of {own} can now have up to ", _tenth(d.now(here)), f" percent more than alone, and a worker of {other} up to ", _tenth(d.now(there)), " percent more.")  # fmt: skip
    told = why(d, "p", "Shoes become more expensive in the world", "Shoes become cheaper in the world")

    gap = lambda f: calc("-", f("price here"), f("price there"))  # noqa: E731
    same = calc("-", calc("*", gap(d.start), gap(d.now)), 1e-9)  # positive when each country sells the same good as before

    def curves(letter: str, who: str, more: str, less: str, price: str) -> tuple:
        rest = other if who == own else own
        what = if_positive(
            same, words(f"At this price, the gain of {who} is zero, so its curve moves. The curve of {rest} only gets a new end. "),
            if_positive(differ(low, high), if_positive(differ(d.start("price here"), d.start("price there")), "Each country now sells the other good, so both curves are new. ", "Before, a pair cost the same in both countries, so there were no curves. "), "Both curves are gone. "),
        )  # fmt: skip
        return [letter], [("shift", if_positive(same, f"The curve of {who} moves", if_positive(differ(low, high), "Both curves are new", "The curves are gone")), words(why(d, letter, more, less), "Without trade, a pair now costs ", baskets(d.now(price)), f" in {who}, and not ", d.start(price), ". ", what, if_positive(differ(low, high), words("Both win when p is between ", low, " and ", high, if_positive(deal, ", and here it is.", ", and here it is not.")), words("At p = ", d.now("p"), ", ", nobody, "."))))]  # fmt: skip

    one_by_one(d, words("Both countries win when the world price lies between ", low, " and ", high, " baskets, their own prices without trade. The world price is on the axis, so it moves both points along their curves. What workers can make moves the curves.", if_positive(deal, "", words(" At p = ", d.now("p"), ", nobody trades, so there are no points yet."))), [  # fmt: skip
        (["p"], [
            ("along", "Movement along both curves", words(told, "p is on the axis, so both curves stay, and both points move along them. ", share, " The farther the world price is from the own price of a country, the more this country wins."), both(deal, was_deal)),
            ("plain", "Trade begins", words(told, "p is on the axis, so both curves stay. Before, nobody traded. Now p lies between the two limits, so trade begins. ", can), both(deal, neither(was_deal))),
            ("plain", "Nobody trades at this price", words(told, "p is on the axis, so both curves stay. But the curves are only there between ", low, " and ", high, ". At p = ", d.now("p"), ", ", nobody, ". Both gains are zero."), neither(deal)),
        ]),
        curves("fish", own, f"A worker of {own} catches more fish", f"A worker of {own} catches less fish", "price here"),
        curves("shoes", own, f"A worker of {own} makes more shoes", f"A worker of {own} makes fewer shoes", "price here"),
        curves("foreign fish", other, f"A worker of {other} catches more fish", f"A worker of {other} catches less fish", "price there"),
        curves("foreign shoes", other, f"A worker of {other} makes more shoes", f"A worker of {other} makes fewer shoes", "price there"),
    ], if_positive(deal, can, words("At p = ", d.now("p"), ", ", nobody, ".")), free=("p",))  # fmt: skip
