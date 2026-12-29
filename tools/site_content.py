"""The words of the website: the topics, the lessons, and the page of each model.

tools/build_site.py runs the code in this file and writes the pages. tools/check_site.py tests that no model, lesson,
function, or named graph is missing.
"""

from dataclasses import dataclass, field

SITE = "https://quarcs-lab.github.io/pymacro101"
REPO = "https://github.com/quarcs-lab/pymacro101"
COLAB = "https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks"
INSTALL = "pip install git+https://github.com/quarcs-lab/pymacro101"


@dataclass
class Topic:
    name: str
    icon: str  # a name of https://icons.getbootstrap.com
    question: str
    models: list[str]
    lessons: list[str]


TOPICS = [
    Topic(
        "First steps",
        "compass",
        "How does an economy work, and how do we measure it?",
        ["accounts"],
        [
            "start-here",
            "count-an-economy",
            "move-an-economy",
            "money-trade-and-the-world",
            "models-and-real-countries",
        ],
    ),
    Topic(
        "Growth in the long run",
        "graph-up-arrow",
        "Why are some countries rich, and can the others catch up?",
        ["production", "growth", "saving", "ideas"],
        ["try-the-production-model", "try-the-model-of-saving", "try-the-model-of-ideas", "boats-or-ideas"],
    ),
    Topic(
        "Jobs, money, and prices",
        "coin",
        "Why do people look for jobs, and why do prices rise?",
        ["jobs", "labor", "money", "loan", "budget"],
        ["try-the-model-of-jobs", "try-the-model-of-money"],
    ),
    Topic(
        "Good and bad years",
        "activity",
        "Why does output fall, and what can a central bank do?",
        ["cycle", "spending", "policy", "inflation", "shocks"],
        [
            "good-and-bad-years",
            "interest-rates-and-spending",
            "run-the-central-bank",
            "when-prices-speed-up",
            "when-a-shock-hits",
        ],
    ),
    Topic(
        "Government",
        "bank",
        "When does public debt come to rest, and who pays for it?",
        ["debt"],
        ["can-a-government-borrow-forever"],
    ),
    Topic(
        "Trade and currencies",
        "globe-americas",
        "What do countries sell to each other, and what is their money worth?",
        ["trade", "balance", "currency"],
        ["what-can-an-island-sell", "what-is-a-coin-worth"],
    ),
    Topic(
        "The whole economy",
        "diagram-3",
        "What happens when all parts move at the same time?",
        ["economy"],
        ["run-the-whole-economy"],
    ),
]


@dataclass
class Lesson:
    words: str  # one or two sentences for the card
    models: list[str]
    data: str = ""


LESSONS = {
    "start-here": Lesson(
        "The first lesson, for students who have never used Python: growth, bad years, prices, and trade.",
        ["growth", "cycle", "inflation", "trade"],
        "142 countries",
    ),
    "count-an-economy": Lesson(
        "What belongs to GDP, more goods or higher prices, and a first model of your own.",
        ["accounts"],
        "191 countries",
    ),
    "move-an-economy": Lesson(
        "Ten economies that you can move, from growth to public debt.",
        ["growth", "saving", "ideas", "jobs", "labor", "spending", "policy", "inflation", "shocks", "debt"],
    ),
    "money-trade-and-the-world": Lesson(
        "Six more economies: GDP, money, good and bad years, trade, the currency, and all together.",
        ["accounts", "money", "cycle", "trade", "currency", "economy"],
    ),
    "models-and-real-countries": Lesson(
        "Seven models beside the data of three public databases. Every graph has a list, so look for your own country.",
        ["growth", "saving", "accounts", "trade", "money", "currency", "cycle"],
        "Three databases",
    ),
    "try-the-production-model": Lesson(
        "Tools, people, and productivity become income. Which of them explains the gap between countries?",
        ["production"],
        "148 countries",
    ),
    "try-the-model-of-saving": Lesson(
        "A storm, a resting point, and the limit of saving. Do poor countries catch up?", ["saving"], "149 countries"
    ),
    "try-the-model-of-ideas": Lesson(
        "An idea can be used by everybody at the same time. What does this change for growth?",
        ["ideas", "saving", "growth"],
        "80 countries",
    ),
    "boats-or-ideas": Lesson(
        "One story in four linked graphs: a gift of tools, a gift of ideas, and the 40 years after them.", ["saving"]
    ),
    "try-the-model-of-jobs": Lesson(
        "A market for labor, and people who lose and find jobs month after month.", ["labor", "jobs"], "144 countries"
    ),
    "try-the-model-of-money": Lesson(
        "Money, prices, loans, and very high inflation. Who wins and who loses when prices rise?",
        ["money", "loan", "budget"],
        "90 countries",
    ),
    "good-and-bad-years": Lesson(
        "Output, its trend, and jobs. Learn to see a bad year before output falls.", ["cycle"], "127 countries"
    ),
    "interest-rates-and-spending": Lesson(
        "Choose projects, count the rounds of spending, and find out what fear can do.", ["spending"], "81 countries"
    ),
    "run-the-central-bank": Lesson(
        "Close a gap, arrive too late, and see what happens when your rate cannot go any lower.",
        ["policy"],
        "39 central banks",
    ),
    "when-prices-speed-up": Lesson(
        "Firms, memory, trust, and the cost of lower inflation, with the wave of 2022.", ["inflation"], "117 countries"
    ),
    "when-a-shock-hits": Lesson(
        "Demand shocks, price shocks, the rule of a central bank, and trust, with the years 2008 and 2009.",
        ["shocks", "policy"],
        "120 countries",
    ),
    "can-a-government-borrow-forever": Lesson(
        "Interest against growth, nervous lenders, and the question who pays.", ["debt"], "191 countries"
    ),
    "what-can-an-island-sell": Lesson(
        "What to sell, who wins and who loses, and what a trade deficit means.", ["trade", "balance"], "143 countries"
    ),
    "what-is-a-coin-worth": Lesson(
        "Exchange rates, fixed and flexible currencies, and currency crises.", ["currency"], "178 countries"
    ),
    "run-the-whole-economy": Lesson(
        "One shock on its way through the island, a crisis of banks, 20 years as the central bank, and a final project.",
        ["economy"],
        "114 real crises",
    ),
}


@dataclass
class Page:
    """The page of one model. Each graph is a heading, a few words, and the code that draws it."""

    title: str
    question: str
    idea: str
    graphs: list[tuple[str, str, str]]
    real: list[tuple[str, str, str]] = field(default_factory=list)
    numbers: str = ""  # the model whose equations and numbers the page shows, when it is not the usual one


MODELS = {
    "accounts": Page(
        "GDP and its parts",
        "What does a whole country make, and who buys it?",
        """Gross domestic product (GDP) is the value of all final goods and services that a country makes in one year. Somebody buys each of these things. So we can count GDP by its buyers: families (C), firms (I), the government (G), and other countries (exports minus imports).

The model is one sum. It is still easy to make a mistake with it, and the graphs below show the most common ones.""",
        [
            (
                "Who buys what the island makes?",
                "Each bar is one group of buyers. An import is also a part of C, I, or G, so the sum takes it away again. A machine from another country leaves GDP as it is.",
                "pm.accounts().plot()",
            ),
            (
                "More goods, or only higher prices?",
                "GDP in coins rises when prices rise, although nobody has more. This graph separates the two.",
                'pm.accounts().plot("prices")',
            ),
            (
                "What belongs to GDP?",
                "A small game. Eleven things happened on the island this year. Tick the ones that count.",
                'pm.accounts().plot("counts")',
            ),
        ],
        [
            (
                "The parts of GDP in a real country",
                "The parts are in percent of GDP. The list below the graph opens another country.",
                'pm.accounts(country="Bolivia").plot()',
            ),
            (
                "The same parts since 1980",
                "Do people really consume the same share every year? The graph has a rule about C that you can test.",
                'pm.accounts(country="China").plot("years")',
            ),
            (
                "More goods, or higher prices, year by year",
                "The growth of GDP in money, split into more goods and higher prices.",
                'pm.accounts(country="Germany").plot("prices")',
            ),
            (
                "What does an income buy at home?",
                "The same income buys more in a country with low prices. Each point is one country.",
                'pm.accounts().plot("world", country="India")',
            ),
        ],
    ),
    "production": Page(
        "The production model",
        "Why are some countries richer than others?",
        """People work with tools. More tools for each person bring more income, but each new tool adds less than the one before. Productivity (A) stands for everything else: ideas, skills, and good rules.

So a country can be poor for two reasons. It has few tools, or it uses them less well. The model tells you how much each reason matters.""",
        [
            (
                "Income per person",
                "The slider k moves the point along the curve. The slider A moves the whole curve.",
                "pm.production(A=2, k=8).plot()",
            ),
            (
                "Who earns the output?",
                "Tools earn one third, and people earn two thirds. Try to change these shares.",
                'pm.production(A=2, k=8).plot("shares")',
            ),
            (
                "The output of a whole economy",
                "With K tools and L people, you see the output of the whole island and not of one person.",
                'pm.production(A=2, K=800, L=100).plot("output")',
            ),
            (
                "What does each further tool add?",
                "The next tool helps less than the one before. Economists call this a diminishing marginal product.",
                'pm.production(A=2, K=800, L=100).plot("extra")',
            ),
            (
                "The rent of a tool and the wage of a person",
                "Two markets set two prices. More tools make tools cheap and work valuable.",
                'pm.production(A=2, K=800, L=100).plot("markets")',
            ),
        ],
        [
            (
                "Two real countries",
                "Income and tools are shares of the United States. Is the gap a gap in tools, or in productivity?",
                'pm.production(country="United States", other="India").plot()',
            ),
            (
                "All countries at once",
                "The model gives every country the productivity of the United States. Most points lie above the line: the model predicts a higher income than the country has. So tools alone do not explain the gap.",
                'pm.production().plot("world")',
            ),
        ],
    ),
    "growth": Page(
        "Two islands that grow",
        "Is one percent a small difference?",
        """Two islands start with nearly the same income. One grows by 1 percent a year and the other one by 3 percent. In one year, you hardly see it. After 60 years, one of them is more than three times as rich.

This is compound growth: the growth of this year grows again next year.""",
        [
            (
                "Two growth rates, sixty years",
                "Move the slider of the second island, and read the sentence above the graph.",
                "pm.growth(1, 3).plot()",
            ),
            (
                "Two jobs with different wages",
                "Compound growth also works for wages. Names and a different start turn the islands into two job offers.",
                'pm.growth(2, 1, start=120, years=40, names=["Job A", "Job B"]).plot()',
            ),
            (
                "Say first what you expect",
                "The graph shows your prediction beside the answer.",
                "pm.growth(1, 3).predict(gap=2)",
            ),
        ],
        [
            (
                "Two real countries since 1870",
                "Look for the steady growth that leads from the first year to the last one. The real line is not steady at all.",
                'pm.growth(country="South Korea", other="Ghana").plot()',
            ),
            (
                "Who became rich since 1950?",
                "Press **Play**, and follow one country.",
                'pm.growth().plot("world", country="Japan")',
            ),
        ],
    ),
    "saving": Page(
        "The model of saving",
        "Can a poor island catch up?",
        """People save a part of their income and make new tools with it. At the same time, old tools wear out. While the island has few tools, the new ones win, and income grows. Later, more and more new tools only replace worn ones.

So the island comes to rest. Many books call this resting point the *steady state*, and the model the *Solow model*. More saving moves the resting point up, but growth still ends there.""",
        [
            (
                "Saving, wear, and the resting point",
                "The island lost most of its tools in a storm. Press **Play**, and watch the distance between the two lines.",
                "pm.saving(k=1).plot()",
            ),
            (
                "Income over the years",
                "The same story over time. Growth is fast at first, and then it fades.",
                'pm.saving(k=1).plot("path")',
            ),
            (
                "Is more saving always better?",
                "People can consume only what they do not save. One saving rate gives the highest consumption at rest.",
                'pm.saving().plot("rest")',
            ),
            (
                "People save more",
                "An experiment keeps the start in the graph, so you can compare.",
                "pm.saving().change(s=0.3).plot()",
            ),
            (
                "Which gift lasts: boats or ideas?",
                "One island gets eight times as many tools, and one gets better ideas. Four linked graphs follow both for 40 years.",
                'pm.saving().plot("gifts")',
            ),
            (
                "Two islands side by side",
                "Which island grows faster: the one that lost its tools, or the one that saves more?",
                'pm.saving(k=1).compare(pm.saving(s=0.3, name="Mainland")).plot()',
            ),
        ],
        [
            (
                "Do poor countries catch up?",
                "Look at all countries first, and then only at the orange ones. The two answers are different.",
                'pm.saving().plot("world")',
            ),
        ],
    ),
    "ideas": Page(
        "The model of ideas",
        "Can growth go on forever?",
        """Only one person can use a tool at a time, but everybody can use the same idea at once. So new ideas make everybody more productive, and growth does not have to end.

Ideas have a price. People who do research do not make goods in that time. More research means less income today and more income later. Many books call this the *Romer model*.

In the first model of Paul Romer, old ideas also help to find new ones, so more research makes growth faster forever. This version goes back to Charles Jones (1995).""",
        [
            (
                "More people do research",
                "Move **share**. Income falls today. When does the new path pass the old one?",
                "pm.ideas().plot()",
            ),
            (
                "How many people should do research?",
                "The best share for this year is not the best one for the long run.",
                'pm.ideas().plot("share")',
            ),
            (
                "Growth that goes on, beside growth that fades",
                "One island has new ideas, and the other one has only new tools.",
                "pm.ideas().compare(pm.saving(k=1)).plot()",
            ),
        ],
        [
            (
                "Researchers, income, and growth",
                "Countries with many researchers are rich. Did they also grow faster?",
                'pm.ideas().plot("world")',
            ),
        ],
    ),
    "jobs": Page(
        "The model of jobs",
        "Why is somebody always looking for a job?",
        """Every month, some workers lose their job, and some people without a job find one. When both groups are equally large, the unemployment rate stands still. It stops above zero, because people keep moving between jobs.

The rate at which it stops is the *natural rate of unemployment*. It depends on how fast people lose jobs and how fast they find them.""",
        [
            (
                "Unemployment, month by month",
                "The rate goes to 5 percent and not to zero. Make s and f half as large. What changes, and for whom?",
                "pm.jobs().plot()",
            ),
            (
                "Why does it stop above zero?",
                "The two lines count jobs lost and jobs found. They cross at the resting point.",
                'pm.jobs().plot("diagram")',
            ),
        ],
        [
            (
                "Two real countries since 1991",
                "Real unemployment moves in waves. Around which level?",
                'pm.jobs(country="Spain", other="Japan").plot()',
            ),
            (
                "Unemployment and income",
                "Do rich countries have less unemployment? In poor countries, many people work for themselves.",
                'pm.jobs().plot("world")',
            ),
        ],
    ),
    "labor": Page(
        "The market for labor",
        "Who pays for a bad year?",
        """Firms want fewer workers when the wage is high, and more people want to work. The wage settles where both numbers are equal.

In a bad year, firms need fewer people. If the wage can fall, some people stop working, and the others earn less. But everybody who still wants a job at the lower wage has one. If a law or a contract holds the wage up, some people earn as much as before, and more people lose their job.

In this model, all firms are small. A large firm that sets the wage itself can react in another way, and economists still debate how many jobs a lowest wage costs.""",
        [
            (
                "Demand and supply",
                "Move the demand to the left. Then set the lowest wage, **floor**.",
                "pm.labor().plot()",
            ),
            (
                "A wage that moves",
                "Demand falls, and the wage falls too.",
                "pm.labor().change(demand=170).plot()",
            ),
            (
                "A wage that cannot fall",
                "The same bad year with a lowest wage. The gap between the two lines is the number of people without a job.",
                "pm.labor(floor=6).change(demand=170).plot()",
            ),
            (
                "Both markets side by side",
                "One slider moves both markets.",
                """moves = pm.labor(name="The wage moves").change(demand=170)
stays = pm.labor(floor=6, name="The wage stays").change(demand=170)
moves.compare(stays).plot()""",
            ),
        ],
    ),
    "money": Page(
        "Money and prices",
        "Who makes prices rise?",
        """When there are more coins and not more goods, each coin buys less. The model writes this as M V = P Y: the coins, times how often each one is spent, are equal to the prices times the goods.

Over many years, prices rise when money grows faster than output. The model says less about a single year, because people can spend their money faster or slower.""",
        [
            (
                "Money, output, and prices",
                "Which growth of money keeps prices still? Move it until the black line is flat.",
                "pm.money().plot()",
            ),
            (
                "Say first what you expect",
                "Money grows by 10 percent and output by 3 percent. What do prices do?",
                "pm.money(money=10, output=3).predict(π=7)",
            ),
        ],
        [
            (
                "A country with very high inflation",
                "In 1985, prices in Bolivia rose by 11,750 percent. Press **Play**.",
                'pm.money(country="Bolivia").plot()',
            ),
            (
                "Two countries",
                "The same graph with a second country.",
                'pm.money(country="Bolivia", other="Brazil").plot()',
            ),
            (
                "Do prices follow money everywhere?",
                "In one year, the points are far from the line. Press **Play**, so that the average covers more years.",
                'pm.money().plot("world")',
            ),
        ],
    ),
    "loan": Page(
        "A loan and its real interest rate",
        "What does a loan really pay?",
        """A lender gives 100 coins and gets 104 coins back. Did the lender win 4 percent? Only if prices stayed the same. The *real* interest rate counts in goods and not in coins.

Lender and borrower agree on a rate before they know the inflation. When prices rise by surprise, the borrower wins and the lender loses.""",
        [
            (
                "One loan, in coins and in goods",
                "Prices rise by surprise: move π to 7. Who is happy at the end of the year?",
                "pm.loan().plot()",
            ),
            (
                "Both sides expected it",
                "High inflation hurts nobody here, because the nominal rate already contains it.",
                "pm.loan(expected=7, inflation=7).plot()",
            ),
        ],
        [
            (
                "Savings in a real bank",
                "Press **Play**. In which years do savers lose?",
                'pm.loan(country="Türkiye").plot()',
            ),
            (
                "Interest and inflation in twelve countries",
                "Do banks pay more where prices rise faster? And do they pay enough?",
                'pm.loan().plot("world")',
            ),
        ],
    ),
    "budget": Page(
        "A government that pays with new coins",
        "Why would anybody make too much money?",
        """A government can pay with taxes, with loans, or with new coins. New coins look free, because nobody gets a tax bill. But prices rise, and every coin in every pocket loses value.

So new coins are a tax too. Economists call it the *inflation tax*.""",
        [
            (
                "New coins and inflation",
                "Taxes bring in less: move T down. How fast do prices rise?",
                "pm.budget().plot()",
            ),
            (
                "Another country lends the missing part",
                "With a loan, the government needs no new coins this year.",
                "pm.budget(loans=5).plot()",
            ),
            (
                "Taxes fall",
                "The experiment keeps the start in the graph.",
                "pm.budget().change(T=10).plot()",
            ),
        ],
    ),
    "cycle": Page(
        "Good years and bad years",
        "What is a bad year?",
        """Output usually grows a little every year. This is its trend. In a bad year, output is below the trend. The distance between them is the *output gap*.

Output can grow and still be too low. So a year can be bad although output does not fall, and more people look for a job.""",
        [
            (
                "Output and its trend",
                "Output is still higher than in year 0. Why do more people look for a job?",
                "pm.cycle().plot()",
            ),
            (
                "A slump of three years",
                "A list gives each year a gap of its own.",
                "pm.cycle(x=[-2, -4, -2]).plot()",
            ),
            (
                "A map of the short run",
                "The way from the interest rate to jobs and prices. Move **i**, and see which numbers change.",
                'pm.cycle().plot("map")',
            ),
        ],
        [
            (
                "A trend that you can bend",
                "Nobody can see the trend. It is a guess. Which bad years stay bad with every trend?",
                'pm.cycle(country="Spain").plot()',
            ),
            (
                "What did people know in 2007?",
                "The same country with data that end in 2007.",
                'pm.cycle(country="Spain", until=2007).plot()',
            ),
            (
                "Does a bad year cost the same number of jobs everywhere?",
                "Many books use a rule: output that is 2 percent below its trend brings 1 point more unemployment. Test it.",
                'pm.cycle(country="Spain").plot("jobs")',
            ),
            (
                "In which years did output fall?",
                "The bars count countries. The blue years are those of the country that you choose.",
                'pm.cycle().plot("world", country="Bolivia")',
            ),
            (
                "In which years was output below its trend?",
                "There are many more of these years, because growth hides them.",
                'pm.cycle().plot("gaps", country="Egypt")',
            ),
            (
                "Growth and the gap in one year",
                "Each point is one country in one year. Some countries grew and still had a bad year.",
                'pm.cycle().plot("shock", country="Peru")',
            ),
            (
                "Your own numbers",
                "Any list of numbers works, one for each year.",
                "pm.cycle(output=[100, 103, 107, 104, 105, 110]).plot()",
            ),
        ],
    ),
    "spending": Page(
        "Interest rates and spending",
        "How does a higher interest rate reach the harbor?",
        """A higher real interest rate makes loans expensive. Some projects are no longer worth it, so firms buy fewer tools. The people who would have made these tools earn less and also spend less. The news travels in rounds.

At the end, output is lower. Other books call this line of spending the *IS curve*.""",
        [
            (
                "The line of spending",
                "The rate R moves the point along the line. The shock **a** moves the whole line.",
                "pm.spending().plot()",
            ),
            (
                "Which projects are worth a loan?",
                "Each bar is a project. When the rate rises, the weakest projects stop first.",
                'pm.spending().plot("projects")',
            ),
            (
                "Rounds of spending",
                "A first change of 1 becomes a larger one, because each person passes a part of it on.",
                'pm.spending(first=-1, share=0.5).plot("rounds")',
            ),
            (
                "Who buys less?",
                "The same gap can come from firms or from families. The bars show the difference.",
                'pm.spending(R=3).plot("parts")',
            ),
            (
                "Saving and new tools",
                "Output changes until saving leaves just as much as firms want for new tools.",
                'pm.spending().plot("saving")',
            ),
            (
                "Several years, and what their data hide",
                "A visitor who sees only the points says that interest rates do nothing. Why is the visitor wrong?",
                'pm.spending(R=[2, 3, 1], a=[0, 0, -4]).plot("years")',
            ),
        ],
        [
            (
                "Investment and consumption in a real country",
                "Which of the two falls more in a bad year? Both lines are estimates, made with the price of all output.",
                'pm.spending(country="Spain").plot()',
            ),
            (
                "One year in 81 countries",
                "In countries below the line, investment did worse than consumption, by our estimates.",
                'pm.spending().plot("world", country="Spain")',
            ),
            (
                "Interest rates and investment",
                "The data of 11 countries. Be careful: a link is not yet a cause.",
                'pm.spending().plot("rates", country="Kenya")',
            ),
        ],
    ),
    "policy": Page(
        "The central bank",
        "Which interest rate closes the gap?",
        """The central bank sets one number, its interest rate. A lower rate makes loans cheap, so people and firms buy more, and output rises.

The bank has limits. It sees the economy late, its help needs time, and its rate stops at zero.""",
        [
            (
                "The bank meets the line of spending",
                "People lose confidence: move **a** to −2. Then find the rate that brings output back.",
                "pm.policy().plot()",
            ),
            (
                "Does a high rate mean a strict bank?",
                "A rate of 9 percent can be mild when prices rise by 7 percent. The bar splits the rate into its two parts.",
                'pm.policy(i=9, inflation=7).plot("strict")',
            ),
            (
                "Who fills the gap?",
                "Families buy less. The bank can close the gap, but other buyers fill it.",
                'pm.policy(a=-2, i=3).plot("parts")',
            ),
            (
                "Help that comes too late",
                "Help that arrives after the shock makes a new gap. Would it be better to do nothing?",
                'pm.policy(a=-2).plot("late")',
            ),
            (
                "How much can the bank undo?",
                "The rate cannot go below zero, so there is a largest shock that the bank can undo.",
                'pm.policy(a=-10).plot("room")',
            ),
            (
                "Worried banks",
                "In a crisis, banks ask for extra interest. The builder pays more, although the rate of the central bank is the same.",
                "pm.policy(premium=2).plot()",
            ),
        ],
        [
            (
                "A real central bank",
                "What did the bank do in the gray years?",
                'pm.policy(country="Brazil").plot()',
            ),
            (
                "A real bank beside a simple rule",
                "The rule knows only inflation, this year and last year. When did the bank do something else?",
                'pm.policy(country="Chile").plot("rule")',
            ),
            (
                "39 central banks in the bad year of 2020",
                "Which banks lowered their rates, and which ones had no room left?",
                'pm.policy().plot("world", country="Peru")',
            ),
        ],
    ),
    "inflation": Page(
        "Inflation, year by year",
        "Why do prices speed up?",
        """Firms raise their prices for three reasons. They expect other prices to rise, they have more orders than usual, or something became expensive for them, such as fuel.

What people expect matters most. If they expect the inflation of last year, one busy year stays in the prices for a long time. If they trust the central bank, inflation goes back by itself. Other books call this line the *Phillips curve*.""",
        [
            (
                "Inflation over the years",
                "This year is busy: move **x** to 2. How high is inflation in year 5, long after the gap is closed?",
                "pm.inflation().plot()",
            ),
            (
                "The line of prices",
                "Which slider moves the point, and which one moves the whole line?",
                'pm.inflation().plot("curve")',
            ),
            (
                "The line moves one year later",
                "A gap works twice. This year it moves the point, and next year it moves the line.",
                'pm.inflation(x=-2).plot("lines")',
            ),
            (
                "Two kinds of firms",
                "Some firms watch their orders, and the others follow the other prices. Inflation is the average.",
                'pm.inflation().plot("firms")',
            ),
            (
                "Memory and trust",
                "Both islands have the same shock. Only one of them forgets it.",
                'pm.inflation(e=2).plot("trust")',
            ),
            (
                "A busy year every year",
                "Can an island produce more than normal forever? It can try, but prices rise faster and faster.",
                'pm.inflation().plot("busy")',
            ),
            (
                "The rate on the way down",
                "The bank first goes up with its rate, and then it can follow inflation down.",
                'pm.inflation(start=6).plot("rate")',
            ),
            (
                "A fast plan and a slow plan",
                "The plans look very different. Why is the cumulative shortfall, the sum of all gaps, the same?",
                'pm.inflation(start=6).plot("plans")',
            ),
        ],
        [
            (
                "The price of the same basket since 1999",
                "Look for the steady inflation that leads from the first price to the last one.",
                'pm.inflation(country="Egypt", other="Japan").plot()',
            ),
            (
                "The wave of 2022",
                "One country, and the country in the middle of 117.",
                'pm.inflation(country="Chile").plot("wave")',
            ),
            (
                "The line of prices in the data",
                "Does inflation rise in good years? Move the slider until the line fits the points.",
                'pm.inflation(country="Canada").plot("world")',
            ),
        ],
    ),
    "shocks": Page(
        "Demand and supply together",
        "What happens when a shock hits an island?",
        """There are two kinds of bad news. In a demand shock, people buy less, so output and inflation fall together. In a price shock, something such as fuel becomes expensive, so inflation rises while output falls.

The central bank can fight the first one without a problem. The second one gives it a choice between two goals. Other books call this the *AS/AD model*.""",
        [
            (
                "Two lines, year after year",
                "Fuel becomes expensive: move **e** to 3, and press **Play**. How does the island come back?",
                "pm.shocks().plot()",
            ),
            (
                "The same story over time",
                "Inflation and the output gap, one below the other.",
                'pm.shocks(e=3).plot("path")',
            ),
            (
                "The gap and inflation in one picture",
                "Each point is one year. The island does not go back on the way on which it came.",
                'pm.shocks(a=-3, years=3).plot("loop")',
            ),
            (
                "The rate of the bank in each year",
                "The rate still rises after the shock is over. A box to tick stops it at zero.",
                'pm.shocks(e=3).plot("rate")',
            ),
            (
                "The rule of the bank",
                "The rate that the bank wants for each inflation. What happens when it answers too little?",
                'pm.shocks(m=2).plot("rule")',
            ),
            (
                "A patient bank and a strict bank",
                "The first year is very different. The sum of all years is not.",
                'pm.shocks(e=3).plot("banks")',
            ),
            (
                "What trust is worth",
                "The cumulative shortfall, the sum of all gaps, after the same shock, with memory and with trust.",
                'pm.shocks(e=3).plot("trust")',
            ),
            (
                "A lower target",
                "The bank wants less inflation than before. The start stays in the graph.",
                "pm.shocks(target=5, start=5).change(target=2).plot()",
            ),
        ],
        [
            (
                "Which shock does a real year look like?",
                "How the gap and inflation changed in each country. Move the year to 2009, and compare it with 2008.",
                'pm.shocks().plot("world", country="Chile")',
            ),
        ],
    ),
    "debt": Page(
        "Public debt",
        "Can a government borrow forever?",
        """A government that borrows every year can still have a steady debt. What counts is the debt compared with the output of the country. Interest makes this number larger, and growth makes it smaller.

When output grows faster than the interest rate, the debt comes closer and closer to a rest. When the interest rate is higher, it can grow without end. And when lenders become nervous, a debt that was safe can tip over.

The rates of this model are parts of one, because they multiply the debt: 0.04 is 4 percent.""",
        [
            (
                "Does the debt grow without end?",
                "Move **i** above **g**. What happens to the debt?",
                "pm.debt().plot()",
            ),
            (
                "Three forces in one year",
                "Interest, growth, and new borrowing. Which of them becomes stronger when the debt doubles?",
                'pm.debt(i=0.06).plot("forces")',
            ),
            (
                "The same budget and different debts",
                "Do the two paths come closer to each other, or do they move apart?",
                'pm.debt().plot("starts")',
            ),
            (
                "Nervous lenders",
                "Lenders ask for more when the debt is higher. The debt that came closer to a rest now climbs without end. Move **fear** down until a tipping point appears.",
                'pm.debt().plot("lenders")',
            ),
            (
                "The coins of one year",
                "Where they come from, and where they go. Both columns are equally high.",
                'pm.debt().plot("budget")',
            ),
            (
                "Two pictures of the same debt",
                "In units, the debt looks frightening. As a share of output, it looks calm.",
                'pm.debt().plot("units")',
            ),
            (
                "A gift that becomes a tax",
                "The government gives money today and borrows it. Who pays, and when?",
                'pm.debt().plot("gift")',
            ),
        ],
        [
            (
                "The debt of real governments",
                "In which years do the lines jump?",
                'pm.debt(country="Ireland", other="Kenya").plot()',
            ),
            (
                "One country beside rich and poor countries",
                "The other lines are the countries in the middle of each income group.",
                'pm.debt(country="Kenya").plot("groups")',
            ),
            (
                "Who pays the most for the debt?",
                "Two governments can have the same debt and very different bills.",
                'pm.debt().plot("world", country="Ghana")',
            ),
        ],
    ),
    "trade": Page(
        "Fish and shoes",
        "What can a small island sell?",
        """A worker of Mainland catches more fish *and* makes more shoes than a worker of Islandia. So why should Mainland buy anything from the island?

The answer is the cost at home. For one pair of shoes, Islandia gives up more fish than Mainland does. So each country sells what costs it less, and both can have more than alone. This is *comparative advantage*.""",
        [
            (
                "Can both have more than alone?",
                "At the first price, nobody trades. Move the price **p** until both countries win.",
                "pm.trade().plot()",
            ),
            (
                "Between which prices do they trade?",
                "The graph shows how much each country wins at every price.",
                'pm.trade(p=3).plot("limits")',
            ),
            (
                "The same workers in other jobs",
                "Nobody works more, and still the world can have more fish and more shoes.",
                'pm.trade(n=6, m=1).plot("workers")',
            ),
            (
                "Who wins, and who loses?",
                "A country can win while some of its people lose. A slider adds a tariff.",
                'pm.trade(p=3).plot("winners")',
            ),
        ],
        [
            (
                "Exports and imports of a real country",
                "In which years does the country buy more than it sells?",
                'pm.trade(country="Kenya").plot()',
            ),
            (
                "Who sells more than it buys?",
                "Exports and imports of 143 countries, in percent of GDP.",
                'pm.trade().plot("world", country="Kenya")',
            ),
        ],
    ),
    "balance": Page(
        "The trade balance",
        "Is a trade deficit good or bad?",
        """A country can use its savings for new tools at home, or give goods to other countries. So the trade balance is what is left: NX = S − I.

A deficit means that the country uses more goods than it makes. This can be a new fleet that pays for itself, or a feast. The number alone does not tell you which.""",
        [
            (
                "Saving, new tools, and trade",
                "Build a fleet: move **I** to 175. Then put it back, and give a feast: move **C** to 455.",
                "pm.balance().plot()",
            ),
            (
                "Where do the savings go?",
                "Both columns are always equally high.",
                'pm.balance().plot("uses")',
            ),
            (
                "A tariff, and why the deficit can stay",
                "A tariff keeps imports away. Does the balance change? Find the slider that really changes it.",
                'pm.balance(I=175).plot("tariff")',
            ),
            (
                "Goods now, goods later",
                "What a country owes or owns abroad over ten years, and how it pays a loan back.",
                'pm.balance(I=175).plot("loan")',
            ),
        ],
        [
            (
                "Saving and investment of a real country",
                "In which years did Norway use goods of others, and in which years did it give goods away?",
                'pm.balance(country="Norway").plot()',
            ),
            (
                "Who saves more than it invests?",
                "The same two numbers for 143 countries.",
                'pm.balance().plot("world", country="India")',
            ),
        ],
    ),
    "currency": Page(
        "What a coin is worth",
        "What pulls at a currency, and what does it cost to fix it?",
        """People on the island pay with coins, and people abroad pay with notes. Over many years, a coin follows prices: when prices at home double, a coin buys half as many notes. From one morning to the next, interest rates pull at it.

A country can fix its coin. Then it has to give something up. It can have two of three goals: a steady coin, an open border, and its own interest rate.""",
        [
            (
                "The coin and the interest rate abroad",
                "Two boxes fix the coin and open the border. Move the rate abroad to 5, and then let the coin move.",
                "pm.currency().plot()",
            ),
            (
                "What is a coin worth in the long run?",
                "All prices on the island double: move **P** to 4.",
                'pm.currency(fixed=False).plot("prices")',
            ),
            (
                "Fish travels, and a haircut does not",
                "Why life is cheap where workers have few tools.",
                'pm.currency().plot("haircut")',
            ),
            (
                "A coin that jumps in one morning",
                "The rate abroad rises. The coin falls at once, and then it climbs back.",
                'pm.currency().plot("jump")',
            ),
            (
                "The same news, twice",
                "One island with a flexible coin, and one with a fixed coin.",
                'pm.currency().plot("choice")',
            ),
            (
                "A second way for the interest rate",
                "When the coin moves, a higher rate also reaches the people who sell abroad.",
                'pm.currency().plot("ways")',
            ),
            (
                "The years after high interest rates abroad",
                "Good years come first, and then they send a bill.",
                'pm.currency().plot("bill")',
            ),
            (
                "Three goals, and only two of them",
                "Tick two boxes, and see what happens to the third goal. Economists call this the *trilemma*.",
                'pm.currency().plot("goals")',
            ),
            (
                "A box of notes that looks full",
                "The bank defends its coin with notes. Is a full box a sign that the coin is safe?",
                'pm.currency().plot("box")',
            ),
            (
                "Debt in the money of others",
                "The coin loses half of its value. What happens to a debt in notes?",
                'pm.currency().plot("debt")',
            ),
        ],
        [
            (
                "The money of real countries",
                "What each currency was worth in dollars, compared with the first year.",
                'pm.currency(country="Japan", other="Mexico").plot()',
            ),
            (
                "How high are prices?",
                "The prices of all output in a country, compared with those of the United States.",
                'pm.currency(country="Japan").plot("prices")',
            ),
            (
                "Do currencies follow prices?",
                "Press **Play**, so that the average covers more years. The points come closer to the line.",
                'pm.currency().plot("world", country="Mexico")',
            ),
        ],
    ),
    "economy": Page(
        "The whole economy",
        "What happens when all parts move at the same time?",
        """This model joins the others. Tools and ideas decide where the path of the island goes. Shocks push output away from it, and the central bank answers. A bad year also leaves a small mark on the path, because firms make fewer tools in it.

Here you can also play. You are the central bank for 20 years, and nobody tells you which news comes next.""",
        [
            (
                "Output and its path over 40 years",
                "The left side shows the island. The right side shows how far it is from the same island without your change.",
                "pm.economy(e=3).plot()",
            ),
            (
                "One year in nine boxes",
                "Each part hands a number to the next one. How many boxes change when fuel becomes expensive?",
                'pm.economy(e=3).plot("map")',
            ),
            (
                "Inflation and the output gap",
                "Which shock moves both lines in the same direction, and which one pulls them apart?",
                'pm.economy(e=3).plot("prices")',
            ),
            (
                "When a bank loses money",
                "The books of all banks. A small loss takes a large part of the money of the owners.",
                'pm.economy().plot("banks")',
            ),
            (
                "A crisis of banks",
                "Help can come early or late, and the rate stops at zero.",
                'pm.economy().plot("crisis")',
            ),
            (
                "Play: you are the central bank",
                "News arrives each year. Choose a rate, and see how you do beside a simple rule. The number 7 always brings the same surprises, so a class can play one game.",
                'pm.economy(surprises=7).plot("game")',
            ),
            (
                "Is there a perfect player?",
                "The line joins careful players. Put in your own result.",
                'pm.economy(surprises=7).plot("players")',
            ),
            (
                "A plan for 20 years",
                "More tools, lower taxes, or a strict bank. Which results get better, and which ones get worse?",
                'pm.economy(surprises=7).plot("plans")',
            ),
        ],
        [
            (
                "What happened after 114 real crises",
                "Does output come back to its old path?",
                'pm.economy().plot("world", country="Thailand")',
            ),
            (
                "The island beside a real country",
                "Which shock hit South Korea in 1998, and how large was it?",
                'pm.economy(country="South Korea", since=1998, a=-7, premium=4).plot()',
            ),
        ],
    ),
}

# The live graphs and tables of the pages that are written by hand: {{< include _live/NAME.md >}}
LIVE = {
    "home-facts": 'pm.facts.inflation(["Bolivia", "Japan", "United States"], since=1995).plot()',
    "facts-group": 'pm.facts.inflation("OECD", country="Japan", since=1990).plot()',
    "facts-wrong": 'try:\n    pm.facts.inflation("Boliva")\nexcept ValueError as problem:\n    print(problem)',
    "facts-year": 'pm.facts.unemployment_rate(["Bolivia", "Japan", "Spain", "United States"], year=[2010, 2020]).plot()',
    "facts-log": 'pm.facts.income_per_person(["South Korea", "United States"], form="log", since=1950).plot()',
    "facts-relative": 'pm.facts.income_per_person(["South Korea", "Bolivia"], form="relative", since=1950).plot()',
    "facts-measure": 'pm.facts.parts_of_output("Japan", measure=["investment", "government"]).plot()',
    "facts-by": 'pm.facts.inflation("all", by="region", since=1990).plot()',
    "facts-table": 'debt = pm.facts.government_debt_ratio(["Bolivia", "Chile"], since=2000)\ndebt.table()',
    "facts-compare": 'pm.facts.inflation("Bolivia", since=2000).compare(pm.facts.inflation("Peru", since=2000))',
    "facts-own": 'my_table = {\n    "year": [2019, 2020, 2021, 2022, 2023],\n    "inflation": [1.8, 0.9, 0.7, 1.7, 2.6],\n}\npm.facts.inflation(country="My country", data=my_table).plot()',
    "home": "pm.saving(k=1).plot()",
    "home-steps": '''islandia = pm.learn.saving("""
    A = 2              # productivity
    s = 0.2            # saving rate
    d = 0.1            # depreciation rate
    k = 1              # tools per person
    y = A k^(1/3)      # income per person
    Δk = s y - d k     # change in tools
""")

islandia.steps()''',
    "home-simulate": "pm.saving(k=1).simulate(years=5).table()",
    "game": 'pm.economy(surprises=7).plot("game")',
    "data": "pm.data().table(every=1)",
    "data-use": """jobs = pm.data("jobs")
jobs.head(10).plot("unemployment", "self_employed")""",
    "own-model": '''economy = pm.learn.model("""
    A = 2                 # productivity
    s = 0.2               # saving rate
    d = 0.1               # depreciation rate
    k = 1                 # tools per person
    y = A k^(1/3)         # income per person
    Δk = s y - d k        # change in tools
""")

economy.plot(x="k", y=["s y", "d k"])''',
    "unknown": '''pm.learn.model("""
    M = 100               # coins
    V = 4                 # how often each coin is spent
    Y = 200               # goods
    P = ?                 # price
    M V = P Y
""").steps()''',
}

# Graphs of the book Macro 102. tests/test_macro102.py compares their numbers with the book.
MACRO102 = [
    (
        "Chapter 4: A model of production",
        "Figure 4.1",
        "More machines",
        'pm.production(A=1, K=8, L=64).plot(x="K", y="Y")',
    ),
    (
        "Chapter 4: A model of production",
        "Figure 4.2",
        "The rent and the wage",
        'pm.production(A=1, K=1, L=1).plot("markets")',
    ),
    ("Chapter 5: The Solow growth model", "Figure 5.1", "The Solow diagram", "pm.saving(A=1, s=0.4, k=2.7).plot()"),
    ("Chapter 5: The Solow growth model", "Figure 5.2", "Saving and consumption", 'pm.saving(A=1, s=0.4).plot("rest")'),
    (
        "Chapter 5: The Solow growth model",
        "Figures 5.4 and 5.5",
        "More saving",
        "pm.saving(A=1, s=0.4).change(s=0.6).plot()",
    ),
    (
        "Chapter 5: The Solow growth model",
        "Figures 5.6 and 5.7",
        "Machines wear out faster",
        "pm.saving(A=1, s=0.4).change(d=0.15).plot()",
    ),
    (
        "Chapter 5: The Solow growth model",
        "Figures 5.12 and 5.13",
        "A disaster",
        "pm.saving(A=1, s=0.4).change(k=4).plot()",
    ),
    (
        "Chapter 6: Growth and ideas",
        "Figure 6.4",
        "More research",
        "pm.ideas(share=0.03, z=1, n=0.05, power=0.6, L=100, A=60).change(share=0.35).plot()",
    ),
    (
        "Chapter 7: The labor market, wages, and unemployment",
        "Figure 7.5",
        "A wage that moves",
        "pm.labor(demand=100, supply=-10, c=1, h=1).change(demand=80).plot()",
    ),
    (
        "Chapter 7: The labor market, wages, and unemployment",
        "Figure 7.6",
        "A wage that does not move",
        "pm.labor(demand=100, supply=-10, c=1, h=1, floor=55).change(demand=80).plot()",
    ),
    (
        "Chapter 7: The labor market, wages, and unemployment",
        "Unemployment",
        "Month by month",
        "pm.jobs(s=0.01, f=0.2, u=10).plot()",
    ),
    ("Chapter 11: The IS curve", "Figure 11.3", "Along the curve", "pm.spending(R=5, r=5).change(R=6).plot()"),
    ("Chapter 11: The IS curve", "Figure 11.4", "The whole curve", "pm.spending(R=5, r=5).change(a=2).plot()"),
    (
        "Chapter 12: Monetary policy and the Phillips curve",
        "Figure 12.5",
        "Demand falls, and the central bank answers",
        "pm.policy(i=7, r=5).change(a=-2).plot()",
    ),
    (
        "Chapter 12: Monetary policy and the Phillips curve",
        "Figure 12.12",
        "The cost of lower inflation",
        "pm.inflation(start=10, x=-2, years=5).plot()",
    ),
    (
        "Chapter 13: Stabilization policy and the AS/AD framework",
        "Figure 13.9",
        "A price shock",
        "pm.shocks(e=2, v=1).plot()",
    ),
    (
        "Chapter 13: Stabilization policy and the AS/AD framework",
        "Figure 13.11",
        "A lower target",
        "pm.shocks(v=1, target=4, start=4).change(target=2).plot()",
    ),
    (
        "Chapter 13: Stabilization policy and the AS/AD framework",
        "Figure 13.15",
        "A demand shock",
        "pm.shocks(a=2, years=9, v=1).plot()",
    ),
]

# One example for the functions whose help has none. Everything else comes from the help itself.
EXAMPLES = {
    "production": [
        ("pm.production(A=2, k=8).plot()", "one person and the tools"),
        ("pm.production(A=2, K=800, L=100).plot()", "a whole economy"),
        ('pm.production(country="India").plot()', "a real country"),
        ('pm.production(country="United States", other="India").plot()', "two countries"),
    ],
    "data": [
        ("pm.data()", "the list of tables"),
        ('pm.data("production")', "one row for each country"),
        ('pm.data("jobs").head(10).plot("unemployment", "self_employed")', "a graph of a table"),
        ('pm.data("production").attrs["source"]', "where the numbers come from"),
    ],
    "save": [
        (
            'graph = pm.saving(k=1).plot()\npm.save(graph, "saving.html")',
            "a web page that keeps the sliders",
        ),
        ('pm.save(pm.saving(k=1).table(), "saving.tex")', "a table for a printed book"),
    ],
    "budget": [
        ("pm.budget().plot()", "new coins pay for the missing part"),
        ("pm.budget(loans=5).plot()", "another country lends the missing part"),
        ("pm.budget().change(T=10).plot()", "taxes bring in less, and new coins have to pay for more"),
    ],
    "currency": [
        ("pm.currency().plot()", "the coin and the interest rate abroad"),
        ('pm.currency(fixed=False).plot("prices")', "what is a coin worth?"),
        ("pm.currency(fixed=False).change(foreign=5).plot()", "a flexible coin, and the rate abroad rises"),
        ('pm.currency(country="Japan").plot()', "the money of a real country, in dollars"),
    ],
    "learn.production": [
        (
            'islandia = pm.learn.production("""\n    A = 2                 # productivity\n    k = 8                 # tools per person\n'
            '    y = A k^(1/3)         # income per person\n""")\nislandia.plot()',
            "",
        ),
        ("islandia.steps()", "each equation with its numbers"),
        ('islandia.change("y = A k^(1/2)").check()', "compare your own equation with the library"),
    ],
    "learn.model": [
        (
            'economy = pm.learn.model("""\n    A = 2                 # productivity\n    s = 0.2               # saving rate\n'
            "    d = 0.1               # depreciation rate\n    k = 1                 # tools per person\n"
            '    y = A k^(1/3)         # income per person\n    Δk = s y - d k        # change in tools\n""")\n'
            'economy.plot(x="k", y=["s y", "d k"])',
            "",
        ),
        ('economy.simulate(years=50).plot("y")', "fifty years"),
    ],
}
