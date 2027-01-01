"""The words of the reference notebooks. build_reference_notebooks.py puts them beside the graphs of site_content.py.

Each number in an answer has a test in tests/test_reference.py.
"""

from dataclasses import dataclass


@dataclass
class Try:
    """One change of a model: say first what you expect, and then look."""

    written: str  # the call with its usual numbers written out, for a student who wants to change them
    change: str
    ask: str
    answer: str
    start: str = ""  # numbers of the island before the change, when they are not the usual ones


TRY = {
    "accounts": Try(
        "C=240, I=80, G=72, exports=80, imports=72",
        "I=90, imports=82",
        "A firm in Islandia buys machines for 10 units in Mainland. So investment rises from 80 to 90, and imports rise "
        "from 72 to 82. What happens to GDP?",
        "Nothing: GDP stays at 400. The machines are a part of I, but Islandia did not make them. So the imports take them "
        "away again.",
    ),
    "production": Try(
        "A=2, k=8",
        "k=64",
        "Each person gets eight times as many tools. Does income also become eight times as high?",
        "No, it only doubles, from 4 to 8. Each new tool adds less than the one before. Productivity stays the same, so this "
        "is a movement along the line.",
        "A=2, k=8",
    ),
    "growth": Try(
        "first=1, second=3, start=100, years=60",
        "second=2",
        "With growth of 3 percent a year, the second island is 3.2 times as rich as the first one after 60 years. Now it "
        "grows by 2 percent. Is it still more than twice as rich?",
        "No, it is 1.8 times as rich. One point of growth looks small, but it works in each of the 60 years.",
        "1, 3",
    ),
    "saving": Try(
        "A=2, s=0.2, d=0.1, k=8",
        "s=0.3",
        "People save 30 percent of their income, and not 20. Does income rise at once? And does this growth go on forever?",
        "Two times no. In year 0, income is still 4. Then it rises, because more new tools come than old ones wear out. After "
        "20 years, it is 4.69. The new resting point is at 4.90, and there growth ends again.",
    ),
    "ideas": Try(
        "share=0.05, z=0.5, n=0.02, L=100, A=125",
        "share=0.1",
        "Now 10 percent of the people do research, and not 5. Is income higher or lower in year 0? And when does the island "
        "pass its old path?",
        "Income falls at once, from 4.75 to 4.50, because fewer people make goods. But more new ideas come in each year, and in "
        "year 10 the island passes its old path.",
    ),
    "jobs": Try(
        "s=0.01, f=0.19, u=5",
        "f=0.095",
        "The unemployment rate rests at 5 percent. Then it becomes harder to find a job: each month, only 9.5 percent of the "
        "people without a job find one, and not 19. Where does the rate come to rest now?",
        "Close to 9.5 percent. After one year, it is already 8.3 percent. A search now takes 10.5 months on average, and before "
        "it was 5.3.",
        "u=5",
    ),
    "labor": Try(
        "demand=200, supply=20, floor=0",
        "demand=170",
        "A bad year comes, and firms want fewer people at every wage. What happens to the wage, and to the number of people "
        "with a job?",
        "The demand line shifts to the left. The wage falls from 6 to 5, and 70 people have a job, and not 80. Everybody who "
        "wants a job at the new wage has one, because ten people no longer want to work for it.",
    ),
    "money": Try(
        "money=5, output=3, V=4",
        "money=10",
        "The number of coins grows by 10 percent a year, and not by 5. Output still grows by 3 percent. How fast do prices "
        "rise now?",
        "By 6.8 percent a year, and before it was 1.9. A short cut gives almost the same: growth of money minus growth of "
        "output, 10 − 3 = 7.",
    ),
    "loan": Try(
        "real=2, expected=2, inflation=2",
        "inflation=7",
        "Both sides expected prices to rise by 2 percent. Then prices rise by 7 percent. Who wins, the lender or the borrower?",
        "The borrower. The lender gets 104 coins for 100, but these coins buy less than the 100 did. The real rate is −3 "
        "percent, and not 2.",
    ),
    "budget": Try(
        "G=20, T=15, loans=0, V=4, output=3",
        "T=10",
        "Taxes bring in 10 percent of output, and not 15. So new coins have to pay for twice as much. Does inflation double "
        "too?",
        "It almost triples, from 21 to 62 percent. The new coins push prices up, so the government needs even more of them to "
        "buy the same goods.",
    ),
    "cycle": Try(
        "x=-2, years=1, g=3, rest=5",
        "x=-4",
        "The bad year is twice as bad: output is 4 percent below its trend, and not 2. How high is the unemployment rate? And "
        "is output now lower than in year 0?",
        "The rate is 7 percent, and with a gap of −2 it was 6. In this model, 2 percent of missing output bring 1 point more "
        "unemployment. Now output is also lower than in year 0: 676 and not 684.",
    ),
    "spending": Try(
        "R=2, a=0, b=2, r=2",
        "R=3",
        "The real interest rate rises from 2 to 3 percent. Does the line of spending shift, or does only the point move?",
        "Only the point moves. This is a movement along the line: loans are more expensive, people and firms buy less, and "
        "output is 2 percent below its usual level. Fear or confidence, the letter **a**, would shift the whole line.",
    ),
    "policy": Try(
        "i=4, inflation=2, a=0, b=2, r=2",
        "a=-2",
        "People are worried and buy less, and the bank waits. How far is output below its usual level? Then look for the rate **i** that "
        "brings it back.",
        "Output is 2 percent below its usual level, because the line of spending shifts to the left. A rate of 3 percent, "
        "and not 4, brings output back: loans become cheaper, and people and firms buy more.",
    ),
    "inflation": Try(
        "x=0, e=0, v=0.5, start=2",
        "x=2",
        "The island is busy for one year, and output is 2 percent above normal. Does inflation go back to 2 percent when the "
        "busy year is over?",
        "No. It rises to 3 percent, and it stays there. People expect the inflation of last year, so the busy year stays in the "
        "prices.",
    ),
    "shocks": Try(
        "e=0, a=0, m=0.5, v=0.5, target=2",
        "e=3",
        "Fuel becomes expensive in year 1. Do output and inflation move in the same direction?",
        "No. Inflation rises from 2 to 4 percent, and output is 2 percent below normal. The supply line shifts up, and the "
        "island moves along the demand line. After that, the way back takes years: inflation is 3.3 percent in year 2, and 2.9 "
        "in year 3.",
    ),
    "debt": Try(
        "debt=0.5, deficit=0.01, i=0.04, g=0.05",
        "i=0.06",
        "The interest rate rises from 4 to 6 percent. Output, counted in coins, grows by 5 percent. What happens to the debt in "
        "the long run?",
        "It does not come to rest any more. After 30 years, the debt is as large as the output of one year, about 102 percent. "
        "With the old rate, it would be 63 percent. When interest is higher than growth, the debt keeps growing by itself.",
    ),
    "trade": Try(
        "p=2, fish=4, shoes=1, foreign_fish=16, foreign_shoes=8",
        "p=3",
        "A pair of shoes now costs 3 baskets of fish on the world market. Which country sells fish, which one sells shoes, and "
        "who wins?",
        "Islandia sells fish. A worker catches 4 baskets and gets 1.33 pairs for them, and at home this worker makes only 1 "
        "pair. Mainland sells shoes: 8 pairs bring 24 baskets, and a worker there catches only 16. Both win, because the price "
        "of 3 lies between their own prices, 2 and 4.",
    ),
    "balance": Try(
        "Y=700, C=420, G=126, I=140",
        "C=440",
        "Families consume 440 units, and not 420. Output and new tools stay the same. What happens to the trade balance?",
        "It falls by the same 20 units, from 14 to −6. The country now saves less than it needs for its new tools. So it buys "
        "more from other countries than it sells to them.",
    ),
    "currency": Try(
        "foreign=4, own=4, fixed=True, free=True",
        "foreign=5",
        "The interest rate abroad rises from 4 to 5 percent, and the coin of Islandia is fixed. What does the bank of Islandia "
        "have to do?",
        "It raises its own rate to 5 percent. If it did not, people would take their money abroad, and the coin could not keep "
        "its value. So loans become more expensive, and output is 2 percent below normal. With a coin that can move, the "
        "rate stays at 4, and the coin loses 5 percent of its value.",
    ),
    "economy": Try(
        "e=0, a=0, m=0.5, s=0.2, growth=2, target=2",
        "s=0.25",
        "From year 1 on, 25 percent of the path becomes new tools, and not 20. Does output grow faster forever?",
        "No, only for some decades. New tools need time, so in year 1 output is the same. After 20 years, it is 9.8 percent higher "
        "than without the change, and after 100 years 11.9 percent. Then the island grows by 3 percent a year again, as before. "
        "Only new ideas and more people make it grow for longer.",
    ),
}


@dataclass
class Learn:
    """A model that a student types, one change, and one line with a mistake."""

    text: str
    change: str
    ask: str
    answer: str
    wrong: str  # the wrong line. With "right => wrong", the student sees the whole model again, with this line changed
    mistake: str
    more: tuple[str, str, str] | None = None  # a second model with the same function: heading, words, and its lines


LEARN = {
    "accounts": Learn(
        """C = 240                 # what people buy
I = 80                  # what firms and families invest
G = 72                  # what the government buys
exports = 80            # sold to other countries
imports = 72            # bought from other countries
NX = exports - imports
Y = C + I + G + NX      # GDP""",
        "exports = 60",
        "Other countries buy less from Islandia: 60 units, and not 80. How much does GDP fall?",
        "By the same 20 units, from 400 to 380.",
        "Y = C + I + G + exports",
        "The line forgets the imports. They are a part of C, I, and G, but Islandia did not make them. So the sum has to take "
        "them away.",
    ),
    "production": Learn(
        """A = 2                 # productivity
k = 8                 # tools per person
y = A k^(1/3)         # income per person""",
        "A = 4",
        "Better ideas make people twice as productive, with the same tools. Is income twice as high? Does the line shift?",
        "Yes, twice: income rises from 4 to 8. The whole line shifts up, because A is not on the axes.",
        "y = A k",
        "Without the power 1/3, each new tool would add as much as the first one. With 8 tools, income would be 16, and not 4.",
    ),
    "saving": Learn(
        """A = 2                 # productivity
s = 0.2               # saving rate
d = 0.1               # share of tools that wear out
k = 1                 # tools per person, after a storm
y = A k^(1/3)         # income per person
Δk = s y - d k        # change in tools""",
        "d = 0.05",
        "Better tools wear out more slowly: 5 percent a year, and not 10. Does the island rest at a higher income?",
        "Yes, at 5.66 and not at 4. The line of worn tools turns down, so it meets the line of new tools later.",
        "Δk = s y + d k",
        "Worn tools are lost, so they need a minus. With a plus, the number of tools would grow without an end.",
    ),
    "ideas": Learn(
        """share = 0.05                # share of the people who do research
z = 0.5                     # new ideas of one researcher in a year
n = 0.02                    # growth of the number of people
L = 100                     # people
A = 125                     # ideas
ΔA = z × share × L
ΔL = n L
y = A^(1/3) (1 - share)     # income per person""",
        "n = 0",
        "The number of people stays the same, so there are always five researchers. Does income still grow?",
        "Yes, but more and more slowly. The same number of new ideas comes in each year, and it is a smaller and smaller part "
        "of all ideas.",
        "y = A^(1/3)",
        "The line forgets that researchers make no goods. Only the share 1 − share makes them.",
    ),
    "jobs": Learn(
        """s = 0.01                   # share of the workers who lose their job each month
f = 0.19                   # share of the people without a job who find one
u = 10                     # unemployment rate in percent
Δu = s (100 - u) - f u     # jobs lost minus jobs found""",
        "s = 0.02",
        "Twice as many workers lose their job each month. Where does the rate come to rest: at 5, or higher?",
        "At about 9.5 percent, because more people look for a job at any time.",
        "Δu = s u - f u",
        "Only somebody with a job can lose it. So the first part has to count the workers, 100 − u, and not the people without a "
        "job.",
    ),
    "labor": Learn(
        """w = ?                       # the wage: the computer finds it
L = 200 - 20 w              # people whom firms want
L = 20 + 10 w               # people who want to work""",
        "L = 170 - 20 w",
        "A bad year comes, and firms want 30 fewer people at every wage. How many people have a job in the end: 50, or more?",
        "It is 70, and before it was 80. The wage falls from 6 to 5, so firms keep some of the people, and ten people no longer "
        "want to work.",
        "",
        "",
        (
            "A wage that cannot fall",
            "Now a contract keeps the wage at 6 in the bad year. So the wage is a number, and a third line counts the people "
            "who want a job and find none. **Predict:** how many are they?",
            """w = 6
L = 170 - 20 w                       # people whom firms want
without a job = 20 + 10 w - L        # people who want to work minus people with a job""",
        ),
    ),
    "money": Learn(
        """M = 100                     # coins
V = 4                       # how often each coin is spent in a year
Y = 200                     # goods
P = ?                       # price: the computer finds it
M V = P Y
money growth = 10           # percent a year
output growth = 3
ΔM = money growth / 100 × M
ΔY = output growth / 100 × Y""",
        "money growth = 3",
        "Now money grows as fast as output. What do prices do?",
        "They stay at 2. There are more coins, but also more goods to buy with them.",
        "M V = P Y => M P = V Y",
        "The line stands on its head. All coins together pay M V, and all goods together cost P Y. With the wrong line, more "
        "coins would lower the price.",
    ),
    "loan": Learn(
        """i = 4          # nominal rate, agreed at the start
π = 2          # inflation during the year
R = ?          # real rate of the lender: the computer finds it
i = R + π""",
        "π = 7",
        "Prices rise by 7 percent, and not by 2. Does the lender still win something?",
        "No. The real rate is −3 percent. The coins that come back buy less than the coins that went out.",
        "i = R + π => i = R - π",
        "Inflation takes something away from the lender, so R = i − π. This is the same as i = R + π.",
    ),
    "budget": Learn(
        """G = 20                  # all that the government pays, percent of output
T = 15                  # taxes
ΔB = 0                  # new loans
ΔM = ?                  # paid with new coins: the computer finds it
G = T + ΔB + ΔM
V = 4                   # how often a coin is spent in a year
output growth = 3""",
        "ΔB = 5",
        "Somebody lends the government the missing part. How fast do prices rise now?",
        "They fall by about 3 percent. There are no new coins, and output grows, so each coin buys a little more. But the "
        "government has to pay the loan back later.",
        "G = T + ΔB",
        "The line forgets the new coins. Taxes and loans bring in only 15, and the government pays 20.",
    ),
    "cycle": Learn(
        """potential Y = 684                      # output of a normal year
g = 3                                  # growth of the trend, percent a year
x = -2                                 # output gap, percent
u* = 5                                 # unemployment rate of a normal year
Y = potential Y × (1 + x / 100)
u = u* - x / 2                         # the rule of Okun
Δpotential Y = g / 100 × potential Y""",
        "x = 2",
        "Now it is a very good year, with output 2 percent above its trend. What happens to the unemployment rate?",
        "It falls to 4 percent, one point below normal.",
        "u = u* + x / 2",
        "With a plus, a bad year would bring people into jobs. In a bad year x is below zero, so the line needs a minus to make "
        "the rate rise.",
    ),
    "spending": Learn(
        """a = 0                 # confidence or fear
b = 2                 # how strongly spending answers to the rate
R = 2                 # real interest rate
r = 2                 # real rate of a normal year
x = a - b (R - r)     # output gap""",
        "a = -2",
        "Families become careful: they buy 2 percent less at every rate. Does the line shift, or does only the point move?",
        "The whole line shifts to the left, and output is 2 percent below normal. The rate did not change.",
        "x = a + b (R - r)",
        "With a plus, expensive loans would make people buy more. A higher rate has to lower spending.",
    ),
    "policy": Learn(
        """i = 4                 # rate of the central bank
expected π = 2        # inflation that people expect
a = -2                # people are worried
b = 2                 # how strongly spending answers to the rate
r = 2                 # real rate of a normal year
R = i - expected π    # real rate
x = a - b (R - r)     # output gap""",
        "i = 3",
        "The bank lowers its rate from 4 to 3 percent. Is this enough to close the gap?",
        "Yes. The real rate falls from 2 to 1 percent, people and firms buy more, and output is back at its usual level.",
        "R = i + expected π",
        "Inflation makes a loan cheaper in goods, so the real rate is the nominal rate minus expected inflation.",
    ),
    "inflation": Learn(
        """past π = 2                       # inflation of last year
v = 1/2                          # how strongly prices answer to the gap
x = 2                            # the island is busy for one year
e = 0                            # price shock
expected π = past π              # people expect the inflation of last year
π = expected π + v x + e""",
        "expected π = 2",
        "Now people trust the central bank, and they always expect 2 percent. What happens to inflation after the busy year?",
        "It goes back to 2 percent at once. With memory, it would stay at 3.",
        "π = expected π - v x + e",
        "With a minus, prices would rise more slowly when firms have many orders. More orders have to push inflation up.",
    ),
    "shocks": Learn(
        """b = 2                            # how strongly spending answers to the rate
m = 1/2                          # how strongly the bank answers to inflation
v = 1/2                          # how strongly prices answer to the gap
target = 2                       # inflation that the bank wants
past π = 2                       # inflation of last year
a = 0                            # demand shock
e = 0                            # price shock
x = a - b m (π - target)         # demand
π = past π + v x + e             # supply""",
        "a = -3",
        "People buy less in year 1. Do output and inflation move in the same direction now?",
        "Yes, both fall: output to 2 percent below normal, and inflation to 1 percent. The demand line shifts to the left, and "
        "the island moves along the supply line.",
        "x = a + b m (π - target)",
        "With a plus, the bank would make loans cheaper when prices rise too fast. It has to make them more expensive.",
    ),
    "debt": Learn(
        """debt = 0.5                                # share of output: 0.5 is 50 percent
deficit = 0.01                            # without the interest
i = 0.04                                  # interest rate
g = 0.05                                  # growth of output in coins
Δdebt = (i - g) × debt + deficit""",
        "deficit = 0",
        "Now taxes pay for everything but the interest. Does the debt rise, stay, or fall?",
        "It falls slowly, as a share of output, because output grows faster than the interest.",
        "Δdebt = (i + g) × debt + deficit",
        "Growth makes the debt smaller as a share of output, so it needs a minus.",
    ),
    "trade": Learn(
        """fish = 4, shoes = 1                          # what one worker of Islandia makes in a week
foreign fish = 16, foreign shoes = 8         # and one worker of Mainland
p = 3                                        # world price of a pair of shoes, in fish
price here = fish / shoes
price there = foreign fish / foreign shoes""",
        "p = 4",
        "Shoes become more expensive on the world market: 4 baskets, and not 3. Does Islandia still win from trade?",
        "No. At home, a pair costs 4 baskets too, so a trip brings nothing. Mainland gets the whole gain now.",
        "price here = shoes / fish",
        "The price tells how many baskets one pair costs. A worker gives up 4 baskets for 1 pair, so it is fish / shoes.",
    ),
    "balance": Learn(
        """Y = 700               # output
C = 420               # consumption of families
G = 126               # goods for the government
I = 140               # new tools
S = Y - C - G         # saving of the country
NX = S - I            # trade balance""",
        "I = 160",
        "Firms want more new tools: 160 units, and not 140. Saving stays the same. Where do the tools come from?",
        "From other countries. The trade balance falls from 14 to −6, so the country buys more than it sells.",
        "S = Y - C",
        "The line forgets the government. What the government uses is not saved either.",
    ),
    "currency": Learn(
        """P = 2                    # price of a basket on the island, in coins
foreign P = 200          # price of the same basket abroad, in notes
E = ?                    # notes for one coin: the computer finds it
E × P = foreign P        # the same basket costs the same everywhere""",
        "P = 4",
        "All prices on the island double. What is a coin worth now?",
        "Half as much: 50 notes, and not 100. A coin buys half as many baskets, so nobody pays more for it.",
        "E × P = foreign P => E × foreign P = P",
        "The line stands on its head. A coin is worth more when prices at home are low, so E = foreign P / P.",
        (
            "The coin and the interest rate abroad",
            "The same function also takes a model with interest rates. **fixed** is 1 for a fixed coin and 0 for a coin that can "
            "move. Move **foreign R** to 3, once with each of them. **Predict:** on which island does output fall?",
            """r = 2                                              # real rate of a normal year
foreign R = 2                                      # real rate abroad
own R = 2                                          # rate that the bank of the island wants
fixed = 1                                          # 1: the coin is fixed, 0: it can move
R = own R + fixed × (foreign R - own R)            # a fixed coin has to follow the rate abroad
E = 100 (1 + 5 (R - foreign R) / 100)              # value of the coin
x = -2 (R - r) - 1 (R - foreign R)                 # output gap: loans, and then trade""",
        ),
    ),
    "economy": Learn(
        """s = 0.2                                  # share of the path that becomes new tools
m = 1/2                                  # how strongly the central bank answers
past π = 2                               # inflation of last year
e = 0                                    # price shock
K = 1077                                 # tools
potential Y = 700                        # the path: output of a normal year
loan rate = 2 + m (π - 2)
x = -2 (loan rate - 2)
π = past π + x / 2 + e
Y = potential Y (1 + x / 100)
ΔK = (s - (loan rate - 2) / 100) potential Y - 0.1 K
Δpotential Y = (0.02 + ΔK / (3 K)) potential Y""",
        "e = 3",
        "Fuel becomes expensive in one year. Which part moves for a short time, and which part keeps a small mark?",
        "Inflation and the gap come back in some years. The path keeps a small mark, because the island made fewer new tools "
        "while loans were expensive.",
        "π = past π - x / 2 + e",
        "With a minus, prices would rise faster in a bad year. When firms have few orders, inflation has to fall.",
    ),
}


@dataclass
class Guide:
    """A command of every model, or a function that is not a model: small cells, and what it takes."""

    words: str  # what it is for
    cells: list[tuple[str, str, str]]  # a heading, a few words, and the code
    takes: list[tuple[str, str]]  # what stands between the parentheses
    know: list[str]  # good to know, and what goes wrong
    yours: str  # a small task for the student


ISLAND = "island = pm.saving(k=1)"

COMMANDS = {
    "plot": Guide(
        "`.plot()` draws the graph of a model, with a slider for each number. Begin with it: a graph shows the pattern, and "
        "you can move it. Without anything between the parentheses, you get the main graph.",
        [
            (
                "The main graph",
                "This island lost most of its tools in a storm. Press **Play**, and then move **s**.",
                f"{ISLAND}\nisland.plot()",
            ),
            (
                "Another graph of the same model",
                "Each model has several graphs, and each graph has a name. A wrong name gives you the list of all names.",
                'island.plot("rest")',
            ),
            (
                "A graph of your own",
                "**x** is a number that you can move, and **y** is a result of the model. Several lines stand in square "
                "brackets.",
                'island.plot(x="k", y=["s y", "d k"])',
            ),
            (
                "Only some sliders",
                "In class, one slider is often enough.",
                'island.plot("rest", sliders=["s"])',
            ),
            (
                "A real country",
                "Graphs of the world show many countries, and `country` gives one of them a name.",
                'island.plot("world", country="Bolivia")',
            ),
            (
                "A change, step by step",
                "First change a number with `.change()`. Then `steps=True` explains the change in small steps: which line "
                "moves, and where the island comes to rest. Press **Next**. **Predict:** which of the two lines will move?",
                "pm.saving().change(s=0.3).plot(steps=True)",
            ),
            (
                "A story with a question first",
                "`guide=True` asks you first, and then it opens four graphs, one after the other.",
                'pm.saving().plot("gifts", guide=True)',
            ),
        ],
        [
            ("graph", 'the name of a graph, such as `.plot("rest")`. Without it, you get the main one.'),
            ("x, y", 'your own graph, such as `x="k", y="y"`. Do not write the name of a graph then.'),
            ("sliders", 'the letters that keep a slider, such as `sliders=["s"]`. `sliders=[]` leaves none.'),
            ("country", "a country with a name in a graph of the world"),
            ("steps", "`steps=True` opens the graph with the first step of an explanation. It needs a change."),
            ("guide", "`guide=True` begins with a question, in a graph that tells a story"),
        ],
        [
            "The graph stands on the last line of a cell. Otherwise, the notebook does not show it.",
            "The name of a graph and your own **x** and **y** do not go together.",
            "The sliders also work in a saved web page: see `pm.save`.",
        ],
        'Draw how income depends on the saving rate at rest. Write `x="s"` and `y="y*"` in your own `.plot()`.',
    ),
    "table": Guide(
        "`.table()` shows the numbers of a model. Use it when an exact number matters. For a pattern, take `.plot()`.",
        [
            ("Every number", "Each row has a letter, its meaning, and its value.", f"{ISLAND}\nisland.table()"),
            (
                "The first years",
                "**Predict:** in which year does income grow most: in the first one, or later?",
                "island.table(years=5)",
            ),
            (
                "One letter, and only some years",
                "This table shows income, and only every tenth year.",
                'island.table("y", years=50, every=10)',
            ),
            (
                "Several values of one letter",
                "Three islands, one in each row. The second one has 8 times the tools of the first one. Does it have 8 times "
                "the income?",
                "island.table(k=[1, 8, 27])",
            ),
            (
                "Before and after a change",
                "After `.change()`, the table has two columns: the start and now.",
                "pm.saving().change(s=0.3).table()",
            ),
            (
                "A shock in one year",
                "In year 1, people save 30 percent. After that, they save 20 percent again.",
                'pm.saving().table("s", "y", years=6, s={1: 0.3})',
            ),
            (
                "All decimals, for your own calculation",
                "`.data` gives you a table of pandas with all decimals.",
                'island.simulate(years=50).data["y"].iloc[-1]',
            ),
        ],
        [
            ("letters", 'only these letters, such as `.table("y", "k")`. Without them, you get all.'),
            ("years", "how many years, in a model with time. `pm.jobs()` counts months: write `months=12`."),
            ("every", "`every=10` shows every tenth year, and `every=1` shows all"),
            (
                "one letter with several values",
                "`k=[1, 8, 27]` for several islands, or `s={1: 0.3}` for a shock in year 1",
            ),
        ],
        [
            "The numbers in the table are rounded. `.data` holds all decimals.",
            "A wrong word, such as `yeers=5`, gives a message with the right ones.",
        ],
        "How high is income in year 20 when people save 30 percent? Put `.change(s=0.3)` before `.table(...)`.",
    ),
    "predict": Guide(
        "`.predict()` puts your own guess beside the answer of the model. Write down what you expect, and run the cell. A wrong "
        "guess is useful, because it shows you where the model surprises you.",
        [
            (
                "A number",
                "Each person gets 64 tools, and not 8. Do you expect 8 times the income, so 32? Put your own number in "
                "the place of 32 before you run the cell.",
                "islandia = pm.production(A=2, k=8)\nislandia.predict(k=64, y=32)",
            ),
            (
                "Only a direction",
                'Sometimes "up", "down", or "same" is enough. Does the rent of a tool rise or fall when everybody has more '
                "tools?",
                'islandia.predict(k=64, r="down")',
            ),
            (
                "After some years",
                "In a model with time, say when you look: here after 20 years with more saving.",
                "pm.saving().predict(s=0.3, y=5, after=20)",
            ),
            (
                "When nothing changes any more",
                '`after="rest"` looks at the island in the long run.',
                'pm.saving().predict(s=0.3, y=5, after="rest")',
            ),
        ],
        [
            ("the change", "one or more numbers of the model, such as `k=64`"),
            ("your guess", 'a result, such as `y=32`, or a direction: `y="up"`, `y="down"`, `y="same"`'),
            ("after", '`after=20` for a year, or `after="rest"` for the long run'),
        ],
        [
            "A change is a number that you can set, and a guess is a number that the model calculates.",
            "Say your guess aloud before you run the cell. After that, explain the difference in one sentence.",
        ],
        "Productivity doubles from 2 to 4, and the tools stay the same. Predict income with `islandia.predict(A=4, y=...)`.",
    ),
    "change": Guide(
        "`.change()` makes a copy of the economy with other numbers or with another equation. The first economy stays as it is, "
        "so you can compare the two. This is how you do an experiment.",
        [
            (
                "Another number",
                "People save more. **Predict:** does income rise at once? The graph shows the start and now.",
                "island = pm.saving()\nisland.change(s=0.3).plot()",
            ),
            (
                "The numbers before and after",
                "The table has both columns.",
                "island.change(s=0.3).table()",
            ),
            (
                "The first island stays as it was",
                "`.change()` gives you a new island. The old one still saves 20 percent.",
                "more = island.change(s=0.3)\nisland.s, more.s",
            ),
            (
                "Several numbers at once",
                "A storm takes tools away, and people save more after it.",
                "island.change(k=1, s=0.3).plot()",
            ),
            (
                "Another equation",
                "What if tools helped more than we think? An equation stands in quotation marks.",
                'pm.production(A=2, k=8).change("y = A k^(1/2)").plot()',
            ),
            (
                "Step by step",
                "The graph explains one change in small steps. Press **Next**.",
                "pm.shocks().change(e=3).plot(steps=True)",
            ),
        ],
        [
            ("numbers", "one or more letters with a new value, such as `s=0.3`"),
            ("lines", 'a line as you write it, such as `"k = 64"` or `"y = A k^(1/2)"`'),
            ("name", 'a name for the new island, such as `name="Mainland"`'),
        ],
        [
            "`.change()` alone shows no graph. Add `.plot()` or `.table()`.",
            "Change one number at a time. With two changes, you do not know which one did the work.",
        ],
        "Tools wear out more slowly: change **d** from 0.1 to 0.05. Predict first: does the island rest at a higher income?",
    ),
    "compare": Guide(
        "`.compare()` puts two or more economies side by side. Use it to ask why one of them is richer, faster, or calmer.",
        [
            (
                "Two islands in one graph",
                "Mainland has more tools and better ideas. Which of the two explains more of the gap?",
                'islandia = pm.production(A=2, k=8)\nmainland = pm.production(A=6, k=64, name="Mainland")\n'
                "islandia.compare(mainland).plot()",
            ),
            ("The same two islands as numbers", "One column for each island.", "islandia.compare(mainland).table()"),
            (
                "Two ways through the years",
                "One island lost its tools, and the other one saves more. Which one grows faster?",
                'pm.saving(k=1).compare(pm.saving(s=0.3, name="Mainland")).plot()',
            ),
            (
                "Two different models",
                "Growth from new ideas beside growth from new tools. Which of them goes on?",
                "pm.ideas().compare(pm.saving(k=1)).plot()",
            ),
            (
                "Real countries",
                "Income and its parts, compared with the United States.",
                'pm.production(country="United States").compare("Poland", "India", "Kenya").plot()',
            ),
        ],
        [("others", "one or more economies. A model of a real country also takes the names of other countries.")],
        [
            'Give each island a name, such as `name="Mainland"`. Otherwise, you do not know who is who.',
            "With two economies, the graph shows lines. With three or more, it shows bars.",
        ],
        "Make a third island with `A=2` and `k=64`, and put it into the comparison. Which island is it closer to?",
    ),
    "simulate": Guide(
        "`.simulate()` runs the model many times: over many years, or for many values of one letter. The result has a graph and "
        "a table.",
        [
            (
                "Fifty years",
                "**Predict:** does income grow in a straight line?",
                "island = pm.saving(k=1)\nisland.simulate(years=50).plot()",
            ),
            ("The same years as a table", "Only every tenth year.", "island.simulate(years=50).table(every=10)"),
            (
                "Another letter",
                "The graph of a result takes one letter. Here it is the number of tools.",
                'island.simulate(years=50).plot("k")',
            ),
            (
                "Several values of one letter",
                "Three islands with different numbers of tools.",
                "pm.production(A=2, k=8).simulate(k=[1, 8, 27])",
            ),
            (
                "A shock in one year",
                "Fuel becomes expensive in year 1, and only there. **Predict:** is inflation back at 2 percent in year 2?",
                "pm.shocks().simulate(years=9, e={1: 3}).table()",
            ),
            (
                "For your own program",
                "`.data` is a table of pandas. This line gives the income of the last year.",
                'island.simulate(years=50).data["y"].iloc[-1]',
            ),
        ],
        [
            ("years", "how many years. `pm.jobs()` counts months: write `months=36`."),
            ("one letter with several values", "`k=[1, 8, 27]` for several islands"),
            ("a letter with years", "`e={1: 3}`: the letter has this value in year 1 only"),
        ],
        [
            "`years=50` shows year 0 and 50 more years.",
            "A model without time, such as `pm.production()`, takes values and no years.",
        ],
        "Follow the unemployment rate for three years: `pm.jobs(u=10).simulate(months=36).plot()`. Where does it come to rest?",
    ),
    "steps": Guide(
        "`.steps()` shows how the model gets its result: the equation, the same equation with its numbers, and the answer. Use it "
        "to check a calculation that you did by hand.",
        [
            (
                "One equation",
                "Calculate income on paper first. Then run the cell.",
                "islandia = pm.production(A=2, k=8)\nislandia.steps()",
            ),
            (
                "Several equations",
                "New tools minus worn tools give the change in tools.",
                "pm.saving(k=1).steps()",
            ),
            (
                "After a change",
                "The numbers in the equation change, and the equation stays the same.",
                "islandia.change(k=64).steps()",
            ),
            (
                "Your own equations",
                "It also works for a model that you typed.",
                'mine = pm.learn.loan("""\n    i = 4          # nominal rate\n    π = 7          # inflation\n    R = ?          # '
                'real rate\n    i = R + π\n""")\nmine.steps()',
            ),
        ],
        [],
        [
            "`.steps()` shows a calculation. `.plot(steps=True)` is something else: it explains the change of a graph in small "
            "steps.",
            "The numbers are rounded for reading.",
        ],
        "Calculate the income of an island with `A=3` and `k=27` on paper. Then check it with `.steps()`.",
    ),
    "equations": Guide(
        "`.equations()` shows the equations of a model, as in a book. Use it before you move a slider, so that you know which "
        "letter stands where.",
        [
            ("The model of saving", "Two equations are enough for growth that fades.", "pm.saving().equations()"),
            (
                "Demand and supply",
                "Which letter stands in both equations? It is the reason why one shock moves both numbers.",
                "pm.shocks().equations()",
            ),
            (
                "Your own model",
                "You type the equations in normal mathematics, and `.equations()` writes them as in a book.",
                'mine = pm.learn.production("""\n    A = 2                 # productivity\n    k = 8                 # tools per '
                'person\n    y = A k^(1/3)         # income per person\n""")\nmine.equations()',
            ),
            ("Beside the numbers", "`.steps()` shows the same equations with their numbers.", "mine.steps()"),
        ],
        [],
        ["`help(pm.saving)` tells what each letter means.", "Δ means the change from this year to the next one."],
        "Look at the equations of the model that you find hardest, for example `pm.debt().equations()`. Say each line in words.",
    ),
    "check": Guide(
        "`.check()` compares the equations that you typed with those of the library. It tries many numbers, so it also finds a "
        "mistake that you do not see in one example.",
        [
            (
                "A right equation",
                "Type the model, and ask if it is right.",
                'mine = pm.learn.production("""\n    A = 2                 # productivity\n    k = 8                 # tools per '
                'person\n    y = A k^(1/3)         # income per person\n""")\nmine.check()',
            ),
            (
                "Another equation",
                "With the power 1/2, each new tool helps more. `.check()` names the line and shows both curves.",
                'mine.change("y = A k^(1/2)").check()',
            ),
            (
                "A mistake that hides",
                "Here, the wrong line gives the right number, because R and r are equal. **Predict:** does `.check()` "
                "find it?",
                'pm.learn.spending("""\n    a = 0, b = 2, R = 2, r = 2\n    x = a + b (R - r)\n""").check()',
            ),
            (
                "More than one line",
                "Each line gets its own answer.",
                'pm.learn.saving("""\n    A = 2, s = 0.2, d = 0.1, k = 1\n    y = A k^(1/3)\n    Δk = s y + d k\n""").check()',
            ),
        ],
        [],
        [
            "It works for the models under `pm.learn` that the library knows, and not for `pm.learn.model`.",
            "≠ does not always mean a mistake. Maybe you wanted to try something new.",
        ],
        "Repair the last model, and run `.check()` again until every line has a ✓.",
    ),
    "python": Guide(
        "`.python()` writes the Python program of a model, without this library. So nothing is hidden, and you can take the "
        "program into your own work.",
        [
            (
                "One line of mathematics, one line of Python",
                "Compare the line for y with the equation y = A k^(1/3).",
                "pm.production(A=2, k=8).python()",
            ),
            (
                "A model with years",
                "The program has a loop: it does the same work once for each year.",
                "pm.saving(k=1).python(years=50)",
            ),
            (
                "Copy the program and run it",
                "This cell holds the first two equations of the program above, with a line that prints the answer.",
                "A, s, d, k = 2, 0.2, 0.1, 1\n\nfor year in range(50):\n    y = A * k ** (1 / 3)      # income per person\n"
                '    k = k + s * y - d * k     # go to the next year\n\nprint("Income after 50 years:", round(A * k ** (1 / 3), 2))',
            ),
            (
                "The same number from the library",
                "Both ways give the same income.",
                'round(pm.saving(k=1).simulate(years=50).data["y"].iloc[-1], 2)',
            ),
            (
                "Your own model",
                "It also translates equations that you typed.",
                'pm.learn.debt("""\n    debt = 0.5, deficit = 0.01, i = 0.04, g = 0.05\n    Δdebt = (i - g) × debt + deficit\n'
                '""").python(years=30)',
            ),
        ],
        [("years", "how many years the loop runs. `pm.jobs()` takes `months`.")],
        ['In Python, `**` means "to the power of", and every multiplication needs a `*`.'],
        "Change the saving rate in the program to 0.3, and run it. Then check your answer with `pm.saving(k=1, s=0.3)`.",
    ),
}

TOOLS = {
    "data": Guide(
        "`pm.data()` loads tables of real countries. The numbers come from public databases, such as the World Bank and the Penn "
        "World Table. Many graphs of the library use them, and here you can use them yourself.",
        [
            ("Which tables are there?", "Without a name, you get the list.", "pm.data()"),
            (
                "One table",
                "Income (y) and tools (k) for each person in 148 countries.",
                'countries = pm.data("production")\ncountries.table()',
            ),
            (
                "Bars for some countries",
                "Unemployment, and the share of workers who work for themselves. **Predict:** do the countries with the lowest "
                "unemployment have many people who work for themselves?",
                'jobs = pm.data("jobs")\njobs.head(10).plot("unemployment", "self_employed")',
            ),
            (
                "Lines over the years",
                "The table `income` has one row for each country and year. This line keeps only one country.",
                'income = pm.data("income")\nincome[income.country == "Japan"].plot("income")',
            ),
            (
                "The highest and the lowest",
                "A table of the library is also a table of pandas, so all commands of pandas work.",
                'jobs.sort_values("unemployment", ascending=False).head(5).table()',
            ),
            (
                "Where do the numbers come from?",
                "Name the source when you show the data to others.",
                'countries.attrs["source"]',
            ),
        ],
        [("name", 'the name of a table, such as `"jobs"`. Without a name, you get the list of all tables.')],
        [
            "`.table()` shows the first 12 rows. `.table(every=1)` shows all.",
            "`.plot()` takes the names of the columns. `.columns` lists them.",
        ],
        'Choose another country in the line with `"Japan"`, and look at its income since 1950.',
    ),
    "table": Guide(
        "`pm.table()` makes a table of your own numbers, in the look of the library. The table of a model is something else: "
        "`pm.saving().table()`.",
        [
            (
                "A name and a number",
                "The curly brackets hold pairs: a name, and its number.",
                'pm.table({"Japan": 2.6, "Niger": 0.4}, title="Unemployment, percent")',
            ),
            (
                "Columns",
                "Each name has a list of numbers in square brackets.",
                'pm.table({"year": [1, 2, 3], "income": [100, 103, 107]})',
            ),
            (
                "Rows with their own numbers",
                "The years 1 and 2 are the rows. The gap and inflation are the columns.",
                'pm.table({"gap": {1: -2, 2: 0.7}, "inflation": {1: 1, 2: 1.3}})',
            ),
            (
                "Fewer or more decimals",
                "`decimals` says how many places stand after the point.",
                'pm.table({"one third": 1 / 3, "two thirds": 2 / 3}, decimals=4)',
            ),
            (
                "Results of two models",
                "You can put numbers of different models side by side.",
                'pm.table(\n    {\n        "saving 20 percent": pm.saving()["y*"],\n        "saving 30 percent": '
                'pm.saving(s=0.3)["y*"],\n    },\n    title="Income at rest",\n)',
            ),
        ],
        [
            (
                "numbers",
                "names with one number each, names with a list each, names with rows of their own, or a table of pandas",
            ),
            ("title", "the words above the table"),
            ("decimals", "how many places after the decimal point. Without it, the table chooses."),
        ],
        ['`pm.save(table, "numbers.tex")` writes the table for a printed text.'],
        'Make a table with the income of three countries that interest you. You find the numbers in `pm.data("production")`.',
    ),
    "save": Guide(
        "`pm.save()` writes a graph or a table into a file. A web page keeps the sliders, so you can send it to a friend who has "
        "no Python.",
        [
            (
                "A web page that keeps the sliders",
                "In Google Colab, open the folder at the left side to find the file. Then download it and open it in a browser.",
                'graph = pm.saving(k=1).plot()\npm.save(graph, "saving.html")',
            ),
            (
                "A table as a web page",
                "The same works for a table.",
                'pm.save(pm.saving(k=1).table(years=5), "years.html")',
            ),
            (
                "A table for LaTeX",
                "The file has the lines for a printed text.",
                'pm.save(pm.saving(k=1).table(), "saving.tex")',
            ),
            (
                "Look into the file",
                "These are its first lines.",
                'from pathlib import Path\n\nprint("\\n".join(Path("saving.tex").read_text(encoding="utf-8").splitlines()[:8]))',
            ),
        ],
        [
            ("graph", "a graph from `.plot()`, or a table from `.table()`"),
            ("file", "the name of the file. Its end says what you get: `.html`, `.tex`, `.pdf`, `.svg`, or `.png`."),
            ("height", "the height of a picture in inches: 3.6 without a number, and 5.6 for four linked graphs"),
        ],
        [
            'Pictures (`.pdf`, `.svg`, `.png`) need two more things: `pip install "pymacro101[print]"` and Google Chrome.',
            "A picture shows the graph as it is, and it has no sliders and no title.",
        ],
        "Save a graph with your own numbers, for example `pm.growth(2, 3).plot()`, and open the file.",
    ),
}

OWN = Learn(  # pm.learn.model
    """A = 2                 # productivity
s = 0.2               # saving rate
d = 0.1               # share of tools that wear out
k = 1                 # tools per person
y = A k^(1/3)         # income per person
Δk = s y - d k        # change in tools""",
    "s = 0.3",
    "People save more. In which year does income pass 4: earlier or later than before?",
    "Earlier. With 20 percent, income comes close to 4 and never passes it. With 30 percent, it passes 4 in year 14.",
    "",
    "",
)
