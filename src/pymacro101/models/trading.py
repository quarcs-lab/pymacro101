"""Why countries trade: two countries, fish and shoes, and the people who win or lose when the ships come."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, INK, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import goes, minus, tenth
from pymacro101._words import typed
from pymacro101.models._make import fast
from pymacro101.models.curvesteps import limit_steps, trade_steps
from pymacro101.models.island import bars
from pymacro101.models.prices import _ask
from pymacro101.models.realtrade import RealTrade, real_trade, trade_world

TINY = 1e-6
MAKERS = 5  # half of the ten people in the graph of winners and losers make shoes before the ships come


def _many(x: object, one: str, more: str) -> dict:
    """1 basket, 3 baskets"""
    return words(x, if_positive(calc("-", TINY, calc("size", calc("-", x, 1))), f" {one}", f" {more}"))


def fish_of(x: object) -> dict:
    return _many(x, "basket", "baskets")


def shoes_of(x: object) -> dict:
    return _many(x, "pair", "pairs")


class Trade(Model):
    """Two countries and two goods. Each worker can catch fish or make shoes."""

    keywords = ("p", "fish", "shoes", "foreign fish", "foreign shoes", "n", "m")
    arguments = {"foreign fish": "foreign_fish", "foreign shoes": "foreign_shoes"}
    positive = ("p", "fish", "shoes", "foreign fish", "foreign shoes")
    whole = ("n", "m")
    limits = {"n": (0, None, "It is a number of workers."), "m": (0, None, "It is a number of workers.")}
    example = "price here = fish / shoes"
    meaning = {
        "p": "world price: baskets of fish for one pair of shoes",
        "fish": "baskets that a worker of Islandia catches in a week",
        "shoes": "pairs that a worker of Islandia makes in a week",
        "foreign fish": "baskets that a worker of Mainland catches in a week",
        "foreign shoes": "pairs that a worker of Mainland makes in a week",
        "n": "workers of Islandia who go from shoes to fish",
        "m": "workers of Mainland who go from fish to shoes",
        "price here": "price of a pair in Islandia without trade, in baskets",
        "price there": "price of a pair in Mainland without trade, in baskets",
        "extra fish": "extra baskets of fish in the world",
        "extra shoes": "extra pairs of shoes in the world",
    }
    rows = [
        "price here = fish / shoes",
        "price there = foreign fish / foreign shoes",
        "extra fish = fish × n − foreign fish × m",
        "extra shoes = foreign shoes × m − shoes × n",
    ]
    axes = (("fish", "price here"), ("n", "extra fish"))
    reach = {
        "p": (0.5, 6.0),
        "fish": (0.5, 12.0),
        "shoes": (0.5, 6.0),
        "foreign fish": (1.0, 32.0),
        "foreign shoes": (1.0, 16.0),
        "n": (0.0, 12.0),
        "m": (0.0, 5.0),
    }
    graphs = {"prices": "_draw_prices", "limits": "_draw_limits", "workers": "_draw_workers", "winners": "_draw_winners", "world": "_draw_world"}  # fmt: skip
    speak = "level"
    other = "Mainland"
    letters = ("p", "fish", "shoes", "foreign fish", "foreign shoes")

    def _draw_world(self, country: str = "Japan") -> Graph:
        """Exports and imports of real countries."""
        return trade_world(country)

    def _deal(self, d: Drawing, start: object = ()) -> tuple[dict, dict, dict]:
        """The two limits of the price, and a number that is positive when both countries win from trade."""
        here, there, p = (d.now(i, start=start) for i in ("price here", "price there", "p"))
        low, high = calc("least", here, there), calc("most", here, there)
        return low, high, calc("-", calc("least", calc("-", p, low), calc("-", high, p)), TINY)

    def _nobody(self, d: Drawing, low: dict, high: dict) -> dict:
        """Why the two countries do not trade at this price."""
        p, here = d.now("p"), calc("-", d.now("price here"), d.now("price there"))
        cheap = if_positive(here, self.other, self.place)  # shoes cost less there before trade
        dear = if_positive(here, self.place, self.other)
        return if_positive(
            calc("-", calc("size", here), TINY),
            if_positive(
                calc("-", calc("-", p, high), TINY),
                "nobody wants to fish, so the two countries do not trade",
                if_positive(
                    calc("-", calc("-", low, p), TINY),
                    "nobody wants to make shoes, so the two countries do not trade",
                    if_positive(
                        calc("-", p, calc("/", calc("+", low, high), 2)),
                        words("the world price is just what a pair costs in ", dear, " without trade, so ", dear, " wins nothing and has no reason to trade, but also none against it, and ", cheap, " would win the most"),
                        words("the world price is just what a pair costs in ", cheap, " without trade, so ", cheap, " wins nothing and has no reason to trade, but also none against it, and ", dear, " would win the most"),
                    ),
                ),
            ),
            "a pair of shoes costs the same in both countries, so trade brings nothing",
        )  # fmt: skip

    def _draw_prices(self) -> Graph:
        """What one worker of each country can have, alone and with trade."""
        self._need("prices", "price here", "price there")
        d = Drawing(self)
        d.shift = [i for i in self.letters if i in d.now_numbers]
        p = d.now("p")
        low, high, deal = self._deal(d)
        for panel, fish, shoes, name, wide0, tall0 in (("", "fish", "shoes", self.place, 6, 2.4), ("2", "foreign fish", "foreign shoes", self.other, 36, 12)):  # fmt: skip
            own_f, own_s = d.now(fish), d.now(shoes)
            best_f = if_positive(deal, calc("most", own_f, calc("*", p, own_s)), own_f)
            best_s = if_positive(deal, calc("most", own_s, calc("/", own_f, p)), own_s)
            alone, win = ([calc("*", x, 0.5) for x in pair] for pair in ((own_f, own_s), (best_f, best_s)))
            wide, tall = level(wide0, calc("*", best_f, 1.1)), level(tall0, calc("*", best_s, 1.15))
            hover = "fish: %{x:.3~g} baskets<br>shoes: %{y:.3~g} pairs"
            traded = if_positive(deal, True, False)
            was_f, was_s, was_p, was_deal = d.start(fish), d.start(shoes), d.start("p"), self._deal(d, True)[2]
            was_best = [if_positive(was_deal, calc("most", was_f, calc("*", was_p, was_s)), was_f), if_positive(was_deal, calc("most", was_s, calc("/", was_f, was_p)), was_s)]  # fmt: skip
            d.old([was_best[0], 0], [0, was_best[1]], ([best_f, 0], [0, best_s]), BLUE, f"{name} with trade<br>{hover}", panel, visible=if_positive(was_deal, True, False))  # fmt: skip
            d.old([was_f, 0], [0, was_s], ([own_f, 0], [0, own_s]), INK, f"{name} alone<br>{hover}", panel)
            d.line([own_f, 0], [0, own_s], INK, f"{name} alone<br>{hover}", panel)
            d.line([best_f, 0], [0, best_s], BLUE, f"{name} with trade<br>{hover}", panel, visible=traded)
            d.arrow([alone[0], win[0]], [alone[1], win[1]], SHIFT, 1, panel)
            d.dot(*alone, color=INK, panel=panel, hover=words("half of each good, alone<br>", fish_of(alone[0]), "<br>", shoes_of(alone[1])))  # fmt: skip
            d.dot(*win, color=BLUE, panel=panel, hover=words("half of each good, with trade<br>", fish_of(win[0]), "<br>", shoes_of(win[1])), visible=traded)  # fmt: skip
            d.note(0, tall, f"<b>One worker of {name}</b>", INK, panel, xanchor="left", yanchor="bottom", yshift=4)
            d.note(own_f, 0, "alone", INK, panel, xanchor="right", yanchor="bottom", xshift=-10, yshift=4)
            # the name of the blue line stands at the end that moved
            end = if_positive(deal, "with trade", "")
            longer = calc("-", calc("/", best_f, own_f), calc("/", best_s, own_s))
            d.note(if_positive(longer, best_f, 0), if_positive(longer, 0, best_s), end, BLUE, panel, xanchor=if_positive(longer, "right", "left"), yanchor="bottom", xshift=if_positive(longer, 12, 10), yshift=if_positive(longer, 22, 0))  # fmt: skip
            d.layout["xaxis" + panel] = axis("Fish (baskets)", range=[0, wide]) | ({"anchor": "y2"} if panel else {})
            d.layout["yaxis" + panel] = axis("Shoes (pairs)", range=[0, tall]) | ({"anchor": "x2"} if panel else {})
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 24, "t": 30}
        if self._as_taught():
            best = {}
            for who, fish, shoes in ((self.place, "fish", "shoes"), (self.other, "foreign fish", "foreign shoes")):
                best[who] = calc("most", d.now(fish), calc("*", p, d.now(shoes))), calc("most", d.now(shoes), calc("/", d.now(fish), p))  # fmt: skip
            trade_steps(d, self.place, self.other, deal, self._deal(d, True)[2], self._nobody(d, low, high), low, high, best)
        makes = if_positive(
            calc("-", d.now("price here"), d.now("price there")),
            f"{self.place} sells fish, {self.other} sells shoes",
            f"{self.place} sells shoes, {self.other} sells fish",
        )
        n = d.start_numbers
        better = n["foreign fish"] > n["fish"] and n["foreign shoes"] > n["shoes"]
        first = f"A worker of {self.other} catches more fish and makes more shoes than a worker of {self.place}." if better else ""  # fmt: skip
        none = " At this price, nobody trades yet."
        costs = {self.place: d.start_values("price here"), self.other: d.start_values("price there")}
        calm = [who for who, cost in costs.items() if abs(cost - n["p"]) < TINY]
        if len(calm) == 1:  # one country does not care, and the other one would win the most
            none = f" At this price, nobody trades yet: {calm[0]} would win nothing, and {next(i for i in costs if i != calm[0])} would win the most."
        first = when("any", "", words(first, if_positive(deal, "", none)))
        still = f"Can both {'still ' if better else ''}have more than alone? Move the price p."
        tell = [if_positive(deal, words(makes, ", and both can have more than alone"), self._nobody(d, low, high))]
        story = d.story([], d.shift, still, [], first, tell)
        rule = "alone, a pair of shoes costs as much fish as a worker catches in the same time"
        return d.finish(f"{self.place} and {self.other}: why trade?", story, d.sliders(d.shift), [*d.equation("price here"), *d.equation("price there")], rule)  # fmt: skip

    def _draw_limits(self) -> Graph:
        """For every world price: how much more can a worker of each country have?"""
        self._need("limits", "price here", "price there")
        d = Drawing(self)
        d.shift = [i for i in self.letters if i in d.now_numbers]
        low, high, deal = self._deal(d)
        p = d.now("p")
        gains = {k: f"100 × (max({k} / p, p / {k}) − 1)" for k in ("price here", "price there")}
        wide = level(6, calc("*", calc("most", high, p), 1.25))
        most = calc("*", calc("-", calc("/", high, low), 1), 100)
        tall = level(120, calc("*", most, 1.25))
        opened = calc("-", calc("-", high, low), TINY)
        for at, side in ((low, "right"), (high, "left")):
            d.line([at, at], [0, tall], QUIET, width=1.4, dash="dot")
            empty = "nobody<br>makes<br>shoes" if side == "right" else "nobody<br>fishes"
            d.note(at, tall, if_positive(opened, empty, ""), QUIET, xanchor=side, yanchor="top", xshift=-8 if side == "right" else 8, yshift=-4)  # fmt: skip
        was_low, was_high, was_deal = self._deal(d, True)
        was_open = if_positive(calc("-", calc("-", was_high, was_low), TINY), True, False)
        for k, color in (("price here", BLUE), ("price there", INK)):
            d.old(d.sweep("p", was_low, was_high, "p"), d.sweep("p", was_low, was_high, gains[k], start=True), (d.sweep("p", low, high, "p"), d.sweep("p", low, high, gains[k])), color, "price: %{x:.3~g} baskets<br>up to %{y:.0f} percent more", visible=was_open)  # fmt: skip
            d.old_dot(d.start("p"), d.start(gains[k]), (p, if_positive(deal, d.now(gains[k]), 0)), color, visible=if_positive(was_deal, True, False))  # fmt: skip
        for k, color, name in (("price here", BLUE, self.place), ("price there", INK, self.other)):
            d.line(d.sweep("p", low, high, "p"), d.sweep("p", low, high, gains[k]), color, f"{name}<br>price: %{{x:.3~g}} baskets<br>up to %{{y:.0f}} percent more", visible=if_positive(opened, True, False))  # fmt: skip
            d.dot(if_positive(deal, p, 0), if_positive(deal, d.now(gains[k]), 0), color=color, hover=words(f"{name}: up to ", tenth(d.now(gains[k])), " percent more"), visible=if_positive(deal, True, False))  # fmt: skip
            # each name stands at the high end of its line, where this country wins the most
            top = if_positive(calc("-", d.now(k), calc("/", calc("+", low, high), 2)), low, high)
            d.note(top, most, if_positive(opened, name, ""), color, xanchor="center", yanchor="bottom", yshift=3)
        d.old([d.start("p")] * 2, [0, tall], ([p, p], [0, tall]), ALONG, width=1.6)
        d.line([p, p], [0, tall], ALONG, width=1.8)
        d.note(p, 0, "p", ALONG, xanchor="left", yanchor="bottom", xshift=4, yshift=2)
        d.layout["xaxis"] = axis("World price of a pair (baskets of fish)", range=[0, wide])
        d.layout["yaxis"] = axis("Gain of a worker (percent)", range=[0, tall])
        d.layout["margin"] |= {"r": 24}
        if self._as_taught():
            limit_steps(d, self.place, self.other, deal, was_deal, self._nobody(d, low, high), low, high)
        turned = calc("-", d.now("price here"), d.now("price there"))
        own, theirs = (
            if_positive(turned, d.now("fish"), calc("*", p, d.now("shoes"))),
            if_positive(turned, calc("*", p, d.now("foreign shoes")), d.now("foreign fish")),
        )
        told = if_positive(
            deal,
            words(
                f"A worker of {self.place} can have up to ", tenth(d.now(gains["price here"])), " percent more ", if_positive(turned, "shoes", "fish"),
                f" than alone, and a worker of {self.other} up to ", tenth(d.now(gains["price there"])), " percent more ", if_positive(turned, "fish", "shoes"),
                ". In one week, ", if_positive(calc("-", theirs, own), words(f"a worker of {self.other} earns ", tenth(calc("/", theirs, own)), f" times as much as a worker of {self.place}."), words(f"a worker of {self.place} earns ", tenth(calc("/", own, theirs)), f" times as much as a worker of {self.other}.")),
            ),
            words("At p = ", p, ", ", self._nobody(d, low, high), "."),
        )  # fmt: skip
        still = f"Which price would a fisher of {self.place} like best, and which one a shoemaker of {self.other}?" if self["price here"] > self["price there"] else "Which price does each country like best?"  # fmt: skip
        return d.finish(
            "Between which prices do both countries win?",
            d.story([], [], "", [], _ask(told, still)),
            d.sliders(d.shift),
            [*d.equation("price here"), *d.equation("price there")],
            "how much more a worker can have than alone, for each price",
        )

    def _predicted(self, y, guess, first):
        bar = {"extra fish": "fish (baskets)", "extra shoes": "shoes (pairs)"}.get(y)
        return self._own(self._draw_workers(), first, bar, guess, y, guess) if bar else None

    def _draw_workers(self) -> Graph:
        """The same number of workers in other jobs: what does the world gain?"""
        self._need("workers", "extra fish", "extra shoes")
        d = Drawing(self)
        d.shift = ["n", "m"]
        fish, shoes = d.now("extra fish"), d.now("extra shoes")
        bars(d, ["fish (baskets)", "shoes (pairs)"], [0, 0], [fish, shoes], [BLUE, INK], start=([0, 0], [d.start("extra fish"), d.start("extra shoes")]))
        size = level(12, calc("*", calc("most", calc("size", fish), calc("size", shoes)), 1.25))
        d.layout["xaxis"] = axis("", showgrid=False, zeroline=False)
        d.layout["yaxis"] = axis("Extra goods in one week", range=[calc("*", size, -1), size], zerolinewidth=1.6)
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        both = calc("-", calc("least", fish, shoes), TINY)
        good = calc("-", calc("most", fish, shoes), TINY)
        less = if_positive(calc("+", calc("least", fish, shoes), TINY), "The world has more of one good, and as much as before of the other one.", "The world has more of one good and less of the other one.")  # fmt: skip
        note = if_positive(both, "The world has more of both goods, and nobody works more.", if_positive(good, less, ""))
        more = _more(fish, "basket", "baskets", "of fish"), _more(shoes, "pair", "pairs", "of shoes")
        tell = [words("in one week, the world has ", more[0]), more[1]]
        still = "Nobody works more. Can the world have more fish and also more shoes? Move n and m."
        if self["extra fish"] or self["extra shoes"]:
            still = "For which other n does the world have more of both?"
        at_once = calc("-", calc("+", calc("size", fish), calc("size", shoes)), TINY)
        first = when("any", "", if_positive(at_once, words("In one week, the world has ", more[0], " and ", more[1], ". ", note), ""))  # fmt: skip
        story = d.story([], d.shift, still, [{"moved": d.shift, "text": note}], first, tell)
        return d.finish("The same workers in other jobs", story, d.sliders(d.shift), [*d.equation("extra fish"), *d.equation("extra shoes")])  # fmt: skip

    def _draw_winners(self) -> Graph:
        """The pay of one week beside the cost of the old shopping, for people who change their job and for people who do not."""
        self._need("winners", "price here", "price there")
        return winners_graph(self)


def _more(x: object, one: str, more: str, what: str) -> dict:
    """2 more baskets of fish, 1 more pair of shoes"""

    def said(size: object, word: str) -> dict:
        single = calc("-", TINY, calc("size", calc("-", size, 1)))
        return words(size, f" {word} ", if_positive(single, one, more), f" {what}")

    return if_positive(
        calc("-", x, TINY),
        said(x, "more"),
        if_positive(calc("-", minus(x), TINY), said(minus(x), "fewer"), f"the same number of {more} {what}"),
    )


class Pier(Model):
    """The numbers of pm.trade() with two more letters: a tariff, and the people who learn a new job."""

    speak = "level"
    whole = ("n",)
    limits = {"n": (0, MAKERS, f"{MAKERS} people of Islandia make shoes before the ships come."), "tariff": (0, None, "A tariff is a tax.")}  # fmt: skip
    meaning = Trade.meaning | {
        "tariff": "tax on one foreign pair of shoes, in baskets",
        "n": f"shoemakers of Islandia who learn to fish, of {MAKERS}",
    }
    reach = Trade.reach | {"tariff": (0.0, 2.0), "n": (0.0, float(MAKERS))}


def winners_graph(two: Trade) -> Graph:
    numbers = {i: two[i] for i in two.letters}
    if numbers["fish"] / numbers["shoes"] <= numbers["foreign fish"] / numbers["foreign shoes"]:
        raise ValueError(f"This graph is for an island that sells fish and buys shoes. So a pair has to cost more fish on {two.place} than on {two.other}, as in pm.trade().")  # fmt: skip
    numbers |= {"tariff": 0.0, "n": min(float(two._numbers.get("n", 0)), MAKERS)}
    rows = [
        "price here = fish / shoes",
        "price there = foreign fish / foreign shoes",
        "landed = p + tariff",
    ]
    model = Pier("\n".join([*(f"{i} = {typed(float(v))}" for i, v in numbers.items()), *rows]), two.place)
    d = Drawing(model)
    p, landed, here, there = (d.now(i) for i in ("p", "landed", "price here", "price there"))

    def market(start: object = ()) -> tuple[dict, list, list]:
        """Is there trade, what does each person earn, and what does the old shopping cost?"""
        p, landed, here, there = (d.now(i, start=start) for i in ("p", "landed", "price here", "price there"))
        deal = calc("-", calc("least", calc("-", p, there), calc("-", here, landed)), TINY)
        price = [if_positive(deal, landed, here), if_positive(deal, p, there)]  # what a pair costs in each country now
        f, s, their_f, their_s = (d.now(i, start=start) for i in ("fish", "shoes", "foreign fish", "foreign shoes"))
        pay = [[f, calc("*", price[0], s)], [calc("*", price[1], their_s), their_f]]
        cost = [calc("+", calc("/", a, 2), calc("*", price[k], calc("/", b, 2))) for k, (a, b) in enumerate(((f, s), (their_f, their_s)))]  # fmt: skip
        return deal, pay, cost

    (deal, pay, cost), (_, was_pay, was_cost) = market(), market(True)
    sets = (
        ("", two.place, ["fisher", "shoemaker<br>who stays"], pay[0], [BLUE, ALONG], 5),
        ("2", two.other, ["shoemaker", "fisher<br>who stays"], pay[1], [BLUE, ALONG], 30),
    )
    for k, (panel, name, who, paid, colors, tall0) in enumerate(sets):
        bars(d, [0, 1], [0, 0], paid, colors, start=([0, 0], was_pay[k]), panel=panel)
        d.data[-1] |= {"hovertemplate": "%{customdata} baskets in one week<extra></extra>", "textposition": "inside", "insidetextanchor": "middle", "textfont": {"color": "white", "size": 14}}  # fmt: skip
        tall = level(tall0, calc("*", calc("most", paid[0], paid[1]), 1.25))
        d.old([-0.5, 1.5], [was_cost[k]] * 2, [cost[k]] * 2, INK, words("the old shopping: ", fish_of(was_cost[k])), panel)  # fmt: skip
        d.line([-0.5, 1.5], [cost[k]] * 2, INK, words("the old shopping costs ", fish_of(cost[k])), panel, width=2)  # fmt: skip
        d.note(1.5, cost[k], words("old shopping: ", _hundredth(cost[k])), INK, panel, xanchor="right", yanchor="bottom", yshift=2)  # fmt: skip
        d.note(-0.5, tall, f"<b>{name}</b>", INK, panel, xanchor="left", yanchor="bottom", yshift=4)
        d.layout["xaxis" + panel] = axis("", range=[-0.55, 1.55], tickvals=[0, 1], ticktext=who, showgrid=False, zeroline=False, tickangle=0) | ({"anchor": "y2"} if panel else {})  # fmt: skip
        d.layout["yaxis" + panel] = axis("Pay in one week (baskets)" if not panel else "", range=[0, tall]) | ({"anchor": "x2"} if panel else {})  # fmt: skip
    d.two_panels()
    d.layout["margin"] |= {"r": 20, "t": 30, "b": 58}
    # ten people of the island: five fish from the start, and n more learn it
    win, lose = calc("-", pay[0][0], cost[0]), calc("-", cost[0], pay[0][1])
    fishers = calc("+", MAKERS, d.now("n"))
    stay = calc("-", MAKERS, d.now("n"))
    all_win, all_lose = calc("*", win, fishers), calc("*", lose, stay)
    missing = " Then the island needs all its shoemakers again: with fewer of them, there are too few shoes for the old shopping."  # fmt: skip
    learned = calc("-", d.now("n"), 0.5)
    told = if_positive(
        deal,
        words(
            f"Of ten people on {two.place}, ", fishers, " fish now. After the old shopping, each of them has ", two_places(win), " left. ",
            if_positive(calc("-", stay, 0.5), words(if_positive(calc("-", stay, 1.5), words("The ", stay, " shoemakers who stay are each "), "The shoemaker who stays is "), two_places(lose), " short. "), "Nobody makes shoes any more. "),
            "Together, the winners win ", two_places(all_win), " and the losers lose ", two_places(all_lose), ".",
            if_positive(d.now("tariff"), words(" The government receives ", fish_of(d.now("tariff")), " for each foreign pair, and this is not in the picture."), ""),
        ),
        if_positive(
            calc("-", calc("least", calc("-", p, there), calc("-", here, p)), TINY),
            words("With this tariff, foreign shoes cost as much as those of the island, or more. So the ships stay away", if_positive(learned, "." + missing, ", and everybody can do the old shopping again, but nobody has anything left.")),
            if_positive(
                calc("-", calc("least", calc("-", p, here), calc("-", there, p)), TINY),
                f"Now a pair is cheaper on {two.place} than on {two.other}, so {two.place} would sell shoes and buy fish. This graph shows only the other case. Make shoes more expensive at home: move fish up.",
                words("At this price, the two countries do not trade.", if_positive(learned, missing, " Everybody can do the old shopping, and nobody has anything left.")),
            ),
        ),
    )  # fmt: skip
    d.source = "People can also buy more of what became cheaper. This gain is not in the picture."
    still = "Who wins, and who loses? Move n: how many shoemakers have to learn to fish, so that the winners win more than the losers lose?"  # fmt: skip
    return d.finish(
        "Winners and losers when the ships come",
        d.story([], [], "", [], _ask(told, still)),
        d.sliders(["p", "tariff", "n", "fish", "shoes", "foreign fish", "foreign shoes"]),
        [],
        "the old shopping: half of the fish and half of the shoes that one worker can make",
        height=420,
    )


def two_places(x: object) -> dict:
    return fish_of(_hundredth(x))


def _hundredth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


class Worker(Model):
    """One worker, who can catch fish or make shoes. The price of a pair is what it costs in fish."""

    keywords = ("fish", "shoes", "world price")
    positive = ("fish", "shoes", "world price")
    only_positive = True
    example = "price of shoes = fish / shoes"
    meaning = {
        "fish": "baskets that one worker catches in a week",
        "shoes": "pairs that the same worker could make",
        "price of shoes": "price of a pair, in baskets of fish",
        "world price": "baskets of fish for one pair in other countries",
    }
    rows = [example]
    axes = (("fish", "price of shoes"),)
    reach = {"fish": (0.5, 20.0), "shoes": (0.5, 10.0), "world price": (0.5, 8.0)}
    graphs = {"worker": "_draw_worker"}
    speak = "level"

    def _draw_worker(self) -> Graph:
        """What one worker can have: alone, and with trade."""
        self._need("worker", "price of shoes")
        f, s, world = "fish", "shoes", "world price"
        for i in (f, s):
            if i not in self._numbers:
                raise ValueError(f"The graph needs the number {i} in your model.")
        d = Drawing(self)
        trades = world in self._numbers
        d.shift = [i for i in (world, f, s) if i in self._numbers]
        fish, shoes, price = d.now(f), d.now(s), d.now("price of shoes")
        hover = "fish: %{x:.3~g} baskets<br>shoes: %{y:.3~g} pairs"
        best_f, best_s = fish, shoes
        if trades:  # a worker makes the good that is worth more abroad, and buys the other one
            p = d.now(world)
            best_f, best_s = calc("most", fish, calc("*", shoes, p)), calc("most", shoes, calc("/", fish, p))
            was_f, was_s, was_p = d.start(f), d.start(s), d.start(world)
            old_f, old_s = calc("most", was_f, calc("*", was_s, was_p)), calc("most", was_s, calc("/", was_f, was_p))
            d.old([old_f, 0], [0, old_s], ([best_f, 0], [0, best_s]), BLUE, f"with trade<br>{hover}")
            d.line([best_f, 0], [0, best_s], BLUE, f"with trade<br>{hover}")
            d.note(0, best_s, "with trade", BLUE, xanchor="left", yanchor="bottom", xshift=10)
        before = d.old([d.start(f), 0], [0, d.start(s)], ([fish, 0], [0, shoes]), INK, hover)
        larger = calc("-", calc("+", calc("/", fish, d.start(f)), calc("/", shoes, d.start(s))), 2)
        d.old_name(before, d.start(f"0.5 × {f}"), d.start(f"0.5 × {s}"), "before", INK, xanchor=if_positive(larger, "right", "left"), yanchor=if_positive(larger, "top", "bottom"), xshift=if_positive(larger, -4, 4))  # fmt: skip
        d.line([fish, 0], [0, shoes], INK, f"alone<br>{hover}")
        d.note(fish, 0, "alone", INK, xanchor="right", yanchor="bottom", xshift=-10, yshift=4)
        d.dot(fish, 0, color=INK, hover=words("only fish: ", fish_of(fish)))
        d.dot(0, shoes, color=INK, hover=words("only shoes: ", shoes_of(shoes)))
        d.layout["xaxis"] = axis("Fish (baskets)", range=[0, level(5, calc("*", best_f, 1.1))])
        d.layout["yaxis"] = axis("Shoes (pairs)", range=[0, level(2, calc("*", best_s, 1.15))])
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        one = words("One more pair of shoes costs ", fish_of(price), " of fish, because the same work makes ", fish_of(fish), " or ", shoes_of(shoes), ".")  # fmt: skip
        still = "Which number would make shoes cheaper here? Move a slider."
        tell = [goes(d, "the price of a pair", price, d.start("price of shoes"), " baskets of fish")]
        notes = []
        if trades:
            gap = calc("-", calc("size", calc("-", p, price)), TINY)
            deal = if_positive(calc("-", p, price), "Shoes are worth more abroad, so this worker makes shoes and buys fish.", "Shoes are cheaper abroad, so this worker catches fish and buys shoes.")  # fmt: skip
            notes = [
                {"moved": d.shift, "text": if_positive(gap, deal, "Both prices are the same, so trade brings nothing.")}
            ]
            still = "Can this worker have more with trade? Move the world price."
        story = d.story([], d.shift, still, notes, one, tell)
        return d.finish(words("What can one worker of ", d.place(), " have?"), story, d.sliders(d.shift), d.equation("price of shoes"), "the price is what people give up")  # fmt: skip


def worker(**numbers: float) -> Worker:
    """The library's own version of the model of one worker, to check the equations of a student."""
    name = numbers.pop("name")
    return fast(Worker, name, {"fish": 4, "shoes": 1} | numbers)


USUAL = {"p": 2, "fish": 4, "shoes": 1, "foreign_fish": 16, "foreign_shoes": 8, "n": 0, "m": 0}


def trade(
    p: float = 2,
    fish: float = 4,
    shoes: float = 1,
    foreign_fish: float = 16,
    foreign_shoes: float = 8,
    n: int = 0,
    m: int = 0,
    name: str | None = None,
    country: str | None = None,
    other: str | None = None,
) -> Trade | RealTrade:
    """Why countries trade: fish and shoes, Islandia and Mainland.

    pm.trade().plot()                            can both have more than alone?
    pm.trade(p=3).plot("limits")                 between which prices do both countries win?
    pm.trade(n=6, m=1).plot("workers")           the same workers in other jobs
    pm.trade(p=3).plot("winners")                who wins, who loses, and what a tariff does
    pm.trade(country="Kenya").plot()             exports and imports of a real country, year by year
    pm.trade().plot("world", country="Kenya")    who sells more than it buys?

    p: the world price of a pair of shoes, in baskets of fish. You choose it: it does not come from what people want to buy.
    fish, shoes: what one worker of Islandia can make in a week, fish or shoes
    foreign_fish, foreign_shoes: what one worker of Mainland can make in a week
    n, m: workers who change their job, for the graphs "workers" and "winners"
    country, other: real countries
    """
    numbers = {"p": p, "fish": fish, "shoes": shoes, "foreign_fish": foreign_fish, "foreign_shoes": foreign_shoes, "n": n, "m": m}  # fmt: skip
    if country is not None or other is not None:
        if numbers != USUAL or country is None:
            raise ValueError('A real country has its own numbers, so write only pm.trade(country="Kenya").')
        return real_trade(country, other, name)
    return fast(Trade, name or "Islandia", {i.replace("_", " "): v for i, v in numbers.items()})
