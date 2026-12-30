"""The steps of the graphs over the years: what a change does at once, and what is left of it later.

A path has no crossing lines, so the words are other ones. A change has a LEVEL EFFECT when the path is higher or lower
later but grows as fast as before, and a GROWTH EFFECT when the path has another slope for ever. Some changes have no
effect in the long run at all. The class of each change comes from the equations and not from the last year of the picture:

  saving       s, A, d: level effect. k: none, because the resting point does not depend on the tools of today
  ideas        share, z: level effect. n: growth effect, because in the long run ideas grow as fast as the people
  growth       the two rates: growth effect. The income of the start: level effect
  money        growth of money and of output: growth effect on prices. V: level effect
  jobs         s, f: another rest. u: the same rest
  debt         another rest when g is above i, and no rest when it is not
  inflation    a gap or a shock of one year leaves a higher inflation behind, because people remember it
  cycle        a gap passes and the trend stays. Another growth of the trend is a growth effect
"""

from __future__ import annotations

from pymacro101._live import calc, if_positive, words
from pymacro101._steps import (
    Steps,
    both,
    change,
    differ,
    goes,
    grows,
    instead,
    moves,
    neither,
    one_or_more,
    points,
    size,
)
from pymacro101.models.curvesteps import why

LEVEL, GROWTH, NONE = "Level effect", "Growth effect", "No effect in the long run"


def _tenth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 10)), 10)


def over_the_years(d, begin: object, rounds: list[tuple], last: int, first: int = 0, line: str | None = None, able: object = 1, why_not: str = "", free: tuple = ()) -> None:  # fmt: skip
    """A round is (letter, reason, what happens at once, name of the lesson, lesson). `line` is the path with the arrows."""
    s = Steps(d, free)
    s.start("Start", begin)
    rounds = [r for r in rounds if r[0] in d.now_numbers]

    def arrow(year: int) -> None:
        if line is not None:
            with s.drawn():
                s.arrow([year, year], [d.start(line, year=year), d.now(line, year=year)], "shift", width=3)

    for letter, reason, once, name, lesson in rounds:
        s.round([letter])
        arrow(first)
        s.step("plain", "At once", words(reason, once), again="Now the next change.")
        arrow(last)
        s.step("end", name, lesson)
    if len(rounds) > 1:
        s.round([], whole=True)
        s.step("end", "All changes together", "The dashed line shows the path without the changes.", one_or_more(d, [r[0] for r in rounds], -1, 1))
    s.finish(able, why_not)


def saving_path_steps(d, rest: object, old_rest: object, years: int) -> None:
    y0 = goes("In year 0, income per person", d.start("y"), d.now("y"))
    late = instead(f"After {years} years, income per person", d.start("y", year=years), d.now("y", year=years))
    higher = if_positive(calc("-", rest, old_rest), "higher", "lower")
    there = words("The tools of today are already there, so ", goes("income in year 0", d.start("y"), d.now("y")), ".")
    climbs = calc("-", d.now("s y"), d.now("d k"))  # what happens after the first year
    next_ = if_positive(size(calc("*", climbs, 1)), if_positive(climbs, " New tools are more than worn tools now, so tools and income grow year by year. Income grows by less each year.", " New tools are fewer than worn tools now, so tools and income fall year by year, by less each year."), "")  # fmt: skip
    level = words(late, ". This is a level effect. Income comes to rest at a ", higher, " level, ", rest, " and not ", old_rest, ". In the long run it grows as fast as before, and in this model that is not at all.")  # fmt: skip
    over_the_years(d, words("Income per person is ", d.now("y"), " in year 0. ", if_positive(differ(rest, d.now("y"), 5e-4), words("It comes closer and closer to its rest, ", rest, "."), "It is at rest, so the path is flat.")), [
        ("k", why(d, "k", "Each person suddenly has more tools", "Each person suddenly has fewer tools, for example after a storm"), words(y0, "."), NONE, words(late, ". ", if_positive(differ(old_rest, d.start("y"), 5e-4), "Both paths come closer to the same rest, ", "The new path comes back to the old rest, "), rest, ". The rest depends on A, s, and d, and not on the tools of today.")),
        ("A", why(d, "A", "People produce more with the same tools", "People produce less with the same tools"), words(y0, ".", next_), LEVEL, level),
        ("s", why(d, "s", "People save a larger part of their income", "People save a smaller part of their income"), words(there, next_), LEVEL, level),
        ("d", why(d, "d", "Tools wear out faster", "Tools wear out more slowly"), words(there, next_), LEVEL, level),
    ], years, line="y")  # fmt: skip


def ideas_path_steps(d, years: int) -> None:
    y0 = goes("In year 0, income per person", d.start("y"), d.now("y"))
    late = instead(f"After {years} years, income per person", d.start("y", year=years), d.now("y", year=years))
    found, had = calc("-", d.now("z"), 1e-9), calc("-", d.start("z"), 1e-9)  # without new ideas, nothing grows
    apart = calc("-", d.now("y", year=years), d.start("y", year=years))
    people = calc("-", d.now("n"), 1e-9)  # growth stays steady only when the number of researchers grows
    level = words("This is a level effect. The path ends ", if_positive(apart, "higher", "lower"), if_positive(people, ", but in the long run income grows as fast as before, because ideas then grow as fast as the number of people.", ", but in the long run growth fades to zero as before, because the number of researchers does not grow."))
    name = if_positive(both(found, had), LEVEL, if_positive(calc("most", found, had), GROWTH, LEVEL))
    lesson = if_positive(both(found, had), level, if_positive(found, if_positive(people, "This is a growth effect. Now there are new ideas every year, so income grows.", "Now there are new ideas every year, so income grows. But the number of researchers does not grow, so growth fades."), if_positive(had, "This is a growth effect. Nobody finds new ideas, so income does not grow any more.", "Researchers find nothing here (z = 0), so income does not grow, before and after.")))  # fmt: skip
    there = words("The ideas of today are already there, so ", goes("income in year 0", d.start("y"), d.now("y")), ".")
    over_the_years(d, words("Income per person is ", d.now("y"), " in year 0. ", if_positive(found, "New ideas make it grow, because everybody can use each idea at the same time.", "Researchers find no new ideas (z = 0), so it does not grow.")), [
        ("share", why(d, "share", "More people do research, and fewer make goods", "Fewer people do research, and more make goods"), words(y0, if_positive(differ(d.start("y"), d.now("y"), 1e-3), words(", because ", moves(d, "share", "fewer", "more"), " people make goods."), ".")), name, words(late, ". ", lesson)),
        ("z", why(d, "z", "Each researcher finds more new ideas", "Each researcher finds fewer new ideas"), there, name, words(late, ". ", lesson)),
        ("n", why(d, "n", "The number of people grows faster", "The number of people grows more slowly"), words("The people and the ideas of today are the same, so ", goes("income in year 0", d.start("y"), d.now("y")), "."), if_positive(found, if_positive(calc("-", calc("most", d.now("n"), d.start("n")), 1e-9), GROWTH, LEVEL), NONE), words(late, ". ", if_positive(found, if_positive(calc("-", 1e-9, calc("most", d.now("n"), d.start("n"))), words("There are ", moves(d, "n", "more", "fewer"), " researchers in every later year. But their number does not grow, so in the long run growth fades to zero as before."), words("This is a growth effect. There are ", moves(d, "n", "more", "fewer"), " researchers in every later year, so income also grows ", moves(d, "n", "faster", "more slowly"), " in the long run.", if_positive(people, "", " Growth now fades to zero."))), "Researchers find nothing here (z = 0), so more or fewer of them change nothing."))),
    ], years, line="y", able=calc("-", calc("least", d.now("share"), d.start("share")), 1e-9), why_not="The steps need some researchers, so share has to be above zero at the start and after the change.")  # fmt: skip


def growth_steps(d, names: tuple[str, str], years: int) -> None:
    def rate(letter: str, y: str, who: str) -> tuple:
        late = instead(f"after {years} years, the income of {who}", d.start(y, year=years), d.now(y, year=years))
        return (letter, grows(d, letter, capital_of(who)), "Income in year 0 is the same as before.", GROWTH,
                words("But ", late, ". This is a growth effect. The path has another slope, so the two paths move apart. Over many years, even a small difference in growth becomes a large difference in income."))  # fmt: skip

    one, two = names
    change = calc("*", calc("-", calc("/", d.now("y2"), d.start("y2")), 1), 100)
    over_the_years(d, words(f"{capital_of(one)} grows by ", d.now("first"), f" percent a year, and {two} by ", d.now("second"), f" percent. After {years} years, {two} has ", if_positive(differ(d.now("gap", year=years), 1, 5e-4), words(d.now("gap", year=years), f" times the income of {one}."), f"the same income as {one}.")), [
        rate("first", "y1", one), rate("second", "y2", two),
        ("y2", why(d, "y2", f"{capital_of(two)} starts with a higher income", f"{capital_of(two)} starts with a lower income"), words("In year 0, its income is ", _tenth(size(change)), " percent ", if_positive(change, "higher", "lower"), " than before."), LEVEL,
         words(f"After {years} years, its income is also ", _tenth(size(change)), " percent ", if_positive(change, "higher", "lower"), ". This is a level effect. The growth is the same as before, so the distance in percent stays the same.")),
    ], years)  # fmt: skip


def capital_of(name: str) -> str:
    return name[0].upper() + name[1:]


def money_steps(d, rate: object, years: int) -> None:
    def pi(start: object = ()) -> dict:
        return calc("*", calc("-", calc("/", d.now("P", year=1, start=start), d.now("P", year=0, start=start)), 1), 100)

    speed = goes("the growth of prices", _tenth(pi(True)), _tenth(rate), " percent a year")
    today = goes("the price of one unit today", d.start("P"), d.now("P"))
    late = instead(f"After {years} years, the price of one unit", d.start("P", year=years), d.now("P", year=years))
    for_ever = words(late, ". This is a growth effect on prices: ", speed, ", and it stays there as long as money and output grow like this.")  # fmt: skip
    over_the_years(d, words("Money grows by ", d.now("money growth"), " percent a year, and output by ", d.now("output growth"), " percent. ", if_positive(calc("-", 0.05, size(rate)), "Money and output change equally fast, so prices stand still.", if_positive(rate, words("Every year, there are more coins for each unit of goods, so prices grow by ", _tenth(rate), " percent a year."), words("Every year, there are fewer coins for each unit of goods, so prices fall by ", _tenth(size(rate)), " percent a year.")))), [
        ("V", why(d, "V", "Each coin is spent more often in a year", "Each coin is spent less often in a year"), words("People spend ", moves(d, "V", "more", "fewer"), " coins in a year, but the island makes the same goods. So ", today, "."), LEVEL, words(late, ". This is a level effect. Prices changed once, and after that ", speed, ".")),
        ("money growth", grows(d, "money growth", "Money"), words("Money and output of today are the same, so ", today, "."), GROWTH, for_ever),
        ("output growth", grows(d, "output growth", "Output"), words("Money and output of today are the same, so ", today, "."), GROWTH, words(for_ever, moves(d, "output growth", " More goods for the same money mean lower prices than without this change.", " Fewer goods for the same money mean higher prices than without this change."))),
    ], years)  # fmt: skip


def jobs_path_steps(d, rest: object, old_rest: object, months: int) -> None:
    now0 = goes("In month 0, the unemployment rate", _tenth(d.start("u")), _tenth(d.now("u")), " percent")
    late = instead(f"After {months} months, the unemployment rate", _tenth(d.start("u", year=months)), _tenth(d.now("u", year=months)), " percent")  # fmt: skip
    there = words("Jobs are lost and found during the month, so ", goes("the unemployment rate in month 0", _tenth(d.start("u")), _tenth(d.now("u")), " percent"), ".")  # fmt: skip
    new = words(late, ". It comes closer and closer to another rest: ", goes("the unemployment rate at rest", _tenth(old_rest), _tenth(rest), " percent"), ".")  # fmt: skip
    ok = calc("-", 0.95, calc("+", d.now("s"), d.now("f")))
    over_the_years(d, words("The unemployment rate is ", _tenth(d.now("u")), " percent in month 0", if_positive(differ(rest, d.now("u"), 0.05), words(", and it comes closer and closer to its rest, ", _tenth(rest), " percent."), ". It is at rest, so the path is flat.")), [
        ("u", moves(d, "u", "More people are unemployed at once. ", "Fewer people are unemployed at the start. "), words(now0, "."), "The same rest", words(late, ". ", if_positive(differ(old_rest, d.start("u"), 0.05), "Both paths come closer to the same rest, ", "The new path comes back to the old rest, "), _tenth(rest), " percent. The rest depends on s and f, and not on the unemployment of today.")),
        ("s", why(d, "s", "More workers lose their job each month", "Fewer workers lose their job each month"), there, "A new rest", new),
        ("f", why(d, "f", "The unemployed find a job more often", "The unemployed find a job less often"), there, "A new rest", new),
    ], months, line="u", able=both(ok, calc("-", d.now("s"), 1e-6)), why_not="The steps need s and f together below 0.95.")  # fmt: skip


def debt_path_steps(d, years: int) -> None:
    def percent(x: object) -> dict:
        return _tenth(calc("*", x, 100))

    late = instead(f"After {years} years, the debt", percent(d.start("debt", year=years)), percent(d.now("debt", year=years)), " percent of output")  # fmt: skip
    there = words("The debt of today is already there, so ", goes("it", percent(d.start("debt")), percent(d.now("debt")), " percent of output in year 0"), ".")  # fmt: skip
    gap, step = calc("-", d.now("g"), d.now("i")), d.now("Δdebt")
    rest = calc("/", d.now("deficit"), if_positive(calc("-", size(gap), 1e-6), gap, 1))
    owes = calc("-", d.now("debt"), 1e-9)
    ends_below = if_positive(calc("*", d.now("debt", year=years), -1), " A debt below zero means that the government has savings.", "")
    future = if_positive(
        calc("-", gap, 1e-6),
        if_positive(calc("-", 1e-6, size(calc("-", rest, d.now("debt")))), words("Output grows faster than the interest rate (g is above i). The debt is at rest: it stays at ", percent(rest), " percent of output."),
        words("Output grows faster than the interest rate (g is above i), so the debt comes closer to a rest, ", if_positive(calc("+", rest, 1e-9), words(percent(rest), " percent of output."), "and the government ends with savings."))),
        if_positive(
            calc("-", 1e-6, size(gap)), if_positive(size(d.now("deficit")), words("Interest and growth cancel out (g = i), so the ", if_positive(d.now("deficit"), "deficit adds the same part of output to the debt every year.", "surplus takes the same part of output away from the debt every year.")), "Interest and growth cancel out (g = i), and the deficit is zero. So the debt stays as it is."),
            if_positive(
                calc("-", step, 1e-7), "The interest rate is above the growth of output (i is above g), and the debt already grows. So it does not come to rest, and it grows faster and faster.",
                if_positive(calc("-", calc("*", step, -1), 1e-7), if_positive(owes, words("The interest rate is above the growth of output (i is above g). But the surplus of the government and the growth of output together do more than the interest, so the debt falls faster and faster as a part of output.", ends_below), if_positive(calc("-", calc("*", d.now("debt"), -1), 1e-9), "The interest rate is above the growth of output (i is above g). So the interest on the savings of the government is larger than what growth takes away, and its savings grow faster and faster as a part of output.", "The government takes in more than it spends, and its savings bring interest. So its savings grow faster and faster.")), "The interest rate is above the growth of output (i is above g). Only at this debt does nothing change, and a little more debt would grow for ever."),
            ),
        ),
    )  # fmt: skip
    lesson = words(late, ". ", future)
    balanced = words("Without counting interest, the government now spends just as much as it takes in: ", change(d, "deficit"), ". ")
    over_the_years(d, words("The debt is ", percent(d.now("debt")), " percent of output in year 0. Here the interest rate stays the same, however large the debt is. ", future), [
        ("debt", why(d, "debt", "The government starts with more debt", "The government starts with less debt"), words(goes("In year 0, the debt", percent(d.start("debt")), percent(d.now("debt")), " percent of output"), "."), "The years after", lesson),
        ("deficit", if_positive(calc("-", 1e-9, size(d.now("deficit"))), moves(d, "deficit", balanced, balanced), if_positive(d.now("deficit"), why(d, "deficit", "The government borrows more, without counting interest", "The government borrows less, without counting interest"), moves(d, "deficit", words("The surplus of the government is smaller, without counting interest: ", change(d, "deficit"), ". "), words("The government takes in more than it spends, without counting interest: ", change(d, "deficit"), ". ")))), there, "The years after", lesson),
        ("i", why(d, "i", "The interest rate on the debt is higher", "The interest rate on the debt is lower"), there, "The years after", lesson),
        ("g", why(d, "g", "Output grows faster, so in later years the same debt is a smaller part of it", "Output grows more slowly, so in later years the same debt is a larger part of it"), there, "The years after", lesson),
    ], years, line=None)  # fmt: skip


def inflation_path_steps(d, years: int) -> None:
    one = instead("In year 1, inflation", d.start("π", year=1), d.now("π", year=1), " percent")
    late = instead(f"In year {years}, inflation", d.start("π", year=years), d.now("π", year=years), " percent")
    stays = differ(d.start("π", year=years), d.now("π", year=years))
    x, v = d.now("x"), d.now("v")
    deaf = "Prices do not answer to the gap (v = 0), so it changes nothing."
    open_ = calc("-", calc("+", d.now("years of x"), 0.5), years) if "years of x" in d.now_numbers else -1
    shock = d.now("e") if "e" in d.now_numbers else 0
    climbs = both(both(size(x), size(v)), calc("-", d.now("years of x"), 1.5) if "years of x" in d.now_numbers else -1)  # the gap still moves inflation
    passed = words(late, ". ", if_positive(neither(size(v)), deaf, if_positive(neither(size(x)), if_positive(size(shock), "There is no gap now. Only the shock of year 1 changes inflation.", "There is no gap now, so inflation stays where it was last year."), if_positive(open_, words(f"The gap is still there in year {years}, so inflation still changes every year."), if_positive(stays, "The gap is closed again, but people remember the inflation of the last year, and firms raise their prices as fast. So inflation does not come back by itself.", "Nothing is left of the change.")))))  # fmt: skip
    over_the_years(d, words("Last year, inflation was ", d.now("past π"), " percent. People expect the inflation of the last year, so without a gap and without a shock, it stays there."), [
        ("past π", why(d, "past π", "People remember a higher inflation", "People remember a lower inflation"), words(one, "."), "Inflation remembers", words(late, ". The whole path shifts, because each year starts from the inflation of the year before.")),
        ("v", why(d, "v", "Prices answer more strongly to the output gap", "Prices answer less strongly to the output gap"), words(one, "."), "The years after", words(late, ". ", if_positive(size(x), "The answer to a gap counts only in the years with a gap, but its effect stays.", "There is no gap here, so nothing changes."))),
        ("x", why(d, "x", "Firms have more buyers than before", "Firms have fewer buyers than before"), words(one, "."), if_positive(both(size(x), size(v)), if_positive(open_, "The gap is still there", "The gap goes, and inflation stays"), if_positive(size(v), "Without a gap, inflation stays", "The years after")), passed),
        ("years of x", if_positive(size(x), why(d, "years of x", "The gap lasts longer", "The gap is shorter"), words("Now ", change(d, "years of x"), ". ")), words(one, ". The first year is the same."), if_positive(size(x), "Every year with a gap counts", "There is no gap"), words(late, ". ", if_positive(size(x), if_positive(size(v), if_positive(x, "Each year with a positive gap takes inflation up once more.", "Each year with a negative gap takes inflation down once more."), deaf), "The output gap is zero, so it does not matter how long it lasts."))),
        ("e", why(d, "e", "Firms face higher costs in year 1, for example for fuel", "Firms face lower costs in year 1, for example for fuel"), words(one, "."), if_positive(size(shock), if_positive(climbs, "The shock goes, and what it added stays", "The shock goes, and inflation stays"), "Without a shock"), words(late, ". ", if_positive(neither(size(shock)), if_positive(both(size(x), size(v)), "There is no shock now. Only the gap changes inflation.", "There is no shock now, so inflation stays where it was last year."), if_positive(stays, if_positive(climbs, words("The shock is only in year 1, but people remember it. So from year 1 on, inflation is ", points(shock), if_positive(shock, " higher", " lower"), " in every year than without the shock."), "The shock is only in year 1, but people remember its inflation, and firms raise their prices as fast in the next years."), "Nothing is left of the shock.")))),
    ], years, first=1, line="π")  # fmt: skip


def cycle_path_steps(d, years: int) -> None:
    first = d.number("potential Y")
    whole = lambda x: calc("round", x) if first >= 200 else _tenth(x) if first >= 20 else x  # noqa: E731  # as in the picture

    def output(year: int) -> dict:  # the numbers are rounded after they are compared
        old, new = d.start("Y", year=year), d.now("Y", year=year)
        seen = calc("-", size(calc("-", new, old)), calc("*", size(old), 5e-3))
        return words(f"In year {year}, output is ", whole(new), if_positive(seen, words(", and not ", whole(old)), if_positive(differ(new, old, 1e-9), ", almost as before", ", as before")))

    y1 = output(1)
    u1 = instead("the unemployment rate", d.start("u", year=1), d.now("u", year=1), " percent")
    least_u = calc("least", d.now("u", year=1), d.start("u", year=1))
    least_u = calc("least", least_u, d.now("u", year=1, start=["u*"]))  # after the step of the gap, and before the one of u*
    late = output(years)
    over_the_years(d, words("Output has a trend that grows by ", d.now("g"), " percent a year. In year 1, the output gap is ", d.now("x", year=1), " percent, so output is ", if_positive(d.now("x", year=1), "above", if_positive(calc("*", d.now("x", year=1), -1), "below", "on")), " its trend."), [
        ("x", why(d, "x", "Output is higher compared with its trend", "Output is lower compared with its trend"), words(y1, ", and ", u1, ". The trend stays."), NONE, words(late, ". ", if_positive(calc("-", 1e-6, size(d.now("x", year=years))), "The gap is closed, and output is back on its trend. In this model, a good or a bad year leaves nothing behind.", "The gap is not closed yet."))),
        ("years of x", if_positive(size(d.now("x")), why(d, "years of x", "The gap lasts longer", "The gap is shorter"), words("Now ", change(d, "years of x"), ". ")), words(y1, ". The first year is the same."), "The years after", if_positive(size(d.now("x")), words("Output is ", size(d.now("x")), " percent ", if_positive(d.now("x"), "above", "below"), " its trend in ", if_positive(calc("-", d.now("years of x"), 1.5), words("the years 1 to ", d.now("years of x")), "year 1 only"), ", and unemployment is ", if_positive(d.now("x"), "lower", "higher"), " then. After that, output is back on its trend. The trend itself stays."), "The gap is zero, so it does not matter how long it lasts.")),
        ("g", grows(d, "g", "The trend"), words(y1, ". The output gap stays, so ", u1, "."), GROWTH, words(late, ". This is a growth effect: the trend has another slope, so the two paths move apart.")),
        ("u*", why(d, "u*", "The natural rate of unemployment is higher", "The natural rate of unemployment is lower"), words(instead("In year 1, the unemployment rate", d.start("u", year=1), d.now("u", year=1), " percent"), ". Output stays. This model keeps the trend. On a real island, fewer people at work would also mean a lower trend."), "The natural rate", "The path of unemployment shifts in every year. Unemployment comes back to this rate when the gap is closed."),
    ], years, able=calc("+", least_u, 1e-9), why_not="With these numbers, or on the way to them, the rule of this model gives an unemployment rate below zero, and this is not possible.")  # fmt: skip

