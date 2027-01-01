"""Writes the notebooks and runs them.

    uv run python tools/build_notebook.py

Change this script and not the notebooks. A saved notebook has no output, so that it stays small.

It leaves the lessons in edition.KEPT as they are: they still load the version before this one. Their words here belong to
the new version, and the website already shows them, because it draws its graphs with the new version.
"""

import sys
from pathlib import Path

import edition
import nbformat
from lesson_text import prepare
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

FOLDER = Path(__file__).resolve().parents[1] / "notebooks"
INSTALL = f"# Version {edition.VERSION} of the library, always the same one\n%pip install -q {edition.SOURCE}\n\nimport pymacro101 as pm"

HOW = "You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. Read the question first, record your prediction and reason on paper or in the My prediction space (double-click the text to edit it), and then move a slider. Only after trying it, open What happened? to discuss the explanation. A wrong prediction is useful, because it shows you where the model surprises you. At the end of a line, `.plot()` opens a graph, and `.table()` shows numbers. Where a graph offers View values, open it to read the plotted numbers without hovering."

AGAIN = f"This cell always loads version {edition.VERSION} of the library, so the graphs keep their numbers. Do you see an error? Then choose **Runtime** and **Restart session and run all**."


def badge(name: str) -> str:
    return (
        "[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
        f"(https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/{name}.ipynb)"
    )


START = [
    f"""# Start here: four big questions

{badge("start-here")}

Why are some countries rich? Why do economies stop growing for a while? Why do prices rise? And how are countries connected? These are four big questions about the economy, and you will look at each of them with a graph that moves.

This is a **notebook**: a page with text and with gray boxes, which are called cells. Each cell holds a short program in the language Python.

{HOW}

Google may say that it did not write this notebook. Choose **Run anyway**.""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Your first line of Python

Two islands start with an income of 100 for each person. Both grow by 1 percent a year. The next cell draws them.

The line has four parts. `pm` is the short name of the library, a box of tools for this course. `growth` is the topic. The numbers in parentheses are the growth of the first island and of the second one. And `.plot()` asks for a graph.

**Predict:** you will see only one line. Why?""",
    ("python", "pm.growth(1, 1).plot()"),
    """**What happened?** Both islands do the same in every year, so one line lies on top of the other. After 60 years, both have an income of 182.

**Predict:** the second island finds a way to grow by 3 percent, year after year. How wide is the gap after 60 years: does it have twice, three times, or five times the income of its neighbor? Write your number down.

**Try this:** go back to the graph, and pull the slider **second** to 3. You can also type the number at its right side. Then read the sentence under the title.

**What happened?** The gap is wide: 3.24 times. In one year, growth of 1 percent and growth of 3 percent look almost the same. After a life of work, they do not. Look at the numbers at the left side too: the axis changed, because the new line needs more room.""",
    """## 2. Where does the large gap come from?

You can give the islands names. This table shows their income in the first years.

**Predict:** in the first year, South gains 3. Does it gain 3 in the second year too?""",
    ("python", 'pm.growth(1, 3, names=["North", "South"]).table("y1", "y2", years=5)'),
    """**What happened?** South gains 3.00 in the first year and 3.09 in the second one, because 3 percent of 103 is more than 3 percent of 100. So growth also grows. Economists call this **compound growth**. In one year you do not see it, but after 60 years it is the larger part of the gain.

**Predict:** now both islands are faster, with growth of 2 and of 4 percent. Again there are 2 points between them. Does the gap become wider than before, or not? Replace the 5 by your own number, and run the cell.""",
    ("python", "pm.growth(2, 4).predict(gap=5)"),
    """**What happened?** The gap is about the same, 3.21 and not 3.24. What matters for the gap is how many points lie between the two growth rates.""",
    """## 3. Which job would you take?

Compound growth also works for wages. Two firms offer you a job:

- **Job A** pays 100 coins a day, and the wage rises by 2 percent every year.
- **Job B** pays 120 coins a day, but the wage rises by only 1 percent every year.

**Predict:** in which year does Job A pay more for the first time?

**Try this:** point at the two lines where they cross, and read the year.""",
    ("python", 'pm.growth(2, 1, start=120, years=40, names=["Job A", "Job B"]).plot()'),
    """**What happened?** Job A pays more from year 19 on. After 40 years, its wage is about a quarter higher than the wage of Job B.

**A question without a right answer:** which job would you take if you want to stay for five years? And for your whole life of work? Countries have the same problem: some decisions help today, and others help the people of later years.""",
    """## 4. What to do with a red text

Sooner or later you type something wrong, and a long red text appears. Nothing is broken. Go straight to the end of the red text, because the reason stands in its last line.

**Try this:** spoil the line below on purpose, in each of these ways. Run it, read the last line, and repair it.

1. Write `growht` in place of `growth`.
2. Take the comma away.
3. Write `.plott()` in place of `.plot()`.""",
    ("python", "pm.growth(1, 3).plot()"),
    """## 5. Why are some countries rich?

Now two real countries. In 1950, Japan and Bolivia had almost the same income per person, about 3,900 dollars. **Income per person** means: take the value of all final goods and services that a country makes in a year, and divide it by the number of its people, children too. A final good goes to the person who uses it, so the flour of a baker does not count.

The black line shows what steady growth would do, with the same percentage in every year. It starts at the income of Japan.

**Predict:** which steady growth brings Japan from its income of 1950 to its income of 2022?

**Try this:** move **growth** until the black line ends where the line of Japan ends.""",
    ("python", 'pm.growth(country="Japan", other="Bolivia", since=1950).plot()'),
    """**What happened?** Japan needs 3.6 percent a year. Bolivia grew by 1.1 percent a year, and today Japan has almost six times its income.

But the real line is not steady. Until 1990 Japan grew much faster than the black line, and later much more slowly. An average hides this.

Be careful with this comparison. A few years before 1950, a war destroyed a large part of Japan, and some of its fast growth was a recovery.

**Your task:** what happened before 1950? Take `, since=1950` out of the cell, and run it again.""",
    """## 6. And the rest of the world?

Each point is a country. A point at the right side was rich in 1950. A point high up is rich in the year of the slider. A country on the black line has not moved since 1950.

**Predict:** did every country become richer between 1950 and 2022?

**Try this:** press **Play**, and follow the blue point. Then find your own country in the list.""",
    ("python", 'pm.growth().plot("world", country="Bolivia")'),
    """**What happened?** Most points climb far above the black line. More than half of the countries have over four times their income of 1950. But eight countries are poorer than they were.

The graph shows who became rich, and it does not say why. For this we need models, small economies that we can move and test. The islands of the first sections were such a model.""",
    """## 7. Why do economies stop growing for a while?

The **output** of a country is all that its people make in a year: bread, haircuts, software, and much more. It grows in most years. When it falls, many people lose their job.

Each bar is one year. It shows how many countries, of every 100, produced less than in the year before. The blue bars are the bad years of one country.

**Predict:** in which two years did output fall in the most countries?

**Try this:** point at the bars. Then move **limit** to 2. Now a year counts as bad when output grows by less than 2 percent.""",
    ("python", 'pm.cycle().plot("world", country="Bolivia")'),
    """**What happened?** The highest bar is 2020, with 76 of 100 countries, because a pandemic closed shops and schools. The next one is 2009, with 39 of 100, after a crisis of banks that began in the United States. Bolivia had a good year in 2009, and its longest bad time was from 1982 to 1986.

No year is good everywhere. But the bar after the highest one is very low: most countries grew again in 2021.

**Your task:** find a country that you know. Did its bad years come together with those of other countries, or alone? The notebook [Good years and bad years](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/good-and-bad-years.ipynb) shows bad years in which output still grows.""",
    """## 8. Why do prices rise?

Imagine a shopping basket that cost 100 coins in 1999. You buy the same things again every year and keep the bill. The graph shows these bills for Egypt and for Japan. The coins are the money of each country, and the things are those that its people often buy.

**Predict:** how high are the two bills after 25 years?

**Try this:** move **inflation** until the black line ends at the price in Egypt. **Inflation** is the growth of prices, in percent a year.""",
    ("python", 'pm.inflation(country="Egypt", other="Japan").plot()'),
    """**What happened?** The basket costs 1,421 coins in Egypt and only 111 in Japan. Egypt had an average inflation of 11.2 percent a year, and Japan had 0.4. This is compound growth again, and now prices grow, not incomes.

Does this mean that people in Egypt are poorer than before? The graph cannot tell you, because wages changed too.

**Your task:** choose the United States in the list, and then your own country. Is there a country where the basket became cheaper?""",
    """## 9. How are countries connected?

What a country sells abroad are its **exports**, and what it buys abroad are its **imports**. Goods count, and services such as travel too. The graph measures both in percent of **GDP**, which is another name for output.

**Predict:** who exports a larger part of its output, Viet Nam or the United States?

**Try this:** read the sentence under the title. Then choose the United States in the list.""",
    ("python", 'pm.trade().plot("world", country="Viet Nam")'),
    """**What happened?** Viet Nam sells 87 percent of its output abroad, and the United States only 11 percent. A large country finds most buyers at home. In the sentence, NX is the difference between exports and imports.

Be careful with one step. Many ships that leave Singapore carry goods that came from another country and got only a small change. The full price counts as exports, but only the small change counts as output of Singapore. So its exports are larger than its output.""",
    """## 10. Your own experiment

1. How many years does the second island of Section 1 need to become ten times as rich as the first one? Use `pm.growth(1, 3, years=100).plot()`, and try other numbers of years.
2. Find a country that was as rich as Bolivia in 1950 and is much richer or much poorer today. Use the graph of Section 6. What would you like to know about this country?
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.

**Where to go next:** each big question has its own notebooks. [Why are some countries richer than others?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-production-model.ipynb) is a good second one.""",
    """## 11. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. A **loop** repeats the same step for every year. In each step, income grows by its percentage:""",
    (
        "python",
        """import plotly.graph_objects as go

first, second = 100, 100
years, firsts, seconds = [], [], []

for year in range(61):
    years.append(year)
    firsts.append(first)
    seconds.append(second)
    first = first * 1.01  # 1 percent more
    second = second * 1.03  # 3 percent more

fig = go.Figure()
fig.add_scatter(x=years, y=firsts, mode="lines", name="first island")
fig.add_scatter(x=years, y=seconds, mode="lines", name="second island")
fig.update_layout(
    title="Two islands, two growth rates",
    xaxis_title="Year",
    yaxis_title="Income, first year = 100",
    template="plotly_white",
)
fig""",
    ),
    "Both ways give the same gap after 60 years:",
    (
        "python",
        """pm.table(
    {
        "one line": pm.growth(1, 3).simulate(years=60).data["gap"].iloc[-1],
        "plain Python": seconds[-1] / firsts[-1],
    },
    title="How many times as rich is the second island?",
    decimals=4,
)""",
    ),
    """**Sources:** income per person comes from the Maddison Project Database 2023 (Bolt and van Zanden 2025, CC BY 4.0), in dollars of 2022 that buy about the same in every country. Its authors ask to cite the original papers of each country too, and the source sheet of the database lists them. Output comes from the Penn World Table 11.0 (Feenstra, Inklaar and Timmer 2015, CC BY 4.0), for countries with at least one million people. Prices, exports, and imports come from the World Development Indicators of the World Bank (series FP.CPI.TOTL.ZG, NE.EXP.GNFS.ZS, and NE.IMP.GNFS.ZS, CC BY 4.0).""",
]


PRODUCTION = [
    f"""# Why are some countries richer than others?

{badge("try-the-production-model")}

You will answer this question with a small model of an island, and then with data for 148 countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. More tools, or more people?

Eight people of Islandia go fishing together. They have 8 tools: a boat, some nets, and a few lines. In one year, this crew brings home 16 units of output.

**Predict:** the crew gets 8 more tools. Does it bring home twice as much? And what if 8 more people come, but no new tools?

**Try this:** move **K**, the number of tools, and go back to the start. Then move **L**, the number of people. At the end, double both.""",
    ("python", 'pm.production(A=2, K=8, L=8).plot("output")'),
    """**What happened?** Twice the tools give only 1.26 times the output, because the same people have to use all of them. Twice the people give 1.59 times the output, because they have to share the tools. Only when both double does the output double too.""",
    """## 2. One person and the tools

Now look at one person instead of the whole crew. A small **k** is the number of tools for each person. One line opens the graph.

**Try this:** move **k**, and then move **A**. One slider moves the point along the curve. The other one moves the whole curve. Which one does what?""",
    ("python", "pm.production(A=2, k=8).plot()"),
    """## 3. Write the model yourself

The graph came from one equation. Now you write it, in normal mathematics. A space means "times", and ^ means "to the power of". The words after # say what each letter means.""",
    (
        "python",
        'islandia = pm.learn.production("""\n    A = 2                 # productivity\n    k = 8                 # tools per person\n    y = A k^(1/3)         # income per person\n""")\n\nislandia.steps()',
    ),
    "This is the graph of *your* equation. It has a slider for each number that you typed.",
    ("python", "islandia.plot()"),
    """**What happened?** You typed three lines, and you got the same graph as in Section 2. A graph is only another way to write an equation. Both say the same.""",
    """## 4. What do eight times the tools bring?

Today each person has 8 tools and an income of 4. A ship brings many new tools, and now each person has 64.

**Predict:** what is the new income? Replace the 32 by your own number, and run the cell.""",
    ("python", "islandia.predict(k=64, y=32)"),
    """**What happened?** Eight times the tools give only twice the income. One person can use only so many tools at the same time, so each new tool helps less than the one before.""",
    """## 5. Does the tenth tool help as much as the first?

Here is a small island with 8 people. Each bar is one more tool.

**Try this:** move the number of people. Do the last tools become more useful?""",
    ("python", 'small = pm.production(A=2, K=8, L=8)\nsmall.plot("extra")'),
    """**What happened?** The first tool adds the most, and every later tool adds less. Economists call this *diminishing returns*. More people make each tool more useful, but the bars still fall.""",
    """## 6. What if the island gets better ideas instead?

Productivity **A** is everything that makes the same tools and the same people produce more: better methods, better skills, better rules.

**Predict:** A goes from 2 to 4, and each person still has 8 tools. What is the new income?""",
    ("python", "islandia.predict(A=4, y=5)"),
    """**What happened?** Twice the productivity gives twice the income. It has no diminishing returns in this model. Look at the arrow: it points up, because the whole curve moved.

You can also change your model without a graph, and read each step:""",
    ("python", "islandia.change(A=6).steps()"),
    """## 7. Who earns the output?

A whole island has 800 tools and 100 people. People earn wages, and the owners of tools earn rent.

**Predict:** the island gets many more tools. Does the share of the wages go up, go down, or stay? Say it aloud, and then move **K**.""",
    ("python", 'island = pm.production(A=2, K=800, L=100)\nisland.plot("shares")'),
    """**What happened?** The bar grows, but the two shares never change.

**Try this:** move **K** again in the next graph, to 1,600. What happens to the rent of each tool, and to the wage of each person?""",
    ("python", 'island.plot("markets")'),
    """**What happened?** The rent of each tool falls, and the wage of each person rises. With twice the tools, each tool earns 0.63 times as much, so all tools together earn 1.26 times as much. Output is also 1.26 times as large, so the share of the tools stays the same. This is special to this equation: the share of the tools is their power, 1/3.""",
    """## 8. Tools or productivity?

Mainland has 64 tools per person, and its productivity is 6. Its income is six times as high as in Islandia. Which part comes from tools, and which part from productivity?""",
    (
        "python",
        'mainland = pm.production(A=6, k=64, name="Mainland")\nmainland.compare(pm.production(A=2, k=8)).plot()',
    ),
    """Follow the arrows. The orange arrow shows what Islandia gains with the tools of Mainland. The green arrow shows what it still needs: productivity.

## 9. Real countries

Now the same comparison with data for 2023. All numbers are shares of the United States.

**Predict:** India has 15 percent of the tools per person of the United States. Do tools explain most of the gap in income?""",
    (
        "python",
        'usa = pm.production(country="United States")\nusa.compare("Poland", "Brazil", "India", "Kenya").plot()',
    ),
    """**What happened?** For these four countries, productivity explains more of the gap than tools. The graph splits each bar into both parts. This is a way to count, and not yet a cause. A country with a low productivity also has less income to save, so it collects fewer tools. The next model shows this.

**Your task:** choose your own country in the list below the graph. How many times as high is its income as in these four countries, and which part explains more?

What if every country had the productivity of the United States? Each point below is a country. Put the mouse on a point to see its name.""",
    ("python", 'usa.plot("world")'),
    """**What happened?** Most points lie above the line, so the model expects these countries to be richer than they are. Tools alone do not explain why some countries are poor. The missing part is productivity, and that is the next question of economics: where does it come from? Productivity is everything that tools do not explain. It also holds how many people work, their years at school, and oil or other gifts of nature.""",
    """## 10. Your own experiment

1. How many tools per person does Islandia need for an income of 6? Use `pm.production(A=2, k=8).plot()`, and find it with a slider.
2. What if tools helped more than we think? Change the power 1/3 to 1/2 with `islandia.change("y = A k^(1/2)").check()`. The graph shows both curves. For which islands does the power matter most?
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.""",
    """## 11. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. This command writes the Python program of your equation:""",
    ("python", "islandia.python()"),
    "And this is the graph of Section 2, without the library and without its sliders:",
    (
        "python",
        'import numpy as np\nimport plotly.graph_objects as go\n\n\ndef income(k, A):\n    return A * k ** (1 / 3)\n\n\ntools = np.linspace(0, 20, 200)\n\nfig = go.Figure()\nfig.add_scatter(x=tools, y=income(tools, 2), mode="lines")\nfig.add_scatter(x=[8], y=[income(8, 2)], mode="markers")\nfig.update_layout(\n    title="Income per person in Islandia",\n    xaxis_title="Tools per person, k",\n    yaxis_title="Income per person, y",\n    showlegend=False,\n    template="plotly_white",\n)\nfig',
    ),
    "All three ways give the same income:",
    (
        "python",
        'pm.table(\n    {\n        "your equation": islandia.y,\n        "one line": pm.production(A=2, k=8).y,\n        "plain Python": income(8, 2),\n    },\n    title="Income per person",\n    decimals=4,\n)',
    ),
    "**Sources:** the data come from the Penn World Table 11.0 (Feenstra, Inklaar and Timmer 2015, CC BY 4.0).",
]


SAVING = [
    f"""# Can a poor island catch up?

{badge("try-the-model-of-saving")}

People can consume all their income today, or save a part of it and make tools for later. You will find out how far saving can bring an island, and then you will look at 149 real countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Does the island come back after a storm?

Each person on Islandia works with 8 tools and earns an income of 4. People save 20 percent of their income and make new tools with it. Each year, 10 percent of all tools wear out. New tools replace the worn ones, so nothing changes from year to year.

Then a storm comes, and only 1 of the 8 tools is left.

**Predict:** does income come back to 4? Does it grow faster in the first years or later?

**Try this:** move **k** to 1, and press **Play**. Watch the thick bar between the two lines. It shows how many tools each person gains in that year.""",
    ("python", "pm.saving(A=2, s=0.2, d=0.1, k=8).plot()"),
    """**What happened?** Income fell from 4 to 2, but it came back. The growth was fast at first: after 20 years, income was already 3.6. Then it became slower and slower, because more and more of the new tools only replaced worn ones. Where the two lines cross, new and worn tools are equal, and the island rests. This is its *resting point*. Many books call it the *steady state*.""",
    """## 2. Write the model yourself

The graph came from two equations. Now you write them, in normal mathematics. A space means "times", ^ means "to the power of", and Δ means "change". So Δk is the change in the number of tools of each person: the new ones minus the worn ones. The number of people stays the same.

The **saving rate** s is the share of income that people save. The **depreciation rate** d is the share of the tools that wears out each year.

**Predict:** in the first year after the storm, income is 2. How many tools does each person make, how many wear out, and how many are there one year later?""",
    (
        "python",
        'islandia = pm.learn.saving("""\n    A = 2              # productivity\n    s = 0.2            # saving rate\n    d = 0.1            # depreciation rate\n    k = 1              # tools per person\n    y = A k^(1/3)      # income per person\n    Δk = s y - d k     # change in tools\n""")\n\nislandia.steps()',
    ),
    """Each person makes 0.4 new tools and loses 0.1, so one tool becomes 1.3 tools. The computer can do the same for the next years:""",
    ("python", "islandia.simulate(years=5).table()"),
    """**What happened?** Look at the last column: in these years, each person gains about 0.3 tools a year. But income rises by 0.18 in the first year, and only by 0.11 in the fifth. Each new tool helps less than the one before, and this is one reason why growth becomes slower.

Every table of this kind also has a graph. This one shows the first 20 years:""",
    ("python", "islandia.simulate(years=20).plot()"),
    """## 3. Can an island save its way to endless growth?

Now there is no storm. Each person has 8 tools, and the island rests at an income of 4. Then people decide to save 30 percent of their income, and not 20 percent.

**Predict:** does income now grow forever? If not, where does it stop?

**Try this:** move **s** from 0.2 to 0.3. The dashed line shows the island without the change.""",
    ("python", 'pm.saving(k=8).plot("path")'),
    """**What happened?** Income grows for some decades, and then it rests again, at 4.9. More saving brings the island to a higher level, but not to endless growth. Try 0.4 and 0.5 too: each time, the line becomes flat again.""",
    """## 4. Which island grows faster?

Here are two islands. On the first one, each person has 4 tools, half of what they have at rest. On the second one, each person has only 1 tool, but tools last longer: only 5 percent of them wear out each year.

**Predict:** which island grows faster in the first years? Does the poorer island ever pass the richer one?""",
    ("python", 'pm.saving(k=4).plot("path")'),
    ("python", 'pm.saving(k=1, d=0.05).plot("path")'),
    """**What happened?** The poorer island grows by 10.5 percent in the first year, and the richer one by only 1.9 percent. After 13 years the poorer island is ahead. It starts far below its own resting point of 5.7, and the other one starts close to its resting point of 4.

**Your task:** is every poor island a fast island? Go back to the first of the two graphs. Set **k** to 1 and **s** to 0.05. How fast does this island grow? Then run the next cell, and compare it with your graph.""",
    ("python", 'pm.saving(k=1, s=0.05).plot("path")'),
    """**What happened?** This island is poor, and it does not grow at all, because it already rests. In this model, an island does not grow fast because it is poor. It grows fast because it is far below its *own* resting point. Section 6 asks if real countries fit this.""",
    """## 5. Is more saving always better?

More saving means more income at rest, but people cannot consume the part that they save. In the next graph, y* is the income at rest, and c* is the part of it that is left for consumption.

**Your task:** find the saving rate **s** that gives people the most to consume. Then save much more than that. What do people win, and what do they lose?""",
    ("python", 'pm.saving().plot("rest")'),
    """**What happened?** People can consume the most at rest with a saving rate of about one third. It is the same number as the power 1/3 in the equation of income. With more saving, income still rises, but so much of it replaces worn tools that people can consume less.""",
    """## 6. Do poor countries catch up?

Each point in this graph is a real country. Points on the left were poor in 1960, and points high up grew fast from then until 2022.

**Predict:** did the poor countries grow faster than the rich ones?

Look at all points first. Then look only at the orange ones. These 20 countries founded the OECD, a club of mostly rich countries.""",
    ("python", 'pm.saving().plot("world")'),
    """**What happened?** Among the orange countries, the poorer ones grew faster, and the distance became smaller. Among all 149 countries there is almost no such rule.

Section 4 gives you a possible reason. The founders of the OECD are similar in many ways, so their resting points may be close to each other. The world is much more different: countries do not save the same, and they do not have the same productivity. A graph alone cannot prove this, but it fits the model.

**Your task:** find your own country in the list below the graph. Did it grow faster or slower than the countries with a similar income in 1960?""",
    """## 7. Your own experiment

1. The storm of Section 1 comes again, but now people save 40 percent. After how many years is income back at 4? Use `pm.saving(k=1, s=0.4).plot("path")`.
2. Better ideas raise productivity from 2 to 3. Is income at rest 1.5 times as high, or more? Use `pm.saving(A=3)`, and look for y*. Why are there more tools too?
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.
4. Every year, the island has 2 percent more people, and they need tools too. Go back to your equations in Section 2, and write `Δk = s y - (d + n) k`, with a new line `n = 0.02`. Where does the island rest now? (At k = 6.1, and income falls from 4 to 3.65.)""",
    """## 8. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. This command writes the Python program of the island after the storm:""",
    ("python", "pm.saving(k=1).python(years=50)"),
    """The heart of the program is short: a loop that adds the new tools and takes away the worn ones, year after year. Here it is with a graph:""",
    (
        "python",
        'import plotly.graph_objects as go\n\nA, s, d, k = 2, 0.2, 0.1, 1\nyears, incomes = [], []\n\nfor year in range(51):\n    y = A * k ** (1 / 3)\n    years.append(year)\n    incomes.append(y)\n    k = k + s * y - d * k\n\nfig = go.Figure()\nfig.add_scatter(x=years, y=incomes, mode="lines")\nfig.update_layout(\n    title="Income per person in Islandia after the storm",\n    xaxis_title="Year",\n    yaxis_title="Income per person, y",\n    yaxis_range=[0, 4.4],\n    template="plotly_white",\n)\nfig',
    ),
    """All three ways give the same income after 50 years:""",
    (
        "python",
        'pm.table(\n    {\n        "your equations": islandia.simulate(years=50).data["y"].iloc[-1],\n        "one line": pm.saving(k=1).simulate(years=50).data["y"].iloc[-1],\n        "plain Python": incomes[-1],\n    },\n    title="Income per person after 50 years",\n    decimals=4,\n)',
    ),
    "**Sources:** the income of countries comes from the Maddison Project Database 2023 (Bolt and van Zanden 2025, CC BY 4.0). It is in dollars of 2022, without the differences in prices between countries.",
]


IDEAS = [
    f"""# Can growth go on forever?

{badge("try-the-model-of-ideas")}

New tools make an island richer, but this growth ends one day, because in the end all new tools only replace worn ones. An idea is different: everybody can use it at the same time. You will find out what this changes, first on an island with 100 people, and then with data for 80 countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. What if five people stop working and start to think?

On Islandia, 100 people fish, and each one has an income of 5. They use 125 ideas from their parents and grandparents, such as how to bend wood for a boat. Nobody looks for new ideas.

Now five people become researchers. A researcher catches no fish, and finds one new idea in two years.

**Predict:** is income in the first year higher or lower than 5? And after 100 years?

**Try this:** move **share** from 0 to 0.05. It is the share of researchers among all people.""",
    ("python", "pm.ideas(share=0, z=0.5, n=0.02, L=100, A=125).plot()"),
    """**What happened?** Income falls to 4.75 at once, because only 95 people fish for all 100. But each new idea helps everybody. After 8 years income is higher than without researchers, and after 100 years it is 84 percent higher. Look at the right end of the line too: it does not become flat.""",
    """## 2. Write the model yourself

Three rules are enough: one for new ideas, one for new people, and one for income. Write them in normal mathematics. A space or × means "times", ^ means "to the power of", and Δ means "change". Here A is the number of ideas. In the model of production, it was productivity: more ideas make people more productive.

**Predict:** five researchers find half an idea each. How many ideas does the island have one year later?""",
    (
        "python",
        'islandia = pm.learn.ideas("""\n    share = 0.05              # share of researchers\n    z = 0.5                   # new ideas of one researcher\n    n = 0.02                  # growth of the number of people\n    L = 100                   # number of people\n    A = 125                   # number of ideas\n    ΔA = z × share × L        # new ideas\n    ΔL = n L                  # new people\n    y = A^(1/3) (1 - share)   # income per person\n""")\n\nislandia.steps()',
    ),
    """The island has 127.5 ideas after one year. Here are the next years:""",
    ("python", "islandia.simulate(years=5).table()"),
    """**What happened?** Read the column ΔA from top to bottom. The island finds more new ideas every year, because it has more people, and so more researchers. The model of saving is different: there, the number of new tools minus worn tools goes to zero in the end.

The graph of your equations shows many years at once:""",
    ("python", "islandia.simulate(years=50).plot()"),
    """## 3. Does this growth ever stop?

`pm.ideas()` without any numbers opens the same island: 100 people, 125 ideas, and a share of 0.05.

**Try this:** tick **Ratio scale** below the graph. On this scale, equal steps up are equal percentages. Is the line straight, or does it bend?""",
    ("python", "pm.ideas().plot()"),
    """**What happened?** The line is straight, so income grows by the same percentage every year: 0.66 percent. This is slow, but it doubles income in about 106 years.

Now put two islands side by side. The first one lost most of its tools in a storm and saves for new ones. The second one looks for new ideas.

**Predict:** which island grows faster in the first year? And which one after 60 years?""",
    ("python", "pm.ideas().compare(pm.saving(k=1)).plot()"),
    """**What happened?** The island that saves grows by 9.1 percent in the first year, but only by 0.04 percent a year after 60 years. The island with ideas grows by 0.66 percent all the time. After about 105 years, its income has grown more than the income of the other island.

**Your task:** what keeps this growth steady? One reason is that everybody can use every idea, so nobody has to share them out. But this is not enough. In the next graph, the number of people stays at 100, so there are always five researchers. The dashed line is the island from before.

**Predict:** does growth stay the same, or does it fade? Then run the cell, and tick **Ratio scale**.""",
    ("python", "pm.ideas().change(n=0).plot()"),
    """**What happened?** The line bends, so growth becomes slower: 0.33 percent a year after 50 years, and 0.22 percent after 100 years. The researchers still find 2.5 ideas every year. But the island already knows more and more ideas, so 2.5 new ones are a smaller and smaller part. Income still rises, but its growth fades. In this model, growth stays steady only while the number of researchers grows. So growth that does not fade needs two things: ideas that everybody can use, and more and more people who look for them.""",
    """## 4. What do new ideas do to an island that saves?

Productivity A comes from ideas. If ideas help with the power 1/3, then 8 ideas give a productivity of 2, 27 ideas give 3, and 64 ideas give 4.

**Predict:** this island saves and rests at an income of 4. Productivity doubles from 2 to 4. Does income at rest double too?

**Try this:** move **A** to 3, and then to 4. Watch the point where the two lines cross.""",
    ("python", "pm.saving().plot()"),
    """**What happened?** Income at rest rises from 4 to 7.35, and then to 11.31. This is much more than twice as much. With better ideas, people earn more, so they save more and build more tools too. Ideas move the resting point, and tools add to the gain.""",
    """## 5. Two ways to more ideas

Back to the island that lives from ideas alone. It can send more people to do research, or it can help each researcher to find more.

**Predict:** the share of researchers doubles from 5 to 10 percent. Is income in the first year "up", "down", or the "same"? Write your word in the cell.""",
    ("python", 'pm.ideas().predict(share=0.1, y="up", after=1)'),
    """**Try this:** in the next graph, move **share** from 0.05 to 0.1. Read the sentence under the title. Then press **Back to the start**, and move **z** from 0.5 to 1. Each researcher now finds twice as many ideas. What is different in the first year?""",
    ("python", "pm.ideas().plot()"),
    """**What happened?** Both ways bring twice as many new ideas.

- With more researchers, income falls by 5.3 percent today. It is lower for 10 years, and 16.5 percent higher after 100 years.
- With better researchers, nobody stops making goods, so nothing is lost today. After 100 years income is 23 percent higher.

In both cases growth is faster for a long time, but not forever. Switch the ratio scale on: at the right end, the two lines run almost side by side again. So more research lifts the path, and in the very long run growth is the same as before.""",
    """## 6. How many people should do research?

With no researchers, no new ideas come. With only researchers, nobody makes goods. The best share is somewhere between them.

**Predict:** which share gives the highest income in the long run? Write your number down first.

**Try this:** move **share**. The black point is income this year. The blue point is also income this year, but on an island that has had this share for a long time already. Both incomes grow from year to year, and this graph shows only one year.""",
    ("python", 'pm.ideas().plot("share")'),
    """**What happened?** In the long run, a share of 0.25 is the best one. Income is then 35 percent higher than with a share of 0.05. But this year it would be 21 percent lower, and it would take 16 years to pass the old path.

This is not advice for a real country, because the numbers of the island are chosen to be easy. The best share comes from one number: how much ideas matter for output. Its letter is γ, the Greek letter gamma. In your equation, it is the power 1/3.

**Your task:** move **γ** to 0.5. Where is the best share now? Try the rule γ / (1 + γ).

**A question without a right answer:** the people of today pay, and the people of later years gain. Would you vote for more researchers?""",
    """## 7. Who pays for a new idea?

A company wants to find a new medicine. The search costs 60, and it costs this only once. After that, each box costs 2.

**Predict:** what does one box cost if the company makes 20 boxes and has to pay for the search too? And with 60 boxes?""",
    (
        "python",
        'inventor = pm.learn.model("""\n    search = 60                      # cost of finding the medicine, once\n    copy = 2                         # cost of making one box\n    boxes = 20                       # number of boxes\n    cost = copy + search / boxes     # full cost of one box\n""", name="The inventor")\n\ninventor.plot(x="boxes", y=["cost", "copy"])',
    ),
    """**What happened?** One box costs 5 with 20 boxes, and only 3 with 60 boxes, because all boxes share the cost of one idea.

But the blue curve never reaches the black line. The black line is the cost of another company that only copies the medicine. This company can ask for a price of 2, and then the inventor never gets the 60 back. So why should anybody search? Countries have several answers: patents, public money for research, prizes, or secrets. Each one has a cost of its own.""",
    """## 8. Did growth stop in a rich country?

The United States was already one of the richest countries 100 years ago. If growth had to fade, its line would become flat.

**Try this:** tick **Ratio scale**. Then move **growth** until the black line meets the line of the United States in 2022.""",
    ("python", 'pm.growth(country="United States", other="Japan").plot()'),
    """**What happened?** With steady growth of 1.7 percent a year, the black line stays close to the United States for 150 years. There were very bad years, such as the 1930s, but the line came back. Since 2000 growth was slower, about 1.1 percent a year, and nobody knows yet if this will last.

Japan looks different. It grew by 5.9 percent a year from 1950 to 1990, and by 0.8 percent a year after that. This looks more like the model of saving: fast growth far below the own path, and slow growth close to it.

**Your task:** choose two other countries. Change the names in the cell, and run it again.""",
    """## 9. Do countries with more researchers grow faster?

The model says two things. More researchers lift the *level* of income. But they do not change its *growth* in the long run.

Each point is a real country. The horizontal axis counts the researchers for each 1,000 people.

**Predict:** does the line on the left side go up, go down, or stay flat? And the line on the right side?""",
    ("python", 'pm.ideas().plot("world", country="South Korea")'),
    """**What happened?** Countries with more researchers are much richer, but they did not grow faster. The 20 countries with the most researchers grew by 1.5 percent a year since 2000, and the other 60 countries by 3.1 percent.

This fits the model, but it is not a proof:

- Rich countries can pay for more researchers. So income may bring researchers, and not only the other way round.
- Poorer countries can grow fast because they catch up, and because they can use ideas from the whole world.
- 22 years are a short time for a model of the long run.

**Your task:** find your own country in the list. How many researchers does it have for each 1,000 people? On our island there are 50.

These are the ten countries with the most researchers:""",
    ("python", 'pm.data("researchers").sort_values("researchers", ascending=False).head(10).table()'),
    """## 10. Your own experiment

1. The number of people grows by 1 percent a year, and not by 2 percent. Is income after 100 years higher or lower than 9.19? Use `pm.ideas(n=0.01).plot()`, and compare with Section 3.
2. Ideas become harder to find, and each researcher finds only one idea in four years. What changes today, after 100 years, and in the very long run? Use the slider for **z**.
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.""",
    """## 11. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. This command writes the Python program of the island:""",
    ("python", "pm.ideas().python(years=100)"),
    """The heart of the program is a loop that adds new ideas and new people, year after year. Here it is with a graph on a ratio scale:""",
    (
        "python",
        'import plotly.graph_objects as go\n\nshare, z, n = 0.05, 0.5, 0.02\npeople, ideas = 100, 125\nyears, incomes = [], []\n\nfor year in range(101):\n    years.append(year)\n    incomes.append(ideas ** (1 / 3) * (1 - share))\n    ideas = ideas + z * share * people\n    people = people + n * people\n\nfig = go.Figure()\nfig.add_scatter(x=years, y=incomes, mode="lines")\nfig.update_layout(\n    title="Income per person in Islandia, on a ratio scale",\n    xaxis_title="Year",\n    yaxis_title="Income per person, y",\n    yaxis_type="log",\n    template="plotly_white",\n)\nfig',
    ),
    """All three ways give the same income after 100 years:""",
    (
        "python",
        'pm.table(\n    {\n        "your equations": islandia.simulate(years=100).data["y"].iloc[-1],\n        "one line": pm.ideas().simulate(years=100).data["y"].iloc[-1],\n        "plain Python": incomes[-1],\n    },\n    title="Income per person after 100 years",\n    decimals=4,\n)',
    ),
    "**Sources:** the number of researchers comes from the World Development Indicators of the World Bank (series SP.POP.SCIE.RD.P6, from the UNESCO Institute for Statistics, CC BY 4.0). Somebody who does research for half of the time counts as half a researcher. The income of countries comes from the Maddison Project Database 2023 (Bolt and van Zanden 2025, CC BY 4.0). It is in dollars of 2022, without the differences in prices between countries.",
]


GIFTS = [
    f"""# Which gift lasts: boats or ideas?

{badge("boats-or-ideas")}

*One story in four linked graphs*

Two small islands are equally poor. One morning, a ship brings a gift to each of them.

The first island gets boats, nets, and ovens: eight times as many tools as it had. People dance at the harbor. The second island gets a teacher with a box of books. The teacher knows how to find fish, how to dry it, and how to build a better oven. Now people make twice as much with their old tools.

At the end of the first day, both islands make the same: 8 baskets for each person.

> ### The question
> **Forty years later, which island is richer: the one with the boats, or the one with the ideas?**

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Two gifts, 40 years

**Predict:** the graph below asks you first. Choose an answer, and then it opens one graph after the other. Before you open the next one, say aloud what you expect to see in it.

The **black** line is the island with the boats, and the **blue** line is the island with the ideas. The dashed line is an island that gets no gift.

**How to read the graphs:**

- The **strip** under the title has one number for each graph. Read them in the order 1, 2, 3, 4. On a phone, tap a number to see its graph in large.
- The **solid** line is an island with a gift, and the full orange point on it is this year. The **dashed** line and the open circle show the same years *without* the change.
- **Green** is what changed. A green arrow is a **line shift**: the whole line goes to a new place. An orange arrow is a **movement along a line**: the line stays, and the island goes to another point on it.
- In graphs with years, the lines grow when you press **Play** below the graphs. Each line joins one point for each year.
- Each equation has the numbers of this year under its letters. They are rounded, so your own sum can differ a little.""",
    ("python", 'pm.saving().plot("gifts", guide=True)'),
    """**What happened?** On the first day, you cannot see which gift is better.

1. Both gifts double income, from 4 to 8. The boats move the first island **along the line**: more tools, and the same knowledge. The ideas **shift the line**: more from the same tools.
2. Eight times as many tools make only twice as much, **so** people save only twice as much, and they build 1.6 new tools. But eight times as many tools wear out: 6.4. This is why the boats go away.
3. **So** the first island has fewer tools in each year, and the second one has more. After 20 years, both have about 18.
4. After 40 years, people on the first island can consume 3.5, and without any gift it would be 3.2. On the second island, they can consume 8.9.

The boats were a gift for some years. The ideas were a gift for all years, and they even paid for new boats.""",
    """## 2. Can the island keep its boats?

The people of the first island see that the boats get old. "We must save more," they say. To replace all the boats that wear out, they need to save 80 of every 100 baskets, and not 20. In the graph, the second island saves 80 too, so look only at the black line first.

**Predict:** they do it, and they keep every boat. Can people consume more now than without any gift?""",
    ("python", 'pm.saving().change(s=0.8).plot("gifts", guide=True)'),
    """**What happened?** They keep all 64 tools, and their income stays at 8. But 6.4 of it goes into new boats, so only 1.6 is left for the people. Without any gift, they could consume 3.2.

The first boats help a lot, and the last ones help only a little. But each of them wears out in the same way. So an island with very many tools works for its tools.""",
    """## 3. Try to help the first island

**Try this:**

1. Put the year on 20. Both islands have about the same number of tools now. Why does the second one make twice as much?
2. Put the year on 40. Make the first gift twice as large: move **boats** to 16. How much more can people consume? Look at box 4.
3. Move **boats** back to 8. Now look for the saving rate **s** that gives the first island the most to consume in year 40. How much does it help?""",
    ("python", 'pm.saving().plot("gifts")'),
    """<details>
<summary><b>Tap here for the answers, after you have tried it</b></summary>

1. In equation 1, k is about 18 for both, but A is 2 for one island and 4 for the other one. Ideas work with every tool, also with the new ones.
2. Very little: 3.7, and not 3.5. A larger gift also wears out faster.
3. The best s is near 0.3, and people can consume 3.6, and not 3.5. More saving cannot save this gift.

</details>""",
    """## 4. What this story leaves out

- Here, an idea comes in one day, and everybody uses it at once. In a real country, people need schools and years to learn it.
- Boats can also bring ideas: who repairs a boat learns how to build one. Then the first gift is better than it looks here.
- We chose the size of both gifts, so that they are equal on the first day. The model does not say what each gift costs.
- The number of people stays the same on both islands.

So the model does not say that gifts of tools are useless. It says what a gift of tools needs to last: somebody has to pay for the new ones.

## 5. Tell the story

Close the graph, and tell the story in four sentences, one for each graph. Begin each of them with the end of the one before: *Both islands make 8 baskets. But tools wear out, so ...*

*Double-click here to write your four sentences:*

**In class:** you have money for one gift to a poor island. One group speaks for boats, and one for a school. Each group has to say what happens after 40 years, and who pays for it.

> **Boats wear out. Ideas stay, and they pay for new boats.**""",
]

JOBS = [
    f"""# Why is somebody always looking for a job?

{badge("try-the-model-of-jobs")}

Some people earn more than others, and some people find no job at all. Two small models help you to think about this. The first one is a market: it sets a wage and a number of jobs. The second one counts the people who lose a job and the people who find one, month after month. At the end you meet real countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Does more work for everybody mean higher pay?

The blue line shows how many people the firms of Islandia want at each wage. The black line shows how many people want to work at each wage. The lines cross at a wage of 6, and 80 people have a job.

A big order arrives from another island. At every wage, firms now want 30 more people.

**Predict:** does the wage rise? And do 30 more people get a job?

**Try this:** move **demand** from 200 to 230.""",
    ("python", "pm.labor().plot()"),
    """**What happened?** The wage rises to 7, but only 10 more people have a job. The higher wage does two things at once. Some people now want to work who stayed at home before. And some firms find workers too expensive, so they want fewer of them.

**Your task:** press **Back to the start**. Now 15 more people want to work at every wage. Move **supply** from 20 to 35. There are 90 jobs again. What is different this time?

The wage falls to 5.5. So the number of jobs alone does not tell you what happened. Look at the wage too.""",
    """## 2. Write the market yourself

Each line of the graph is an equation. Both begin with L, a number of people. The letter w is the wage, and `w = ?` asks the computer to find the wage that makes both equations true. Write them in normal mathematics.

**Predict:** at a wage of 6, how many people does the first equation give? And the second one?""",
    (
        "python",
        'market = pm.learn.labor("""\n    w = ?\n    L = 200 - 20 w     # people whom firms want\n    L = 20 + 10 w      # people who want to work\n""")\n\nmarket.steps()',
    ),
    """Both give 80 people, so nobody has a reason to change the wage. Your equations make the same graph as the short command of Section 1:""",
    ("python", "market.plot()"),
    """Now write the big order as a new equation. It takes the place of your first line.

**Predict:** you know the new wage already. Does the computer find the same one?""",
    ("python", 'market.change("L = 230 - 20 w").steps()'),
    """## 3. Who pays for a bad year?

Now the opposite happens: firms want 30 people fewer at every wage.

**Predict:** what happens to the wage, and how many people lose their job?

**Try this:** move **demand** from 200 to 170.""",
    ("python", "pm.labor().plot()"),
    """**What happened?** The wage falls to 5, and 70 people work. Everybody who wants a job at this wage has one, but every worker earns less.

On a second island, a law or an agreement says that nobody earns less than 6. This is the dotted line.

**Predict:** the same bad year comes to this island. Do more people lose their job here, or fewer?

**Try this:** move **demand** from 200 to 170 again.""",
    ("python", "pm.labor(floor=6).plot()"),
    """**What happened?** Now only 50 people have a job, and 30 people look for one and find none. When the wage cannot move, the number of jobs has to move more.

Here are both islands in the same bad year, side by side. One slider moves both of them.

**Predict:** the year gets even worse. What changes on the left side, and what changes on the right side? Then move **demand** further to the left.""",
    (
        "python",
        'moves = pm.labor(name="The wage moves").change(demand=170)\nstays = pm.labor(floor=6, name="The wage stays").change(demand=170)\n\nmoves.compare(stays).plot()',
    ),
    """**What happened?** On the left side, the wage falls, and few people lose their job. On the right side, the wage stays, and many people lose their job.

**Your task:** press **Back to the start**, and move **demand** to 170 again. Multiply the wage by the number of jobs on each island. On which island do all workers together earn more? And on which island would you like to be, if you knew that you keep your job?

Be careful with one step. This is a simple model, and all its firms are small. Economists still debate how many jobs a lowest wage costs in real countries. One large study of the United States finds almost no lost jobs in the five years after a rise.""",
    """## 4. Does unemployment ever go away?

In Section 1, everybody who wanted a job had one. In real life, some people look for a job in good years too. The reason is time.

Each month, 1 percent of the workers of Islandia lose their job. In the same month, 19 percent of the people without a job find one. The **unemployment rate** is the number of people who look for a job, out of 100 people who have one or look for one.

**Predict:** after a crisis, the rate is 10 percent. Nothing bad happens after that. Where is the rate after three years: at 10, at 5, or at zero?""",
    ("python", "pm.jobs(s=0.01, f=0.19, u=10).plot()"),
    """**What happened?** The rate falls fast at first, and then it comes closer and closer to 5 percent. It does not go to zero.""",
    """## 5. Write the model of jobs yourself

One rule is enough. Each month, some people come into the group without a job, and some people leave it. The sign Δ means "change", so Δu is the number of jobs lost minus the number of jobs found.

Two models of this library use the letter s. In the model of saving, it is the share of income that people save. Here, it is the share of workers who lose their job in a month.

**Predict:** use your head or a piece of paper. With u = 10, what is the rate one month later?""",
    (
        "python",
        'islandia = pm.learn.jobs("""\n    s = 0.01                    # share of workers who lose their job\n    f = 0.19                    # share of the unemployed who find one\n    u = 10                      # unemployment rate\n    Δu = s (100 - u) - f u      # change of the rate\n""")\n\nislandia.steps()',
    ),
    """The rate falls by 1, so it is 9 percent after one month. Here are the next months:""",
    ("python", "islandia.simulate(months=6).table()"),
    """**What happened?** Read the column Δu from top to bottom. Each step is smaller than the one before. Each month, the distance to 5 percent becomes one fifth smaller.

The graph of your equation shows this too, for one year:""",
    ("python", "islandia.simulate(months=12).plot()"),
    """## 6. Why does it stop there?

This graph draws the two parts of your equation, for every unemployment rate. The black line counts the jobs lost, and the blue line counts the jobs found. The thick bar is the difference between them.

**Try this:** press **Play**, and watch the bar. Then move **u** to 1, so that almost everybody has a job.

**Predict:** does the rate stay low now?""",
    ("python", 'islandia.plot("diagram")'),
    """**What happened?** On the right side of the crossing, more people find a job than lose one, so the rate falls. On the left side it is the other way round, so the rate rises. From both sides, the island goes to 5 percent, and there it rests.

So 5 percent does not mean that nobody finds a job. People find jobs every month. But the same number of people lose one.

**Your task:** move **s** to the left end, so that very few people lose their job. The rate rests at about 1 percent. In this model, it can only rest at zero if nobody ever loses a job. Do you know such a country?""",
    """## 7. A law makes jobs safer

A new law makes it hard to dismiss a worker, so only half as many people lose their job each month. But now firms think longer before they hire somebody, so also only half as many people find one.

**Predict:** where does the unemployment rate rest now? Change the 2.5, and run the cell.""",
    ("python", 'pm.jobs().predict(s=0.005, f=0.095, u=2.5, after="rest")'),
    """The rate at rest is the same. So does this law change nothing? This graph shows a crisis with the law, and the dashed line shows it without the law.

**Predict:** on which line does a person without a job find work faster? Then read the sentence under the title. A search is the time until a person finds a job. The sentence gives the average, because some people find a job sooner and others later.""",
    ("python", "pm.jobs().change(s=0.005, f=0.095).plot()"),
    """**What happened?** The unemployment rate goes to the same 5 percent, but it needs about twice the time. And a search now takes 10.5 months on average, and not 5.3. Somebody with a job is safer, and somebody without a job waits twice as long. The rate at rest shows neither of these changes.

**A question without a right answer:** would you vote for this law? Would you still vote for it after you lost your job?""",
    """## 8. Does the rate ever reach zero in a real country?

Here is Spain, in blue, beside Japan.

**Predict:** in 35 years, what was the lowest unemployment rate of Spain? And the highest?

**Try this:** the black line is a level that you choose. Move **level** until it lies in the middle of the waves.""",
    ("python", 'pm.jobs(country="Spain", other="Japan").plot()'),
    """**What happened?** In Spain, the rate moved between 8 and 26 percent, around an average of 16. In Japan, it was never higher than 5.4 percent. Both have waves, but around very different levels, and none of them reached zero.

**Your task:** choose South Africa in the list below the graph, and then the United States. After 2010, the United States needed five years to go from 9.6 to 5.3 percent. Our island needs one year for almost the same way. The model keeps s and f the same in a crisis, and in a real crisis firms hire fewer people for a long time.

One number for a whole country hides a lot. These bars show the rate of all people beside the rate of people aged 15 to 24, in 2025:""",
    (
        "python",
        'rates = pm.data("unemployment")\nrates[rates.year == 2025].plot("unemployment", "youth_unemployment")',
    ),
    """In each of these five countries, unemployment of young people is between 1.6 and 2.4 times as high. The model cannot explain this, because all its people are the same.""",
    """## 9. Do rich countries have less unemployment?

Niger is one of the poorest countries of the world, and Japan is one of the richer ones.

**Predict:** which one had less unemployment in 2023?

Each point is a real country. The horizontal axis is income per person, and each step to the right is four times as much income. On the left side, the vertical axis is the unemployment rate. On the right side, it is the share of workers who work for themselves, such as small farmers, street sellers, and relatives who help without pay.""",
    ("python", 'pm.jobs().plot("world", country="Niger")'),
    """**What happened?** Niger had only 0.4 percent, and Japan had 2.6 percent. On the left side, the points have no clear direction. On the right side, they do: in poor countries, most people work for themselves.

These two facts belong together. Somebody who looks for a job for months has to eat during this time. Without savings or help, people cannot wait, so they start to sell or to farm something. The statistics then count them as people with a job.

So a low unemployment rate can be good news or bad news. Ask a second question: what kind of work do people have?

**Your task:** find your own country in the list. Is it above or below the black line on the right side? This line shows the average direction of the points.

These are the ten countries with the lowest unemployment rates of 2023. The black bar is the share of workers who work for themselves.

**Predict:** are these ten countries rich?""",
    ("python", 'pm.data("jobs").sort_values("unemployment").head(10).plot("unemployment", "self_employed")'),
    """**What happened?** Only Qatar and Bahrain are rich. In the other eight countries, more than half of the workers work for themselves. For the exact numbers, write `.table()` in place of `.plot("unemployment", "self_employed")`.""",
    """## 10. Your own experiment

1. The lowest wage is 5, and not 6. The bad year of Section 3 comes. Does anybody look for a job and find none? Use `pm.labor(floor=5).plot()`.
2. Workers lose their job twice as often, so s is 0.02. Predict the rate at rest. Does it double? Use `pm.jobs(s=0.02).plot("diagram")`.
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.""",
    """## 11. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. For the market, one line of mathematics is enough. Both equations give the same L, so 200 − 20 w = 20 + 10 w:""",
    (
        "python",
        'w = (200 - 20) / (20 + 10)\nL = 200 - 20 * w\n\nprint("wage:", w)\nprint("jobs:", L)',
    ),
    """The model of jobs needs a loop over the months. This command writes the program:""",
    ("python", "pm.jobs().python(months=36)"),
    """Here is the heart of it, with a graph:""",
    (
        "python",
        'import plotly.graph_objects as go\n\ns, f, u = 0.01, 0.19, 10\nmonths, rates = [], []\n\nfor month in range(37):\n    months.append(month)\n    rates.append(u)\n    u = u + s * (100 - u) - f * u\n\nfig = go.Figure()\nfig.add_scatter(x=months, y=rates, mode="lines")\nfig.update_layout(\n    title="Unemployment in Islandia",\n    xaxis_title="Month",\n    yaxis_title="Unemployment rate, u (percent)",\n    yaxis_rangemode="tozero",\n    template="plotly_white",\n)\nfig',
    ),
    """All three ways give the same rate after 12 months:""",
    (
        "python",
        'pm.table(\n    {\n        "your equation": islandia.simulate(months=12).data["u"].iloc[-1],\n        "one line": pm.jobs().simulate(months=12).data["u"].iloc[-1],\n        "plain Python": rates[12],\n    },\n    title="Unemployment rate after 12 months",\n    decimals=4,\n)',
    ),
    "**Sources:** the numbers on jobs come from the World Development Indicators of the World Bank (series SL.UEM.TOTL.ZS, SL.UEM.1524.ZS, and SL.EMP.SELF.ZS, CC BY 4.0). They are estimates of the International Labour Organization. Some countries ask their people only rarely, and a statistical model fills these gaps. A small difference between two countries may therefore mean nothing. The income of countries comes from the Penn World Table 11.0 (Feenstra, Inklaar and Timmer 2015, CC BY 4.0).",
]


MONEY = [
    f"""# Who makes prices rise?

{badge("try-the-model-of-money")}

Your grandparents paid less for bread than you do. Did somebody decide this? In this notebook you move the money of a small island and watch its prices. Then you find out who wins and who loses when prices rise, and why a government sometimes makes far too much money. At the end you meet real countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Twice as much new money, twice as much inflation?

The central bank of Islandia makes all the coins of the island. In a normal year it makes 5 percent more coins, and the island makes 3 percent more goods. **Inflation** is the growth of prices, in percent a year.

**Predict:** the bank now makes 10 percent more coins every year. Is inflation twice as high? And does the island make more goods?

**Try this:** move **money growth** from 5 to 10. The dashed lines show the years without the change.""",
    ("python", "pm.money().plot()"),
    """**What happened?** Inflation goes from 1.9 to 6.8 percent, so it is more than three times as high. The blue line does not move: more coins do not make more goods.

New coins have two jobs. Some of them pay for the new goods, and here this takes 3 percent. All the others only push prices up. With 5 percent, about 2 are left over. With 10 percent, about 7 are left over.

**Your task:** press **Back to the start**, and find the money growth that keeps prices still.""",
    """## 2. Write the rule yourself

How much do people pay in a year for the goods of the island? With M coins, and each of them pays for such goods V times, they pay M × V. With Y units of goods at a price of P, they pay P × Y. This is the same money, seen from two sides, so M × V = P × Y.

V counts only final goods that were made in this year. A coin that pays for the flour of a baker, or for an old boat, does not count.

`P = ?` asks the computer to find the price. Write the rule in normal mathematics.

**Predict:** use your head or a piece of paper. What does one unit of goods cost?""",
    (
        "python",
        'islandia = pm.learn.money("""\n    M = 342        # coins\n    V = 4          # how often a coin is spent in a year\n    Y = 684        # goods that the island makes\n    P = ?          # price of one unit\n    M V = P Y\n""")\n\nislandia.steps()',
    ),
    """One unit costs 2 coins.

One night, somebody puts a second coin next to every coin on the island.

**Predict:** are the people richer in the morning?""",
    ("python", "islandia.change(M=684).plot()"),
    """**What happened?** The price is now 4 coins. The island has the same boats and the same workers, so it has the same goods. If pay doubles too, a worker who got 12 coins now gets 24, and both buy 6 units.

This is why economists use two words. The **nominal** pay is the number of coins. The **real** pay is what the coins buy.

The same change as a table, with the changed rows in blue:""",
    ("python", "islandia.change(M=684).table()"),
    """**Try this:** move **Y** in the next graph to 1,368. What happens to the price when the island makes twice as many goods?""",
    ("python", "islandia.plot()"),
    """**What happened?** The price falls to 1. More goods alone make things cheaper. So when prices rise for many years, money has to grow faster than goods.

Be careful with one step. The rule M V = P Y is always true, but the model also says that V stays the same. You will see a country where it did not.""",
    """## 3. What does a loan really pay?

Somebody lends 100 coins for one year. Both sides expect prices to rise by 2 percent, and they agree on an interest rate of 4 percent. The first 2 points only make up for the higher prices. The other 2 points are the real gain.

**Predict:** prices rise by 7 percent, and nobody expected this. The lender still gets back 104 coins. Who is happy, the lender or the borrower?

**Try this:** move **π** from 2 to 7. The letter π stands for inflation.""",
    ("python", "pm.loan().plot()"),
    """**What happened?** The 104 coins buy only 48.6 units, and the lender gave away 50. The real rate is −3 percent. The borrower wins what the lender loses.

The two graphs do not fit exactly: from 50 to 48.6 units, it is 2.8 percent and not 3. The rule i = R + π is a short cut, and it is close when the numbers are low.

**Your task:** now move **expected π** to 7 too. Both sides know that prices will rise. Which interest rate do they agree on? Does the lender still lose?

The rate is now 9 percent, and the lender gets what both sides wanted. So the surprise makes winners and losers. Inflation that everybody expects does much less harm.""",
    """**Write it yourself:** the letter i is the rate that the bank announces, and R is the real rate. You can also type `pi` for π.

**Predict:** what is R when prices rise by 7 percent?""",
    (
        "python",
        'loan = pm.learn.loan("""\n    i = 4          # nominal rate, agreed at the start\n    π = 2          # inflation during the year\n    R = ?          # real rate of the lender\n    i = R + π\n""")\n\nloan.change(π=7).plot()',
    ),
    """**What happened?** Your equation gives −3 percent, and it has the same line as the graph before.

Here are the numbers in a table:""",
    ("python", "loan.change(π=7).table()"),
    """**Your task:** a loan is one promise in coins, and there are many others. Think of a pension, a rent, and a box of coins under the bed. Who loses in each case when prices rise by surprise?""",
    """## 4. Why would anybody make too much money?

The government of Islandia spends 20 percent of everything that the island makes. Taxes bring in 15 percent, and another country lends the other 5.

**Predict:** the other country stops lending, and the government pays with new coins. This is only 5 percent of output. How high is inflation?

**Try this:** move **ΔB**, the new loans, from 5 to 0.""",
    ("python", "pm.budget(loans=5).plot()"),
    """**What happened?** Inflation jumps to 21 percent. The government uses its new coins once, and every other coin pays for final goods four times a year. So the government needs many of them: 20 of every 100 coins are new.

Nobody got a tax bill. But read the sentence about the box with 100 coins. It could buy 50 units, and now it can buy 41. The people with coins have paid. Economists call this the **inflation tax**.

Next year, taxes bring in only 10 percent. New coins have to pay for twice as much.

**Predict:** is inflation twice as high as 21 percent, less than twice, or more? Change the 43, and run the cell.""",
    ("python", "pm.budget().predict(T=10, π=43)"),
    """**What happened?** Inflation is 62 percent, almost three times as high. The new coins push prices up, so the government needs even more coins for the same goods, and these push prices up again.

**Try this:** move **T** down to 0, step by step. Then go back to the start, and move **V** up. People who fear inflation spend their coins faster. What does this do to the dotted line, the limit?""",
    ("python", "pm.budget().plot()"),
    """**What happened?** The curve becomes steeper and steeper. At the limit, all coins of the island would have to be new. When people spend faster, the limit moves to the left, so new coins can pay for less.

**Write it yourself:** a budget has only three ways to pay.""",
    (
        "python",
        'budget = pm.learn.budget("""\n    G = 20                 # spending, in percent of output\n    T = 15                 # taxes\n    ΔB = 0                 # new loans\n    ΔM = ?                 # paid with new coins\n    G = T + ΔB + ΔM\n    V = 4                  # how often a coin is spent in a year\n    output growth = 3      # the island makes 3 percent more goods\n""")\n\nbudget.plot()',
    ),
    """**A question without a right answer:** the government can also spend less, or raise taxes. Which way would you choose, and who would pay then?""",
    """## 5. Did this ever happen?

In the early 1980s, Bolivia could not get new loans, and its taxes brought in very little. The government paid with new money.

**Predict:** in the worst year, by how many percent did prices rise: 100, 1,000, or 10,000?

On this scale, equal steps up are equal *percentages*, because the years are so different. The green line is money, and the black line is prices. The gray line shows the prices of Brazil.

**Try this:** press **Play**, or move the year.""",
    ("python", 'pm.money(country="Bolivia", other="Brazil").plot()'),
    """**What happened?** In 1985, prices rose by 11,750 percent, so they became 118 times as high. Prices followed money, but look at the sentence for 1985: prices rose even more than money. People spent their money on the day they got it, because it was worth less on the next day. So V went up, and here the simple model is wrong. In 1981, each peso paid for goods between 6 and 7 times a year. In 1985, it was about 29 times. Economists call such extreme inflation **hyperinflation**.

Now look at 1987. The amount of money almost doubled, and inflation was only 15 percent. Nobody was in a hurry to spend any more, so V went down.

**Your task:** find Israel, Peru, or Ukraine in the list. Did very high inflation end there too?""",
    """## 6. Do prices follow money in normal countries?

You see 90 countries, and each one is a point. The black line is the model: inflation is the growth of money minus the growth of output.

**Predict:** in which data is the link closer, in one year or in the average of 30 years?

**Try this:** press **Play**. The average covers more and more years.""",
    ("python", 'pm.money().plot("world", country="Bolivia")'),
    """**What happened?** In one year, the points are a wide cloud. In the average of 30 years, they come together: countries with more new money have more inflation. So the model is a guide for many years, and not for next year.

Two warnings:

- Most points are below the line. In many countries people keep more money in the bank as they get richer, so V falls slowly.
- The graph shows a link and not a cause. When prices rise, people also ask for larger loans, and the loans of banks are new money too.

**Your task:** move **output growth**. Which number brings the line into the middle of the points?

You need about 6. But in the middle of these countries, output grew by less than 4 percent a year. The rest is V, which fell by about 2 percent a year.""",
    """## 7. Do real banks pay enough?

Section 3 said that the interest rate should be higher where prices rise faster. Here are twelve countries, with averages of many years.

**Try this:** move **R** to 0. On this line, savings keep their value and gain nothing.""",
    ("python", 'pm.loan().plot("world", country="Türkiye")'),
    """**What happened?** Banks pay more where prices rise faster, as the model says. But in five of the twelve countries they paid less than inflation on average:

- In Bolivia, Kenya and Mexico, the gap was about 2 points a year or less.
- In Egypt it was about 4 points, and in Nigeria about 5.

Such gaps add up. After 23 years, money left in a bank in Egypt or Nigeria could buy less than half of what it bought at the start. Even the smaller gap in Mexico took more than a third.

And a surprise? Here is Türkiye, year by year.

**Predict:** in how many of these 30 years did savings in a bank lose value? Press **Play** and count.""",
    ("python", 'pm.loan(country="Türkiye").plot()'),
    """**What happened?** Savers lost in 6 of the 30 years. By far the worst one was 2022: prices rose by 72 percent, and banks paid 27. After one year, the savings could buy about a quarter less. This is the lender of Section 3 in real life.""",
    """## 8. Can new money also bring jobs?

So far, money changed only prices. Over many years, this is a good first answer. But some prices and wages stay the same for a while, because people have a contract.

Firms on this island need fewer people than before. A contract says that each worker gets 12 coins, and this buys 6 units. So the wage cannot fall, and 30 people find no job.

Now new coins push all prices up by 20 percent. The same 12 coins buy only 5 units.

**Predict:** what happens to the number of jobs?

**Try this:** move **floor**, the lowest wage in goods, from 6 to 5.""",
    ("python", "pm.labor(floor=6, demand=170).plot()"),
    """**What happened?** 20 more people have a job, although nobody changed a contract. The price of this: the 50 people who already had a job can buy less.

It works only until the next contract. Then workers ask for more coins, because everything costs more. In the long run, only the higher prices are left.""",
    """## 9. Your own experiment

1. The central bank stops and makes no new coins at all. The island still makes more goods each year. What do prices do? Use `pm.money(money=0).plot()`.
2. The bank makes *fewer* coins than people expected, so inflation is lower than both sides of a loan thought. Who wins now? Use `pm.loan(expected=5, inflation=1).plot()`.
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.""",
    """## 10. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. One loop follows money, goods, and prices for ten years:""",
    (
        "python",
        'import plotly.graph_objects as go\n\nM, V, Y = 342, 4, 684\nyears, prices = [], []\n\nfor year in range(11):\n    years.append(year)\n    prices.append(M * V / Y)\n    M = M * 1.05  # 5 percent more coins\n    Y = Y * 1.03  # 3 percent more goods\n\nfig = go.Figure()\nfig.add_scatter(x=years, y=prices, mode="lines+markers")\nfig.update_layout(\n    title="Prices in Islandia",\n    xaxis_title="Year",\n    yaxis_title="Price of one unit, P (coins)",\n    template="plotly_white",\n)\nfig',
    ),
    """The budget needs a function. It turns the hole in the budget into inflation, in three small steps:""",
    (
        "python",
        'def inflation(hole, V=4, growth=3):\n    new = V * hole  # new ones among every 100 coins\n    money = 100 / (100 - new)  # how many times as much money as before\n    return 100 * money / (1 + growth / 100) - 100\n\n\nfor hole in [5, 10, 15, 20]:\n    print(f"{hole} percent of output: inflation of {inflation(hole):.0f} percent")',
    ),
    """Both ways give the same results:""",
    (
        "python",
        'pm.table(\n    {\n        "": ["price after ten years", "inflation with a hole of 10"],\n        "one line": [pm.money().simulate(years=10).data["P"].iloc[-1], pm.budget(T=10)["π"]],\n        "plain Python": [prices[-1], inflation(10)],\n    },\n    title="Two ways, one result",\n    decimals=4,\n)',
    ),
    "**Sources:** the numbers on money, prices, and interest come from the World Development Indicators of the World Bank (series FM.LBL.BMNY.ZG, FM.LBL.BMNY.CN, FP.CPI.TOTL.ZG, and FR.INR.DPST, CC BY 4.0), which takes them from the International Monetary Fund. Money means cash and most deposits in banks. It is counted at the end of a year, and prices are averages of a year, so the two do not fit exactly when prices change fast. The two numbers for V in Bolivia use averages of the year for both. They are calculated from Table 1.9 of Morales and Sachs, “An Overview of Macroeconomic Performance” (University of Chicago Press, 1990), page 168. The growth of output comes from the Penn World Table 11.0 (Feenstra, Inklaar and Timmer 2015, CC BY 4.0).",
]


MOVE = [
    f"""# What happens if ...?

{badge("move-an-economy")}

Ten small economies stand in this notebook. Each one opens with one short line, and each one has sliders. You move something, and the economy answers.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. Read the question first, and say your answer aloud before you move a slider.

The graphs need the internet once, to load the drawing library. After that, the sliders work inside your browser.""",
    ("python", INSTALL),
    AGAIN,
    """# Many years

## 1. Is one percent a small difference?

Two islands start with the same income. One grows by 1 percent a year, and the other by 3 percent.

**Predict:** how many times as rich is the second island after 60 years? Replace the 2 by your own number, and run the cell. Then move **second** to 2, and to 5.""",
    ("python", "pm.growth(1, 3).predict(gap=2)"),
    """**What happened?** A small difference becomes large, because each year grows on top of the years before. Switch the ratio scale on: steady growth becomes a straight line.""",
    """## 2. What happens after a storm?

A storm breaks seven of the eight tools of each person. People save 20 percent of their income to make new tools, and 10 percent of the tools wear out each year.

**Predict:** does the island ever come back to its old income? When does its income grow fastest? Press **Play** and watch the thick bar between the two lines. It shows how many tools the island gains in a year.""",
    ("python", "pm.saving(k=1).plot()"),
    """**What happened?** Income grows fastest right after the storm, by 9.1 percent in the first year. The bar stays almost the same for some years, but each new tool helps less than the one before. Later the bar becomes short, because more and more new tools only replace worn ones. The island comes closer and closer to its old income of 4.""",
    """## 3. Can an island save its way to endless growth?

Now nothing breaks, but people save 30 percent and not 20 percent.

**Predict:** income is 4 today. Where does it come to rest? Change the 6, and run the cell.""",
    ("python", 'pm.saving().predict(s=0.3, y=6, after="rest")'),
    """The next graph shows why. Press **Play**, and watch the thick bar again.""",
    ("python", "pm.saving().change(s=0.3).plot()"),
    """**What happened?** Income rises, and then it rests again, at a higher level. Saving more helps once. But people cannot use the part that they save.

**Your task:** the next graph shows the income at rest, y*, and the part that people can consume, c*. Find the saving rate **s** that gives them the most.""",
    ("python", 'pm.saving().plot("rest")'),
    """## 4. What if more people look for new ideas?

Five percent of the people do research. Now it becomes ten percent. A researcher makes no goods, but everybody can use a new idea.

**Predict:** is income in the first year "up", "down", or the "same"? Write your word in the cell.""",
    ("python", 'pm.ideas().predict(share=0.1, y="up", after=1)'),
    """And later? This graph shows 100 years. Move **share** too: can a country do too much research?""",
    ("python", "pm.ideas().change(share=0.1).plot()"),
    """**What happened?** Income falls at once, and later the island passes its old path. Growth is faster for a long time, and then it slowly comes back to the old one. It never fades to zero, because everybody can use an idea at the same time, and because the number of researchers grows every year.""",
    """Now put two islands side by side. One lost most of its tools in a storm and saves for new ones. The other one looks for new ideas.

**Predict:** whose income has grown more after 20 years? And which island still grows after 150 years?""",
    ("python", "pm.ideas().compare(pm.saving(k=1)).plot()"),
    """**What happened?** Both lines start at 100, so they show how much each income has grown, and not who is richer. Saving brings fast growth that fades, because more and more new tools only replace worn ones. Growth from ideas is slow, but it does not fade: everybody can use every idea, and the number of researchers grows with the number of people.""",
    """## 5. Why is the unemployment rate never zero?

Each month, 1 percent of the workers lose their job, and 19 percent of the unemployed people find one.

**Predict:** the rate starts at 10 percent. Where does it go?""",
    ("python", "pm.jobs().plot()"),
    """Now both numbers are half as large: fewer people lose their job, and fewer people find one.

**Predict:** where does the rate come to rest now? And what changes for a person without a job?""",
    ("python", 'pm.jobs().predict(s=0.005, f=0.095, u=2.5, after="rest")'),
    """**What happened?** People lose jobs all the time, so somebody is always searching. When both numbers are half as large, the rate stays at 5 percent, but on average, each search takes twice as long.""",
    """## 6. What if the wage cannot fall?

Firms need fewer people. In this graph the wage cannot go below 6.

**Try this:** read how many people find no job. Then move **floor** to 0, so that the wage can fall. What do the workers win, and what do they lose?""",
    ("python", "pm.labor(floor=6).change(demand=170).plot()"),
    """# Good years and bad years

## 7. Along the line, or the whole line?

A higher real interest rate R makes loans expensive, so people spend less. The output gap x says how far output is above or below its normal level, in percent.

**Try this:** move **R**, and then move the demand shock **a**. Which one moves the point along the line, and which one moves the whole line? The notebook [Interest rates and spending](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/interest-rates-and-spending.ipynb) shows who buys less, and why.""",
    ("python", "pm.spending().plot()"),
    """## 8. You are the central bank

People lose confidence, and demand falls by 2 percent.

**Your task:** find the interest rate **i** that brings the output gap back to zero. A green star tells you when you hit it. Then set **a** to −10. Can you still do it?""",
    ("python", "pm.policy().change(a=-2).plot()"),
    """**What happened?** A rate of 3 percent closes the gap. For the large shock, even a rate of zero is not low enough. This happened to many central banks after 2008. In the notebook [Run the central bank](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-central-bank.ipynb), you find out how much a central bank can do, and what happens when its help comes late.""",
    """## 9. What does it cost to bring inflation down?

Fuel becomes expensive, and inflation jumps from 2 to 4 percent. In this model it stays there, because people expect next year what they saw this year.

**Your task:** bring inflation back to 2 percent with the output gap **x** and its **years**. Find two ways. The line under the title says what each way costs. It adds up the gaps of all bad years, without the minus sign, and this sum is called the **cumulative shortfall**. A year with output 1 percent below normal counts as 1 **percentage-point year**.""",
    ("python", "pm.inflation(e=2).plot()"),
    """**What happened?** One very bad year and four slightly bad years cost the same: both have a cumulative shortfall of 4 percentage-point years. In the notebook [When prices speed up](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/when-prices-speed-up.ipynb), you find out why prices do not slow down by themselves, and how people who trust their bank change this.""",
    """## 10. A shock from start to end

Now everything works together. Inflation rises by itself, the central bank answers, and output falls.

**Predict:** how do inflation and output come back? Press **Play**.""",
    ("python", "pm.shocks(e=3).plot()"),
    """**Try this:** move **m**. A strict central bank has a large m. Inflation rises less, but what happens to output in the first year? And is the cumulative shortfall of all years smaller?

The next graph has a different shock: four good years.""",
    ("python", "pm.shocks(a=2, years=4).plot()"),
    """**What happened?** The boom feels good, and inflation rises slowly. When it ends, output falls below its normal level, until inflation is back. Over all years, the good years and the bad years cancel out. In the notebook [When a shock hits an island](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/when-a-shock-hits.ipynb), you find out which shock is easy for a central bank, and what happens when its rate is already at zero.""",
    """## 11. When does public debt stop growing?

The debt of the government is half of what the island produces in one year. Output grows by 5 percent, and loans cost 4 percent. In this model, you write 4 percent as 0.04, because the rate multiplies the debt.

**Try this:** where does the debt come to rest?""",
    ("python", "pm.debt().plot()"),
    """**Predict:** the interest rate rises to 6 percent. How large is the debt after 60 years? 1 means 100 percent of output.""",
    ("python", "pm.debt().predict(i=0.06, debt=1, after=60)"),
    """**What happened?** As long as growth is above the interest rate, the debt ratio comes to rest. When the interest rate is higher than the growth rate, the ratio rises faster and faster. The notebook [Can a government borrow forever?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/can-a-government-borrow-forever.ipynb) tells the whole story, with nervous lenders and real governments.""",
    """# Write a model yourself

Every graph above comes from a few equations. You can type them in normal mathematics, change them, and get the same graph. This is the model of section 10:""",
    (
        "python",
        """island = pm.learn.shocks(\"\"\"
    b = 2                          # interest sensitivity
    m = 1/2                        # how strongly the central bank answers
    v = 1/2                        # how strongly inflation answers to the gap
    target = 2                     # inflation target
    past π = 2                     # inflation of last year
    a = 0                          # demand shock
    e = 0                          # price shock
    x = a - b m (π - target)       # output gap
    π = past π + v x + e           # inflation
\"\"\")

island.equations()""",
    ),
    "What do you expect in the first year after a price shock of 3? Change the 5, and run the cell.",
    ("python", "island.predict(e=3, π=5)"),
    ("python", 'island.change("e = 3").plot()'),
    """## Extra: the same model in plain Python

You can skip this part. The library writes the program for you:""",
    ("python", "pm.saving(k=1).python(years=60)"),
    "And these are the years as a table:",
    ("python", "pm.saving(k=1).simulate(years=10).table()"),
]

WORLD = [
    f"""# Money, trade, and the whole economy

{badge("money-trade-and-the-world")}

This notebook has six more economies that you can move. They show what a country makes, what its money is worth, and what it gains from other countries.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. When a cell asks for a prediction, change it first and then run the cell.""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Does buying from abroad make a country richer or poorer?

GDP is the value of all final goods and services that the island makes in a year. Flour for bread is not final, because it is inside the bread. Here GDP is 400.

A bakery on Islandia buys an oven from another country. The oven costs 10, so investment **I** rises from 80 to 90, and imports rise from 72 to 82.

**Predict:** does GDP go "up", "down", or stay the "same"?""",
    ("python", 'pm.accounts().predict(I=90, imports=82, Y="up")'),
    """**What happened?** The new oven is a part of I. But nobody on the island made it, so the imports take it out again. GDP counts only what the island makes.

**Try this:** make GDP larger with one slider. Which sliders can do it?""",
    ("python", "pm.accounts().plot()"),
    """## 2. More goods, or only higher prices?

**Predict:** all prices double. What happens to nominal GDP, and what happens to real GDP? Say it aloud, and then move **P** to 2.""",
    ("python", 'pm.accounts().plot("prices")'),
    """**What happened?** Nominal GDP doubles, and the island makes the same goods as before. That is why we use real GDP when we compare years.""",
    """## 3. How much money is too much?

The amount of money grows by 10 percent a year, and output grows by 3 percent.

**Predict:** how fast do prices rise? Change the 10, and run the cell.""",
    ("python", "pm.money(money=10, output=3).predict(π=10)"),
    """**What happened?** Part of the new money pays for the new goods. The rest makes prices rise, by almost 10 − 3 = 7 percent a year.

**Your task:** find the growth of money that keeps prices still. Then switch the ratio scale on.""",
    ("python", "pm.money(money=10, output=3).plot()"),
    """## 4. What is a bad year?

The island made 684 units last year, and its trend grows by 3 percent a year. In a bad year, output is below this trend. In a deep one, it is 4 percent below.

**Predict:** the unemployment rate is 5 percent in a normal year. How high is it in the deep bad year?""",
    ("python", "pm.cycle().predict(x=-4, u=9)"),
    """**What happened?** In this model, output that is 1 percent further below its trend means half a point more unemployment. So a gap of −4 percent gives 5 + 2 = 7 percent.

**Your task:** the graph opens with a gap **x** of −2. Output still grows in year 1. Is this a good year or a bad year? Then find the gap at which output starts to fall.""",
    ("python", "pm.cycle().plot()"),
    """## 5. Why does a strong country trade with a weak one?

In one week, a worker of Mainland catches 16 baskets of fish or makes 8 pairs of shoes. A worker of Islandia catches only 4 baskets or makes 1 pair. Mainland is better at both.

**Predict:** can Islandia still offer something to Mainland? Move the world price **p** of a pair of shoes. For which prices can both have more than alone?""",
    ("python", "pm.trade().plot()"),
    """**What happened?** Both win when the price is between 2 and 4 baskets. For one pair, Islandia gives up 4 baskets of fish and Mainland only 2. So Mainland makes shoes, and Islandia fishes. Economists call this *comparative advantage*.

**Your task:** move workers to other jobs, until the world has more fish *and* more shoes. Nobody works more.""",
    ("python", 'pm.trade().plot("workers")'),
    """**Write it yourself:** the price of a pair is what a worker gives up to make it. Change the numbers, and see when shoes become cheap.""",
    (
        "python",
        """worker = pm.learn.trade(\"\"\"
    fish = 4
    shoes = 1
    price of shoes = fish / shoes
\"\"\")

worker.plot()""",
    ),
    """A whole lesson about trade, with the people who win and the people who lose, is in [What can a small island sell?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/what-can-an-island-sell.ipynb)""",
    """## 6. What is a currency worth?

The same basket of goods costs 2 coins on Islandia and 200 notes on Mainland, where people pay with paper. So one coin is worth 100 notes, and the basket costs the same everywhere.

**Predict:** prices on Islandia double. What is a coin worth then?""",
    ("python", 'pm.currency().predict("prices = 4", "normal E = 200")'),
    """## 7. Can a country choose everything?

Islandia keeps the value of its currency fixed, and money can cross the border freely. Then the interest rate abroad rises from 4 to 5 percent.

**Predict:** what happens to the output of Islandia? Change the "same" to "up" or "down" if you like.""",
    ("python", 'pm.currency().predict(foreign=5, x="same")'),
    """**What happened?** With a lower interest rate at home, everybody would move their money abroad. To keep the currency fixed, Islandia has to take the higher rate too, and people spend less.

**Your task:** save the output of Islandia. Use the two boxes, and say what the island gives up each time.""",
    ("python", "pm.currency().change(foreign=5).plot()"),
    """**What happened?** A country can have two of these three things: a fixed currency, an open border for money, and its own interest rate. It cannot have all three. A whole lesson about currencies, with a box of notes that runs empty and with real countries, is in [What is a coin worth?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/what-is-a-coin-worth.ipynb)""",
    """## 8. The whole economy

Now saving, tools, inflation, and the central bank work together.

**Predict:** a price shock makes the island poorer for some time. Is output still lower after 40 years?""",
    ("python", 'pm.economy().predict(e=3, Y="down", after=40)'),
    """And when the island puts 30 percent of its path into new tools every year, and not 20 percent?""",
    ("python", 'pm.economy().predict(s=0.3, Y="same", after=40)'),
    """**What happened?** Shocks pass, and only a tiny mark is left. Saving and productivity move the path of the island, so their effect stays.

Here you can try everything at once. A whole lesson about this island, with a crisis of banks, a plan for the government, and a final project, is in [Run the whole economy](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-whole-economy.ipynb).""",
    ("python", "pm.economy().plot()"),
    """## 9. Your turn: 20 years of surprises

You are the central bank of Islandia. Each year brings news, or no news. Then you choose the real interest rate **R**: a high rate slows spending, and a low rate pushes it. Try to keep inflation near 2 percent and the output gap near 0. The gray line is a simple rule that never sleeps.

**Predict:** after which kind of news can you keep inflation *and* output calm, both at the same time?""",
    ("python", 'pm.economy(surprises=7).plot("game")'),
    """**What happened?** When people suddenly buy more or less, the right rate cancels the whole surprise. When fuel becomes expensive, you have to choose: accept more inflation, or accept less output.

**In class:** everybody who writes 7 gets the same 20 years, so you can compare your results. Another number brings another history.

You can also play with a list of rates, one for each year. A year without a number keeps the last rate:""",
    ("python", "pm.economy(surprises=7).simulate(R=[2, 2, 4, 4, 2, 3, 3, 2])"),
    """**Your last task:** choose a shock and a change that stays. Write down what you expect for income, inflation, and the output gap. Then move the sliders, and explain what surprised you.

# Write a model yourself

This is the equation of money. **P = ?** asks for the price level. You do not need to solve the equation, because the library finds the answer.""",
    (
        "python",
        """island = pm.learn.money(\"\"\"
    M = 100                                 # amount of money
    V = 4                                   # how often a coin is spent in a year
    Y = 200                                 # output
    P = ?                                   # price level
    M V = P Y
    money growth = 10                       # percent a year
    output growth = 3                       # percent a year
    ΔM = money growth / 100 × M
    ΔY = output growth / 100 × Y
\"\"\")

island.steps()""",
    ),
    ("python", "island.plot()"),
    """## Extra: the same model in plain Python

You can skip this part. The library writes the program for you:""",
    ("python", "pm.money(money=10, output=3).python(years=10)"),
]

REAL = [
    f"""# Do the models work in real countries?

{badge("models-and-real-countries")}

A model is a small story about a large world. In this notebook you check seven of these stories with real numbers. Every graph has a list of countries, so look for your own.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. Answer each question aloud before you move something.

The numbers come from three databases: the Maddison Project Database 2023, the World Development Indicators of the World Bank, and the Penn World Table 11.0. All of them allow everybody to use them, with credit to the source.""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Who became rich?

Each point is a country. From left to right you see its income in 1950, and from bottom to top its income in a later year. Each step on an axis is four times as much income.

**Predict:** will the rich countries of 1950 also be the rich countries of 2022? Which countries will surprise you?

Press **Play**, and follow South Korea.""",
    ("python", 'pm.growth().plot("world", country="South Korea")'),
    """**What happened?** Most countries have much more income than in 1950, but some have less. A few poor countries became rich, and many others stayed poor.

**Your task:** find your own country with the list. Did it move up more or less than its neighbors in the picture?""",
    """## 2. How fast is fast?

In the middle of the 1950s, people in South Korea had less income than people in Ghana. The black line shows an economy that starts like South Korea in 1870 and grows by the same percentage every year.

**Predict:** which steady growth brings South Korea from its first income to its income of 2022: 3, 6, or 9 percent a year? Move **growth** until you find it.

**Try this:** tick **Ratio scale**. Steady growth is a straight line now. When was South Korea faster than its average?""",
    ("python", 'pm.growth(country="South Korea", other="Ghana").plot()'),
    """**What happened?** Fifty times the income needs only 2.6 percent a year, because it lasted 152 years. A small percentage is a very large change after a long time.

But the growth was not steady. Most of it came after 1960, and those years were much faster than the average.""",
    """## 3. Do poor countries catch up?

The model of saving says: a country far below its own resting point grows fast, and it slows down when it comes closer.

**Predict:** did the poor countries of 1960 grow faster than the rich ones?

Look at all points first. Then look only at the orange points. These are the 20 countries that founded the OECD, a club of mostly rich countries.""",
    ("python", 'pm.saving().plot("world", country="Japan")'),
    """**What happened?** Among the founders of the OECD, the poorer countries grew faster and came closer to the richer ones. Among all countries, there is almost no such rule.

This does not break the model. The model does not say that all countries go to the same income. Each country goes to its *own* resting point, which depends on its saving and its productivity. Countries with similar resting points catch up with each other, and the others do not have to.""",
    """## 4. Who buys what a country makes?

These are the parts of the GDP of Bolivia. All numbers are in percent of GDP, so together they are close to 100.

**Predict:** which part is the largest in every country? Then go to three other countries with the list, and look for one that sells more to other countries than it buys from them.""",
    ("python", 'pm.accounts(country="Bolivia").plot()'),
    """**What happened?** What people buy is the largest part almost everywhere. The other parts differ a lot. In Singapore, exports are larger than the whole GDP. This is possible because many goods arrive from other countries, get a small change, and leave again. The imports take them out.""",
    """## 5. Who sells more than it buys?

Each point is a country. A country above the line sells more to the others than it buys from them.

**Predict:** do large countries trade a larger or a smaller part of their GDP than small countries? Find the United States, and then a small country such as Belgium.

**Try this:** press **Play**. Does your country cross the line?""",
    ("python", 'pm.trade().plot("world", country="Japan")'),
    """**What happened?** A large country finds most goods at home, so it trades a smaller part of its GDP. Many countries stay below the line for years. They pay with borrowed money, or with money that people send home from abroad.""",
    """## 6. Do prices follow money?

The model says: inflation is the growth of money minus the growth of output. This is the black line. In the first graph, each point shows only one year.

**Predict:** do the points come closer to the line when each point is an average over many years?

Press **Play**, and read how far the countries are from the line.""",
    ("python", 'pm.money().plot("world", country="Bolivia")'),
    """**What happened?** In a single year, the growth of money usually says little about inflation. Over many years, the countries with fast money are also the countries with fast prices.

But look again after 30 years. Most points are *below* the line, so prices rose less than the model says. When people hold more money for each good that they buy, V falls. The model keeps V still.""",
    """## 7. What happens to a currency when prices rise?

When prices at home rise faster than in the United States, the model says that a dollar becomes more expensive by the same percentage.

**Predict:** is this true in one year? And over 30 years?""",
    ("python", 'pm.currency().plot("world", country="Mexico")'),
    """**What happened?** In one year, a currency can go anywhere. Over 30 years, almost all countries are close to the line. This model is a good guide for the long run and a bad guide for next year.""",
    """## 8. When were the bad years?

The blue line is the output of Japan. The black line is its trend, and the bars show the distance between the two.

Nobody can see a trend. Economists have to choose how much it may bend.

**Predict:** you let the trend bend more. Do the bad years become worse or milder? Move **bend** to find out.""",
    ("python", 'pm.cycle(country="Japan").plot()'),
    """**What happened?** With a straight trend, Japan has one very long good time and then a very long bad time. With a trend that bends, only short bad times are left, such as 2009 and 2020. The numbers of output did not change. Your choice of the trend did.

**Your task:** write the name of your own country in the cell above, and run it again. Which bad years stay bad with every trend? The notebook [Good years and bad years](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/good-and-bad-years.ipynb) goes on from here.""",
    """## Use your own numbers

`pm.data()` lists the tables behind these graphs, and each table is ready for your own questions.""",
    ("python", 'spending = pm.data("spending")\nspending[spending.country == "Kenya"].tail()'),
    """You can also give the numbers of any economy to the graph of good and bad years, one number for each year:""",
    ("python", 'pm.cycle(output=[100, 103, 107, 104, 105, 110, 114, 118, 113, 117], name="My town").plot()'),
]

COUNT = [
    f"""# What does a whole country make?

{badge("count-an-economy")}

A country makes bread, haircuts, houses, and software. How can one number stand for all of it? In this notebook you decide what belongs to this number, and you see how it can mislead you. Then you turn a simple sum into your first model.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. What belongs to the number?

Take every good and every service that a country makes in a year for its final users, and add up their prices. This is **gross domestic product**, or **GDP**. A final user is somebody who does not turn the good into another one. This notebook also says **output**, which means the same.

Eleven things happened on the island of Islandia this year.

**Predict:** how many of the eleven belong to GDP?

**Try this:** tick what belongs to GDP. When you have decided about all eleven, tick **check** and read the reasons.""",
    ("python", 'pm.accounts().plot("counts")'),
    """**What happened?** Five things count. The flour does not, because the price of the bread already pays for it. The old bicycle, the gift, and the pension only change hands. The phone was made in another country. And home cooking is real work, but GDP leaves it out, because nobody pays for it.

**A question without a right answer:** should home cooking count? How would you find its value?""",
    """## 2. Who buys what the island makes?

GDP is also the sum of what is bought: by families (**C**), by firms (**I**, for new tools and buildings), by the government (**G**), and by other countries (**exports**). Some of these goods came from abroad, so the **imports** go out again.

The first line below gives the numbers of the island a name, `island`. After that, the name is enough.

A firm on the island now buys a machine for 10 from another country. So **I** goes from 80 to 90, and imports go from 72 to 82.

**Predict:** does GDP go "up", "down", or stay the "same"? Change the word in the last line, and run the cell.""",
    (
        "python",
        """island = pm.accounts(C=240, I=80, G=72, exports=80, imports=72)
island.predict(I=90, imports=82, Y="up")""",
    ),
    """**What happened?** GDP stays at 400. The machine is a part of I, but nobody on the island made it, so the imports take it out again.

**Try this:** make GDP larger with one slider only. Which sliders can do it? And what would have to happen on the island?""",
    ("python", "island.plot()"),
    """## 3. More goods, or only higher prices?

Tonight, all prices on the island double.

**Predict:** what happens to GDP in coins, and what happens to the number of goods?

**Try this:** move **P**, the price of one unit, from 1 to 2.""",
    ("python", 'island.plot("prices")'),
    """**What happened?** GDP in coins is called **nominal GDP**, and it doubles. **Real GDP** counts everything with the prices of one fixed year, and it does not move, because the island makes the same goods. To compare two years, always ask for real GDP.""",
    """## 4. Your first model

So far, this is only a sum, and a sum is always right. It cannot tell you what people will do. A **model** adds ideas about the island that could be wrong:

- The island has all its people at work, so it can make 400 units and not more.
- Families always buy the same share of output, 60 percent.

What families, the government, and other countries do not take is left for new tools.

You write a model in normal mathematics. To multiply two names, leave a space between them. Everything after `#` is a note for people, and the graph uses it as a name.""",
    (
        "python",
        '''islandia = pm.learn.model("""
    Y = 400               # output
    share = 0.6           # what families buy, as a part of output
    G = 72                # government purchases
    NX = 8                # net exports
    C = share Y           # consumption
    I = Y - C - G - NX    # new tools
""", name="Islandia")

islandia.steps()''',
    ),
    """The government wants to pay for more lessons in schools. **G** goes from 72 to 96.

**Predict:** how many new tools are left? Change the 80, and run the cell.""",
    ("python", "islandia.predict(G=96, I=80)"),
    """**What happened?** New tools fall from 80 to 56. The 24 units of new lessons need people, and all people were already at work, so fewer of them make tools.

Now go back to the sum: write `island.plot()` in a new cell, and move G to 96. There, GDP rises to 424. Both use the same equation. The difference is the idea that the island cannot make more than 400.

**Try this:** move **share** to 0.5. What moves now, only the point or the whole line? Why?""",
    ("python", 'islandia.plot(x="G", y="I")'),
    """**What happened?** A change of G moves the point along the line, because G stands on the axis. A change of the share moves the whole line: when families buy less, more is left for new tools at every G.""",
    """## 5. Who buys in real countries?

Here all numbers are in percent of GDP. In the data, investment (**I**) also holds what the government builds, such as roads.

**Predict:** in which country do families buy the larger share of GDP, in Ghana or in China?

**Try this:** read the sentence under the title. Then go to China with the list, and to your own country.""",
    ("python", 'pm.accounts(country="Ghana").plot()'),
    """**What happened?** Families in Ghana spend 85 percent of GDP, and families in China 40 percent. In the middle of 132 countries, it is 62 percent, close to Islandia.

Some countries open with an older year. The parts come from different offices, and in 2023 they do not always add up to 100. The sentence tells you when this happens.""",
    """## 6. Is the rule of the model true?

Our model says that families buy the same share in every year. A rule about people can be wrong, and data can show it.

**Predict:** is the blue line of China flat?

**Try this:** move **share** until the rule misses by as little as possible. Then choose France in the list, and do the same.""",
    ("python", 'pm.accounts(country="China").plot("years")'),
    """**What happened?** In France, a share of 55 percent misses by only about 0.6 of a point. In China, even the best share, 44 percent, misses by 5 points, because the line fell from 1983 to 2010.

A rule that fails is not useless, because it tells you what to ask next. What happened in China in those years?""",
    """## 7. Real countries: more goods, or higher prices?

Each bar is one year. Blue is the growth of real output, gray is the growth of prices, and the black mark is the growth in money.

**Predict:** in 2023, GDP of Germany in euros grew by 6 percent. Did people in Germany make more goods than the year before?""",
    ("python", 'pm.accounts(country="Germany").plot("prices")'),
    """**What happened?** They made fewer goods. Real output fell by 1 percent. All the growth in euros came from prices, which were 7.2 percent higher than in 2022.

**Your task:** find a country and a year in which almost all of the growth in money was more goods. Then find one in which almost all of it was higher prices.""",
    """## 8. The same income, but other prices

With the exchange rate, income per person in India was 2,442 dollars in 2023. In the United States, it was 82,587 dollars, almost 34 times as much. But a meal or a haircut costs less in India.

**Predict:** how wide is the gap when we count the goods of both countries with the same prices? Is it 34 times, 20 times, or 8 times?""",
    ("python", 'pm.accounts().plot("world", country="India")'),
    """**What happened?** About 8 times. Goods for 100 dollars in the United States cost about 25 dollars in India. The gap is still very large, but it is not 34.

A point above the black line is a country with lower prices than the United States. In 2023, almost all countries were above it, and most poor countries were far above it.

**Try this:** choose Japan, and press **Play**. In 2000, were the prices of all output in Japan higher than in the United States, or lower?""",
    """## 9. Your own experiment

1. Change the first line of Section 2, and build an island that buys more from others than it sells to them. What is NX? Is this island poorer because of it?
2. Net exports rise from 8 to 18. Begin with the sum of Section 2, and leave C, I, and G as they are. Which output do you get? Check it with `island.change(exports=90).plot()`. Then predict the new tools in your model of Section 4, and check them with `islandia.change(NX=18).plot()`. Why do the sum and the model not agree?
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.

**Where to go next:** why does the island make 400 units, and why does another country make more? [Why are some countries richer than others?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-production-model.ipynb)""",
    """## 10. Extra: the same count in plain Python

You can skip this part. It counts a small island by hand, and it needs only three ideas:

- A **variable** is a name for a value: `year = 1`.
- A **list** holds several values in a fixed order: `[2, 1, 1, 3]`.
- `sum(...)` adds up. `zip` walks through two lists at the same time.

The island makes four goods. In the second year it gives four more lessons, and two of the prices rise.""",
    (
        "python",
        """goods = ["fish", "bread", "tools", "lessons"]

amounts_1, prices_1 = [100, 48, 80, 24], [2, 1, 1, 3]
amounts_2, prices_2 = [100, 48, 80, 28], [2.2, 1, 1.1, 3]


def value(amounts, prices):
    return sum(a * p for a, p in zip(amounts, prices))


pm.table(
    {
        "year 1, in its own prices": value(amounts_1, prices_1),
        "year 2, in its own prices (nominal)": value(amounts_2, prices_2),
        "year 2, in the prices of year 1 (real)": value(amounts_2, prices_1),
    },
    title="GDP of the small island, in coins",
    decimals=0,
)""",
    ),
    """In coins, GDP grew by 10 percent, from 400 to 440. In the prices of year 1, it grew by only 3 percent, from 400 to 412. The rest is higher prices.

**Predict:** what if you use the prices of year 2 for both years? Is real growth still 3 percent?""",
    (
        "python",
        """old_prices = 100 * (value(amounts_2, prices_1) / value(amounts_1, prices_1) - 1)
new_prices = 100 * (value(amounts_2, prices_2) / value(amounts_1, prices_2) - 1)

pm.table(
    {"with the prices of year 1": old_prices, "with the prices of year 2": new_prices},
    title="Growth of real GDP in percent",
    decimals=1,
)""",
    ),
    """**What happened?** Real growth is 2.8 percent now, and not 3.0. Lessons are what grew, and at the new prices they are a smaller part of the total. So even real GDP depends on a choice, the **base year**. Offices of statistics change their base year often, because small differences add up over the years.

The library agrees with your count, because the island of Section 2 has the same GDP:""",
    (
        "python",
        """pm.table(
    {"your count": value(amounts_1, prices_1), "the library": island.Y},
    title="GDP in year 1",
    decimals=0,
)""",
    ),
    """**Sources:** the parts of GDP, growth, prices, and income per person come from the World Development Indicators of the World Bank (series NE.CON.PRVT.ZS, NE.GDI.TOTL.ZS, NE.CON.GOVT.ZS, NE.EXP.GNFS.ZS, NE.IMP.GNFS.ZS, NY.GDP.MKTP.KD.ZG, NY.GDP.DEFL.KD.ZG, NY.GDP.MKTP.CD, NY.GDP.MKTP.PP.CD, and SP.POP.TOTL, CC BY 4.0). Common prices are the prices of the United States. They come from surveys of many goods, so they are careful estimates and not exact counts.""",
]

YEARS = [
    f"""# Good years and bad years

{badge("good-and-bad-years")}

Output grows, and more people are without a job. How can both be true in the same year? In this notebook you learn to see a bad year before output falls. You build a slump of three years, you count what it costs, and you look for bad years in real countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. A year with more output

Last year, the island of Islandia made 684 units of goods and services. This year it makes 690.

But the island could have made more. It has more people than last year, and with better ideas, each of them could make a little more. At the usual speed of work, this gives 705 units. So output is 2 percent below what is possible. We call this distance the **output gap** and write it as **x**.

**Predict:** last year, 5 percent of the workers had no job. Does this number go "up", "down", or stay the "same"? Change the word, and run the cell.""",
    ("python", 'pm.cycle(x=0).predict(x=-2, u="down")'),
    """**What happened?** Unemployment goes up, from 5 to 6 percent. A few more people have a job than last year. But the number of people who want one has grown faster, so more of them search in vain. The better ideas do not help this year, because customers do not buy more. Each worker makes only about as much as last year.

Now see the same year as a graph. The black line is the **trend**: output when everybody works at the usual speed. Economists also call it **potential output**, and you can think of it as the path of the island. The blue line is what the island really makes.

**Try this:** move **x** from −2 to −4. Then find the gap at which output is the same in year 0 and in year 1.""",
    ("python", "pm.cycle().plot()"),
    """**What happened?** At −4, output falls to 676, and everybody calls this a bad year. At about −3, output stands still, because the trend itself grows by 3 percent.

Between −3 and 0, output rises and is still too low. So this notebook does not ask whether output falls. It calls a year **bad** when output is clearly below the trend. For real countries, clearly means 2 percent or more.""",
    """## 2. Write the two rules

You have already seen both rules at work. The first one turns the gap into output: with a gap of −2, the island makes 98 percent of its trend. The second one turns the gap into jobs: when output is 2 percent too low, unemployment is 1 point too high. Economists call the second rule the **law of Okun**.

Write them in normal mathematics. Everything after `#` is a note for people. The name **u\\*** is the unemployment rate in a year without a gap.""",
    (
        "python",
        '''islandia = pm.learn.model("""
    trend = 704.5               # output at the usual speed
    x = −2                      # output gap, in percent
    u* = 5                      # unemployment rate without a gap
    Y = trend × (1 + x / 100)   # output
    u = u* − x / 2              # unemployment rate
""", name="Islandia")

islandia.steps()''',
    ),
    """Many tourists come to the island, and everybody sells more than usual. The gap rises to 2.

**Predict:** how high is unemployment now? Change the 5, and run the cell.""",
    ("python", "islandia.predict(x=2, u=5)"),
    """**What happened?** Unemployment falls to 4 percent. A gap can also be positive. People work longer than they like, and firms look for workers that they cannot find. This is possible for some time, but not for ever.

**Try this:** move **x**, and then move **u\\***. Which of the two moves the point along the line, and which one moves the whole line?""",
    ("python", 'islandia.plot(x="x", y="u")'),
    """Now a storm destroys a part of the tools. The island can make only 634 units, even when everybody works at the usual speed. So the **trend** falls, and the gap stays at −2.

**Predict:** in this model, does unemployment go "up", "down", or stay the "same"?""",
    ("python", 'islandia.predict(trend=634, u="up")'),
    """**What happened?** Unemployment stays at 6 percent, although the island is much poorer. The output gap does not measure how rich a country is. It measures how many people and tools could work and do not.""",
    """## 3. Three bad years, one after the other

A bad time seldom ends after one year. Let the gap be −2, then −4, then −2 percent. After that, the island is back on its trend. Such a time is called a **slump**.

How bad is a slump? One answer is to take the gaps of all bad years, without the minus sign, and to add them up. This sum is called the **cumulative shortfall**. A year with output 1 percent below its trend counts as 1 **percentage-point year**, so a year with a gap of −4 counts as 4.

**Predict:** in how many of these years is output lower than in the year before?""",
    ("python", "slump = pm.cycle(x=[-2, -4, -2])\nslump.plot()"),
    """**What happened?** In none of them. Output goes from 684 to 690, 697, and 732. A person who waits for falling output does not see this slump at all.

Look at year 3. Output grows by 5 percent, faster than in a normal year, and the year is still bad. Growth is fast because the island comes back from far below.

**Your task:** each year now has its own slider. Build a slump with the same cumulative shortfall as this one, 8 percentage-point years, but without a gap below −3. Which one would you prefer to live in?""",
    """The exact numbers help you with the next question: what does the island lose?

**Predict:** add up the difference between the trend and output in years 1, 2, and 3. Is it nearer to 15, to 30, or to 60 units?""",
    ("python", 'slump.table("potential Y", "Y", "u", years=5)'),
    """**What happened?** The island loses 14, 29, and 15 units, together 58. This is the **lost output**, and it counts units. The cumulative shortfall is the sum of the three gaps, 2 + 4 + 2 = 8, and it counts percentage-point years. It says how deep and how long the slump is, and you can compare it with the slump of a larger island.

From year 4, all is well again. But nobody gives the 58 units back.""",
    """## 4. The trend is a guess

The trend of the island is a number in our own model. No office can measure the trend of a real country. Economists draw a smooth line through the data and decide how much the line may bend.

**Predict:** how far was Japan below its trend in 2020: by 1, by 3, or by more than 10 percent?

**Try this:** read the bar of 2020. Then move **bend** to 0, and read it again. Which bad year hardly changes?""",
    ("python", 'pm.cycle(country="Japan").plot()'),
    """**What happened?** Two of the three answers can be right. With the first trend, the distance is 3 percent. With a trend that cannot bend, it is 17 percent. The data are the same, and only the line is different.

The year 2009 is another story. It is bad with every trend. So a number for the gap is worth little without a second question: does it survive when I change the trend?""",
    """## 5. What did people know at the time?

It is the end of 2007 in Spain. You are an economist, and you have the data until this year, but no later ones.

**Predict:** you compare output in 2007 with its trend. Later, with the data until 2023, you do it again for the same year. Do you find the same gap?

**Try this:** read the sentence above the graph. Then move **until** to 2010, to 2013, and to 2023. Watch the bar of 2007.""",
    ("python", 'pm.cycle(country="Spain", until=2007).plot()'),
    """**What happened?** In 2007, the gap looked like 0.3 percent, a calm year. Today it is 6.8 percent, a year far above the trend. Nobody corrected the output of 2007. Later years were bad, and they pulled the line down.

So the gap of this year is always the least certain one, and it is the one that a government needs most.""",
    """## 6. How many bad years does growth hide?

Output in Egypt grew in every single year since 1971.

**Predict:** in how many of these 53 years was output clearly below its trend, by 2 percent or more?

**Try this:** read the sentence. Then take the tick away from **trend**, and move **limit** to 0. Now only falling output counts as bad. What happens to the blue bars?""",
    ("python", 'pm.cycle().plot("gaps", country="Egypt")'),
    """**What happened?** The answer is thirteen, and growth hides every one of them. When only falling output counts, Egypt has no bad year at all.

Egypt is no exception. In these 127 countries, output still grew in 68 of every 100 bad years.

**Your task:** choose your own country in the list. Which bad years do you know from the news, or from your family?""",
    """## 7. One year in all countries

Each point is a country. Points on the left had falling output, and points below the dotted line had a bad year.

**Predict:** in 2020, a pandemic closed shops and schools. In 2021, output grew again in almost every country. Were there still many bad years in 2021?

**Try this:** move the slider for the year from 2020 to 2021. How do the points move, and which way do they not move?""",
    ("python", 'pm.cycle().plot("shock", country="Peru")'),
    """**What happened?** Almost all points jump to the right, because output grows again. But many of them stay below the line. In 2021, the year was bad in 56 of 127 countries, and in 53 of these output grew. This is Section 3 again, with real countries.

**Try this:** press **Play**, and look for years in which the points fall together. Then look for years in which only a few countries fall.""",
    """## 8. Does the rule about jobs hold everywhere?

The second rule of Section 2 has a number in it: one half. Economists chose this number for the United States.

**Predict:** is this number larger or smaller in Spain? And in Japan?

**Try this:** move **effect** until the line runs through the middle of the points. Write the number down, choose the next country, and compare.""",
    ("python", 'pm.cycle(country="Spain").plot("jobs")'),
    """**What happened?** The best line for Spain has about 0.8, for the United States 0.6, for Brazil 0.35, and for South Africa and Japan 0.15. The same bad year costs many jobs in one country and few in another.

Find the orange point of 2020 in Spain. Output was 8 percent below its trend, and unemployment hardly rose. The government paid workers who stayed at home, so they kept their jobs. A rule about people can change when a policy changes.""",
    """## 9. Where do bad years come from?

This map is a preview. It joins the ideas that you need to answer the question. The central bank sets an interest rate, **i**. When loans become expensive, people buy less, and the output gap moves. The gap then moves jobs and prices.

**Predict:** the bank raises **i** from 4 to 5 percent. Which of the other four numbers change, and in which direction?

**Try this:** move **i** to 5. Then find another way to the same gap, without the bank.""",
    ("python", 'pm.cycle().plot("map")'),
    """**What happened?** All four change. The real rate rises to 3 percent, the gap falls to −2, unemployment rises to 6, and inflation falls to 1. This is the bad year of Section 1.

A demand shock of **a** = −2 brings the same gap: people buy less for a reason of their own. From the output of one year alone, you cannot see which of the two it was.""",
    """## 10. Your own experiment

1. Let the island have three good years, with a gap of 4 percent. Write `pm.cycle(x=4, years=3).plot()`. In year 4, output falls. Do you call this a bad year? Explain it to a friend who reads only the headline.
2. An island has a trend that does not grow, `pm.cycle(g=0).plot()`. Can output rise in a bad year there? Why not?
3. Choose a country that you know, and find its deepest bad year. Is it bad with every **bend**? Was unemployment high too? Write two sentences about how certain you are.

**Where to go next:** follow the interest rate from the bank to the harbor in [Interest rates and spending](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/interest-rates-and-spending.ipynb), or move a whole economy in [What happens if ...?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/move-an-economy.ipynb).""",
    """## 11. Extra: make a trend in plain Python

You can skip this part. A trend looks difficult, but the simplest one is only an average: for each year, take the three years before it, the year itself, and the three years after it. You need three ideas:

- A **dictionary** gives a value for each name: `output[2009]` is the output of 2009.
- A **loop** repeats a line for each item: `for year in range(1973, 2021):`
- `sum(...)` adds up, and `/ 7` makes the average of seven years.""",
    (
        "python",
        """data = pm.data("output").query("country == 'Japan'")
output = dict(zip(data.year, data.output))

gap = {}
for year in range(1973, 2021):
    around = [output[year + step] for step in (-3, -2, -1, 0, 1, 2, 3)]
    trend = sum(around) / 7
    gap[year] = 100 * (output[year] - trend) / trend

pm.table(
    {year: gap[year] for year in (2007, 2008, 2009, 2010, 2020)},
    title="The output gap of Japan, with an average of seven years",
    decimals=1,
)""",
    ),
    """The library finds −4.9 percent for 2009 and −3.2 percent for 2020. Your simple average gives −4.5 and −3.4, so it is a good first try.

**Predict:** why does the loop stop at 2020, although the data end in 2023?""",
    """**Answer:** for 2021, we would need the output of 2024. The average has no years after the last one.

What if you do not want to wait? Then you can use only the years until today. Here is the gap of 2007 as you could have measured it at the end of 2007, and as you can measure it now.""",
    (
        "python",
        """known = [output[year] for year in (2004, 2005, 2006, 2007)]
trend_then = sum(known) / 4

pm.table(
    {
        "at the end of 2007": 100 * (output[2007] - trend_then) / trend_then,
        "with three more years": gap[2007],
    },
    title="The output gap of Japan in 2007",
    decimals=1,
)""",
    ),
    """**What happened?** One year has two gaps, as in Section 5. At the end of 2007, nobody knew that 2009 would be so bad. Today, 2009 is a part of the average. It makes the average lower, so 2007 looks better than it did.

Be careful with the short average at the end of 2007. Output usually grows, so it is higher than the average of past years in almost every year. With this rule, 44 of the 48 years look like good years. The line of Section 5 can also rise, so it does not have this problem.

**Your task:** change Japan to your own country in the first cell of this part. Then use five or nine years in place of seven. Which bad years stay?

**Sources:** output comes from the Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015, CC BY 4.0). Unemployment comes from the World Development Indicators of the World Bank, from estimates of the International Labour Organization (CC BY 4.0).""",
]


SPEND = [
    f"""# Interest rates and spending

{badge("interest-rates-and-spending")}

A bank makes its loans more expensive, and a fisher without any loan sells less fish. How does the news travel from the bank to the harbor? In this notebook you follow it, step by step. You choose projects, you count rounds of spending, and you find out what fear can do. At the end, you look for the same effects in real countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. One point more

This is the island of Islandia in a calm year. Everybody works at the usual speed, so the output gap **x** is zero. The real interest rate **R** is 2 percent. It is the price of a loan, counted in goods and not in money.

Now the rate goes up by one point, from 2 to 3 percent.

**Predict:** output ends below its usual level. Is the gap smaller than 1 percent, 1 percent, or larger? Change the −1, and run the cell.""",
    ("python", "pm.spending().predict(R=3, x=-1)"),
    """**What happened?** Output ends 2 percent below its usual level. A small step of the bank takes twice as much from output. In Sections 2 to 4, you find out where the number 2 comes from.

Here is the same change as a graph. The interest rate stands on the vertical axis, although it is the cause. Economists have drawn it this way for a long time.

**Try this:** move **R** to 3, and then to 1. At which rate is output 4 percent higher than usual?""",
    ("python", "pm.spending().plot()"),
    """**Answer:** at a rate of 0. Each point below 2 percent brings two points of output, and each point above it takes two points away.""",
    """## 2. Which projects stop?

People on the island have many plans: a new boat, a better oven, a house. The graph puts 22 of these projects in a row. The height of a bar shows what the project brings each year, in percent of its cost. The black line shows what a loan costs.

**Predict:** at 2 percent, 20 projects are worth their loan. How many are left at 3 percent? Think of the bars near the line.

**Try this:** move **R** to 3. Then find the rate at which only 17 projects are left.""",
    ("python", 'pm.spending().plot("projects")'),
    """**What happened?** Only one project stops, the shed of the boatyard. It brings 2.5 percent, which is enough at a rate of 2 and too little at a rate of 3. The best projects do not care, because they bring much more than any loan costs here. At 5 percent, 17 projects are left.

The boatyard does the same calculation if it has savings and needs no loan. With 3 percent from another person who borrows the savings, the shed is again the worse choice.

Each project costs 1 percent of what the island can make. So the step from 2 to 3 takes 1 percent away. But output is 2 percent below its usual level. Who else buys less?""",
    """## 3. Who buys less?

In a calm year, families buy 60 percent of output, firms buy new tools for 20, the government buys 18, and other countries buy 2 more than they sell to us. Together this is 100.

**Predict:** the rate goes up to 3 percent. Which of these four groups buys less in the end?

**Try this:** move **R** to 3. Blue is the first change, and orange is what comes later.""",
    ("python", 'pm.spending().plot("parts")'),
    """**What happened?** Firms and families both buy 1 percent less. New tools fall from 20 to 19, and families fall from 60 to 59. Together, output is 98 and not 100, so it is 2 percent below its usual level.

The families did not look at the interest rate at all. The carpenters did not get the order for the shed, so they earned less. A person who earns less buys less fish. This is why the fisher sells less, and the fisher has no loan. The money that one person spends is what another person earns.""",
    """## 4. Round after round

The story does not end with the fisher. The fisher earns less, and buys less from others. How far does this go?

The model needs one more number for this. When people lose 1 unit of income in a bad year, they buy one half of a unit less. The other half comes out of their savings. This number is called **share**. It says how much of each change people hand on to others.

The first round is −1, and the second one is −0.5.

**Predict:** all the later rounds together have no end. So does output fall without an end too?

**Try this:** read the orange line. Then move **share** to 0.8. How low is the orange line now?""",
    ("python", "pm.spending(first=-1, share=0.5).plot()"),
    """**What happened?** The rounds get small so quickly that their sum stops at −2. After five rounds, −1.94 is already reached. With a share of 0.8, the rounds get small more slowly, and the sum is −5.

The number that turns the first change into the last one is the **multiplier**. It is 2 for a share of one half, and 5 for a share of 0.8.

**Your task:** find the share that gives a multiplier of 4. In which kind of country would you expect a large share: where most families have savings, or where most families have none?""",
    """## 5. Write the rounds yourself

You do not need a hundred rounds to find the end. One small equation does it. Write it in normal mathematics. The words after `#` are notes for people.""",
    (
        "python",
        '''rounds = pm.learn.spending("""
    first = −1                   # first change of spending
    share = 1/2                  # part of a change in income that people pass on
    multiplier = 1 / (1 − share)
    x = multiplier × first       # output gap
""", name="Islandia")

rounds.steps()''',
    ),
    """Did you write the equations right? The library can test them, also with numbers that you did not choose. It can do this because `pm.learn.spending` knows this model. With `pm.learn.model`, the same equations work too, but then the library has nothing to compare them with.""",
    ("python", "rounds.check()"),
    """Tourists discover the island. Their hotels and meals are a first change of +1.5.

**Predict:** how large is the output gap in the end?""",
    ("python", "rounds.predict(first=1.5, x=1.5)"),
    """**What happened?** The gap is 3, because the rounds work in both directions. A tourist pays the hotel, the hotel pays its cooks, and the cooks go to the market.""",
    """## 6. One equation for both steps

Now put the two steps together. One point of interest stops projects of 1 percent, and the multiplier makes 2 of it. This 2 is the letter **b**. It counts everything, with all rounds.

The letter **a** counts everything too, but for changes that have nothing to do with the interest rate. In a calm year, it is zero. The small **r** is now the normal real interest rate, and no longer the rent of a tool.""",
    (
        "python",
        '''islandia = pm.learn.spending("""
    a = 0              # demand shock
    b = 2              # interest sensitivity
    R = 2              # real interest rate
    r = 2              # normal real interest rate
    x = a − b (R − r)  # output gap
""", name="Islandia")

islandia.predict(R=5, x=-3)''',
    ),
    """**What happened?** The rate is 3 points above the normal one, and each point costs 2 percent. So output is 6 percent too low.

On another island, families have large savings and pass on less. Then **b** is smaller.

**Predict:** with **b** = 1, is the line steeper or flatter?""",
    ("python", "islandia.change(b=1).plot()"),
    """**What happened?** The line is steeper. Look from left to right: a large change of the interest rate now moves output only a little. The point does not move, because at the normal rate it does not matter how strongly people react.""",
    """## 7. A bad year without the bank

The interest rate is at 2 percent again. One morning, people in the harbor say that hard times are coming. Nobody knows where the story began. Families want to be careful, and at first they buy 1 percent less.

**Predict:** the first change is −1, and the multiplier is 2. Which number do we write for **a**? Change the −1 in the cell until the gap is −2.""",
    ("python", "islandia.predict(a=-1, x=-2)"),
    """**Answer:** **a** = −2, because the letter counts all rounds. The bank did nothing, and the year is as bad as before. The people feared a bad year, and their fear made one.

**Try this:** move **a** to −2. What happens to the line? Then move only **R**, and find the interest rate that brings output back.""",
    ("python", "islandia.plot()"),
    """**What happened?** Now the whole line moves to the left. This is the most useful difference in this notebook: after a new interest rate, the point walks **along** the line. After everything else, **the line** itself moves.

A rate of 1 percent brings output back. The normal rate is not low enough when people are afraid.""",
    """You see an island with a gap of −2. Nobody tells you whether it was the bank or the fear. Can you find out?

**Try this:** move **R** to 3, and write down what families and firms buy. Press **Back to the start**, and move **families** to −1.""",
    ("python", 'pm.spending().plot("parts")'),
    """**What happened?** Output is 98 both times, but the parts are different. After the bank, families buy 59 and firms 19. After the fear, families buy 58 and firms still 20. So look at what people buy, and not only at the total.""",
    """## 8. Who should get the money?

The government wants to help after the rumor. It gives 1 percent of output to one group of families. Some families would spend all of it, some would spend half, and some would save all of it.

The gift adds to the first change. After the rumor, this was −1. If the families spend half of the gift, it becomes −0.5.

**Predict:** how large is the gap after a gift to this second group? Then try the other two groups, with `first=0` and `first=-1`.""",
    ("python", "rounds.predict(first=-0.5, x=-1.5)"),
    """**What happened?** The gap is −1, so the gift adds 1 percent to output. Families that spend all of it add 2, and families that save all of it add nothing. The gift is the same each time.

Saving is not bad. It gives a country more tools in the long run. But in a bad year, firms do not want more tools only because people save more. The next graph shows this.""",
    """## 9. What saving leaves for new tools

The blue line shows how much firms want to spend on new tools. The other line shows what is left for new tools when families, the government, and other countries have bought their part. When output is higher, people earn more and save more, so this line rises.

**Predict:** at a rate of 3 percent, firms want less. Which number changes until both lines meet again?

**Try this:** move **R** to 3.""",
    ("python", 'pm.spending().plot("saving")'),
    """**What happened?** Output changes. At a gap of zero, saving would leave 20 percent for new tools, and firms want only 19. The rest stays in the store, so firms make less. People earn less and save less, until their saving leaves just 19. This happens at a gap of −2, the number that you know.

This gives the line of Section 1 its name in other books. They call it the **IS curve**, after the words investment and saving. At each of its points, saving leaves as much for new tools as firms want to spend on them. Saving itself is a little larger than new tools, because a part of it goes abroad: other countries buy 2 percent more from us than they sell to us.

**Your task:** go back to the start, and move **families** to −1. The families want to save more. Do they save more in the end?""",
    """**Answer:** no. New tools stay at 20, and what saving leaves for them is 20 as well. The families tried to save more, output fell, and nothing was left of the plan.""",
    """## 10. Real countries: what falls first?

On the island, a bad year takes 1 of 20 from new tools and 1 of 60 from families. In percent, new tools fall three times as much.

The data say how much families and firms spend, and not how many goods they get for it. So this library estimates both changes with the price of all output.

**Predict:** in 2009, after a crisis of the banks, output fell in many countries. Which part fell more in most of them, consumption or investment?

**Try this:** read the picture of 2009, and point at a few countries. Then move the year to 2020.""",
    ("python", 'pm.spending().plot("world", country="Spain")'),
    """**What happened?** In 2009, output fell in 37 of these 81 countries. By these estimates, investment did worse than consumption in 35 of them. In 2020, it was 39 of 65. In a pandemic, families stay at home and shops are closed, so consumption fell as well.

Since 1981, output fell 485 times in these countries. By the same estimates, investment did worse than consumption in 369 of these cases, about three of four.

Now look at one country over the years.

**Try this:** find a country that you know. How often is the blue line far away from the other one?""",
    ("python", 'pm.spending(country="Mexico").plot()'),
    """**What happened?** In all 81 countries, these estimates of investment move more from year to year than those of consumption. Families eat every day, but a new factory can wait for a better year.""",
    """## 11. Can we see what interest rates do?

The model says that a high rate stops projects. Then years with high real rates should be years with little investment. The library has data for 11 countries.

**Predict:** in how many of the 11 countries is investment lower in the half of the years with high rates?

**Try this:** begin with Chile. Then look at Türkiye, Kenya, and Japan.""",
    ("python", 'pm.spending().plot("rates", country="Chile")'),
    """**What happened?** It is lower in 7 countries and higher in 4, and most of the differences are small. This is not much help for the model. Is the model wrong?

Not so fast. Umbrellas and rain come on the same days, but umbrellas do not make rain. A central bank also acts for a reason. It often lowers its rate because it already sees a bad year. The next graph shows what this does to the data.""",
    """## 12. Three years that hide the truth

Here are three years of Islandia. Year 1 is calm. In year 2, the bank raises the rate to 3 percent. In year 3, people are afraid, and the bank helps with a rate of 1 percent.

We made these years with our own equation, so we know the truth: each point of interest takes 1 percent away from new tools.

**Predict:** a visitor sees only three points, the rates and the new tools. What will the visitor say about interest rates?

**Try this:** read the orange line. Then move **a3** to 0, so that nobody is afraid in year 3.""",
    ("python", "pm.spending(R=[2, 3, 1], a=[0, 0, -4]).plot()"),
    """**What happened?** In years 2 and 3, firms spend the same 19 percent, once at a high rate and once at a low one. The visitor says that interest rates do nothing. This is wrong, because fear and the help of the bank came in the same year, and one hides the other. Without the fear, the orange line shows the truth.

So economists do not compare all years. They look for changes of the interest rate that have another reason than the health of the country. For example, a country with a fixed currency often has to follow the rate of another country, even when this does not fit its own situation.

**Your task:** build three years in which the visitor finds an effect of the wrong sign. Investment should look higher when rates are high.""",
    """## 13. Your own experiment

1. The rate goes up to 3 percent, and the government wants a gap of zero. How large must the first change of its spending be? Move **R** and **firms** in `pm.spending().plot("parts")`, and use **firms** for the orders of the government.
2. On an island where nobody has savings, **share** is 0.9. Start with `pm.spending(first=-1, share=0.9).plot()`. How many of the ten rounds do you need to reach half of the way?
3. Choose a country that you know, and find its worst year with `pm.spending(country="...").plot()`. By these estimates, which part did worse? Both parts use the price of all output. So do you know from them that families bought fewer goods? Write one sentence about what could change with a price for each part, and one about what families and firms may have thought in that year.

**Where to go next:** see how a bad year looks in output and jobs in [Good years and bad years](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/good-and-bad-years.ipynb), or give the interest rate to a central bank in [Run the central bank](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-central-bank.ipynb).""",
    """## 14. Extra: count the rounds in plain Python

You can skip this part. A computer is good at doing the same small step many times. You need two ideas:

- A **loop** repeats some lines: `for number in range(1, 6):` counts from 1 to 5.
- A name can get a new value from its old one: `total = total + change`.""",
    (
        "python",
        """share = 0.5
change = -1
total = 0
reached = {}

for number in range(1, 6):
    total = total + change
    reached[f"after round {number}"] = total
    change = change * share

pm.table(reached, title="Spending, round after round", decimals=3)""",
    ),
    """The sum gets closer and closer to −2, as in Section 4.

**Predict:** how many rounds does it take to reach 99 percent of the end? And with a share of 0.9?

A `while` loop goes on as long as something is true. Here it goes on while less than 99 percent is reached.""",
    (
        "python",
        """def rounds_until_99(share):
    end = -1 / (1 - share)
    change, total, number = -1, 0, 0
    while total / end < 0.99:
        total = total + change
        change = change * share
        number = number + 1
    return number

pm.table({f"share {s}": rounds_until_99(s) for s in (0.2, 0.5, 0.8, 0.9)}, title="Rounds until 99 percent")""",
    ),
    """**What happened?** With a share of one half, 7 rounds are enough. With 0.9, it takes 44. A larger share makes the fall deeper, and it also makes it longer. The model puts all rounds into one year, and in a real country they need more time.

**Your task:** let people pass on 0.8 in the first two rounds and only 0.4 after that, because they have learned to be careful with their savings. Where does the sum end?

**Sources:** output comes from the Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015, CC BY 4.0). The shares of consumption and investment, the interest on savings, and inflation come from the World Development Indicators of the World Bank (CC BY 4.0).""",
]


BANK = [
    f"""# Run the central bank

{badge("run-the-central-bank")}

A few people meet, talk for a day, and change one number. A year later, a builder in another town has more work, or less. How can one number do this? In this notebook you are the central bank of Islandia. You close a gap, you arrive too late, and you find out what happens when your number cannot go any lower. At the end, you look at what real central banks did.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Your first day

People on the island are afraid of hard times, so they buy less. The output gap **x** is −2: the island makes 2 percent less than usual.

You can change only one number, the interest rate **i**. The news often calls it the **policy rate**. In a calm year it is 4 percent.

**Predict:** which rate brings the gap back to zero? Change the 1 in this cell, and run it.""",
    ("python", "pm.policy(a=-2).predict(i=1, x=0)"),
    """**What happened?** With a rate of 1 percent, the island does not come back to its usual level. It goes far above it, to a gap of +4. You did too much.

Here is the same island with sliders. The falling line belongs to the buyers: when loans get cheaper, they buy more. The flat line is yours.

**Try this:** move **i** until a green star appears.""",
    ("python", "pm.policy(a=-2).plot()"),
    """**Answer:** 3 percent. The green arrow is the fear, and the orange arrow is your answer to it. You moved your rate by one point, and output moved by two.

If you know the notebook [Interest rates and spending](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/interest-rates-and-spending.ipynb), one thing looks strange. There, a real rate of 1 percent closed this gap. Now the answer is 3. Both are right. Section 2 shows why.""",
    """## 2. A price in money, and a price in goods

You set a price in money. Whoever borrows 100 coins at 3 percent gives back 103 coins. But a builder wants to know something else: how many goods are these 103 coins worth next year?

Nobody knows this on the day of the loan. People have to guess how fast prices will rise. Their guess is **expected inflation**. In the graph it is called **expected π**, and it is 2 percent. What is left after inflation is the real interest rate:

> R = i − expected π

So a rate of 3 percent in money is a rate of 1 percent in goods.

**Predict:** you keep your rate at 3 percent, but people now expect that prices will not rise at all. Is a loan cheaper or more expensive for the builder?

**Try this:** move **i** to 3, and then move **expected π** to 0. Where is the flat line now?""",
    ("python", "pm.policy(a=-2).plot()"),
    """**What happened?** The loan is more expensive, although you did nothing. The real rate goes from 1 to 3 percent, and the gap is −4.

This also says why you have any power. You changed a price in money, and the real price moved with it, because people did not change their guess on the same day. Prices move slowly, and guesses move even more slowly. In this notebook, expected inflation stands still during the year, whatever you do. After some years, it would not.""",
    """## 3. Why do the other banks follow you?

You do not talk to builders. You talk only to banks, and you cannot give them orders. You make them an offer instead: every bank can borrow coins from you at 3 percent, and every bank can leave its coins with you and earn 3 percent.

**Think first:** a bank needs coins until tomorrow, and another bank has too many. On which rate will the two agree? Could it be 4? Could it be 2?

**Answer:** it can only be 3. For 4 percent, the first bank would rather come to you. For 2 percent, the second one would. When coins cost a bank 3 percent, its loans to builders become cheaper too, because the next bank would take its customers away.

And who decides how many coins there are? The island needs enough coins for all its sales. Each coin is spent 4 times a year, and one unit costs 2.04 coins.

**Predict:** without your help, the island sells 690 units. With your help, it sells 704.5. Does it need more coins or fewer?""",
    (
        "python",
        '''coins = pm.learn.money("""
    V = 4        # how often a coin is spent in a year
    P = 2.04     # price of one unit
    Y = 690      # output without your help
    M V = P Y
    M = ?        # coins
""", name="Islandia")

coins.compare(coins.change(Y=704.5, name="With your help")).table()''',
    ),
    """**What happened?** The island needs about 352 coins without your help, and about 359 with it. So about 7 more coins go around on the island. You supply them, because you promised to lend at 3 percent to every bank that asks. This does not say how much the banks lend to builders. It only counts the coins that all sales need.

So the rate and the coins are not two different tools. Once you fix the rate, the banks take as many coins as they need. If you fixed the number of coins instead, the banks would compete for them, and the rate would move. Most central banks today fix the rate. Decisions of this kind have a name that you will meet in every newspaper: **monetary policy**.""",
    """## 4. Write the model yourself

The whole way from your office to the output of the island needs only two equations. Write them in normal mathematics. If your keyboard has no π, write `pi`.""",
    (
        "python",
        '''bank = pm.learn.policy("""
    i = 4                # interest rate of the central bank
    expected π = 2       # expected inflation
    a = 0                # demand shock
    b = 2                # interest sensitivity
    r = 2                # normal real interest rate
    R = i − expected π   # real interest rate
    x = a − b (R − r)    # output gap
""", name="Islandia")

bank.check()''',
    ),
    """A central bank does not only help in bad years. Sometimes it fears that prices will soon rise too fast, and then it raises its rate.

**Predict:** the year is calm, and you go from 4 to 5 percent. Where does the output gap end?""",
    ("python", "bank.predict(i=5, x=-1)"),
    """**What happened?** The gap is −2. The bank made a bad year on purpose. Look at the graph: the line of spending did not move at all, and the island walked along it. When people are afraid, the opposite happens. Then the line of spending moves, and yours stays.

In other books, the falling line is the IS curve, and your flat line is the MP curve. The letters MP stand for monetary policy.

**Your task:** first the fear comes, and then your answer. The next cell keeps the two steps apart.""",
    ("python", "careful = bank.change(a=-2)\n\ncareful.change(i=3).plot()"),
    """**What happened?** This graph starts in the year of the fear, so it shows only your own step. The island is back at a gap of zero, but at a lower real rate than in a calm year. As long as people are afraid, it needs this low rate.""",
    """## 5. Let the computer find your rate

Moving a slider is a good way to learn, and a slow way to work. So turn the question around. You want a gap of zero, and you ask for the rate. A question mark stands for the number that you do not know.""",
    (
        "python",
        '''goal = pm.learn.policy("""
    expected π = 2       # expected inflation
    a = −2               # demand shock
    b = 2                # interest sensitivity
    r = 2                # normal real interest rate
    R = i − expected π   # real interest rate
    x = a − b (R − r)    # output gap
    x = 0                # what you want
    i = ?                # what you ask for
""", name="Islandia")

goal.plot()''',
    ),
    """You can also find it with a pencil. The gap is zero when b × (R − r) = a. This gives the real rate, and then you add expected inflation:

> i = r + expected π + a / b

For the fear, this is 2 + 2 − 1 = 3.

**Predict:** a famous singer visits the island, many guests come, and **a** is +2. Which rate do you need? Use the pencil first, and then move **a** in the graph.""",
    """**Answer:** 5 percent. It may look mean to end a good time. But above its usual level, the island cannot fill all orders, and prices start to rise faster.

**Try this:** move **a** to −10. The computer has an answer for this year too. Why can you not use it? Keep the question in mind until Section 9.""",
    """## 6. Who is strict?

A strict bank holds spending back. It asks for a real rate that is higher than the normal one, which is 2 percent on this island.

Here are four years. The whole bar is the rate in money. The blue part is the real rate, and the gray part is expected inflation.

**Predict:** in which year is the bank strict? Look at the numbers 4, 3, 5, and 9 first, and then at the bars.""",
    ("python", "pm.policy(i=[4, 3, 5, 9], inflation=[2, 2, 2, 7]).plot()"),
    """**What happened?** Only in year 3. The rate of year 4 is much higher, but people expect inflation of 7 percent, so the real rate is just the normal one. After many years of fast new money, a central bank has to ask for 9 percent only to be as strict as a bank with 4 percent in a calm country.

**Try this:** the last bar has sliders. Which rate would make this bank as strict as the one of year 3?""",
    """**Answer:** 10 percent, because 10 − 7 = 3. So a rate alone says little about a central bank. Always ask what people expect from prices.""",
    """## 7. You closed the gap. Is everything as before?

In a calm year, families buy 60 percent of output, and firms buy new tools for 20 percent. The gray bars show the year of the fear without your help.

**Predict:** you go to 3 percent, and output is back. Do families buy as much as in a calm year?

**Try this:** move **i** to 3, and compare the blue bars with the gray ones.""",
    ("python", 'pm.policy(a=-2).plot("parts")'),
    """**What happened?** No. Families buy 59 and not 60, because they are still careful. Firms buy new tools for 21 and not 20, because loans are cheap. The sum is right, and the parts are different. A central bank can fill a hole, but it cannot choose who fills it.""",
    """## 8. The help comes too late

So far you acted on the same day. Real central banks have two problems. They do not know the gap of today, because the numbers come later. And a new rate needs time, because people plan a house or a factory long before they build it.

In the next graph, the fear lasts for one year, and your help arrives one year after it.

**Predict:** what is worse for the island: late help, or no help at all?""",
    ("python", 'pm.policy(a=-2).plot("late")'),
    """**What happened?** In year 2, nobody is afraid any more, but now loans are cheap. So a bad year is followed by a year that is too good, and without their signs, the gaps add up to 4 percent. Without any help, there would be only the first gap of 2 percent.

**Try this:** move **delay** to 0. Then go back to 1, and find the rate **i** that does the least damage.

**Answer:** it is 4 percent, the rate of a calm year. When the bad time is over, the best late help is no help. This holds for a fear of one year. Move **years of a** to 3: now help in year 2 is still welcome.

This does not say that a central bank should sleep. It says that it has to look ahead, and that small steps are safer when you do not see well.""",
    """## 9. When your number is zero

Now a much larger shock. A country that buys a lot from the island has a very bad year. With all rounds of spending, **a** is −10.

**Predict:** use the formula of Section 5. Which rate do you need?

**Try this:** move **i** as low as you can.""",
    ("python", "ill = bank.change(a=-10)\n\nill.plot()"),
    """**What happened?** The formula asks for 2 + 2 − 5 = −1 percent, but the slider ends at zero. The gap is still −2. You did most of the work, because without you it would be −10.

Why is there an end? Below zero, whoever lends coins gets fewer of them back. This is also true for a bank that leaves its coins with you. A drawer is the better place then, because no coin gets lost in it. So nobody would leave coins with you. Economists call this limit the **zero lower bound**. In the real world, it lies a little below zero, because a very large amount of money does not fit into a drawer, and a safe place costs something too. A few central banks went there, but never below −0.75 percent.

How much can you do before you reach zero? The next graph shows the best gap that you can reach, for every shock.

**Try this:** move **a**, and find the largest bad shock that you can undo. Then move **expected π** to 0. Why do most central banks want a little inflation, and not none?""",
    ("python", 'pm.policy(a=-10).plot("room")'),
    """**Answer:** the largest one is −8. You can lower the real rate from 2 to −2, so by 4 points, and each point brings 2 percent of output. When people expect no inflation, zero is reached after 2 points, and you can add only 4 percent. A little inflation in good years gives you room for bad years.""",
    """## 10. Three ideas at zero

Your rate is at zero, and a gap of −2 is left. Three people come to your office.

1. The government could order work for 1 percent of output. With all rounds, **a** goes from −10 to −8.
2. You could promise that prices will rise faster in the next years. If people believe you, **expected π** is 3.
3. You could wait.

**Predict** the gap for each idea. Then run the next two cells.""",
    ("python", "ill.change(a=-8, i=0).plot()"),
    ("python", 'ill.change("expected π = 3", i=0).plot()'),
    """**What happened?** Both ideas close the gap. The first one moves the line of spending. The second one moves your own line, although your rate stays where it is. If you wait, the gap stays at −2.

The graph does not show what each idea costs. Somebody has to pay for the work later. And a promise works only when people trust it: when the bad years are over, will the bank really let prices rise?

**Your decision:** choose one of the three ideas. Write one sentence for it, and one sentence against it.""",
    """## 11. Four real central banks

Enough of islands. The next cell loads the interest rates of real central banks from the internet. Each number is the rate in December. If the server is busy, wait a minute and run the cell again.

**Predict:** 2008, 2009, and 2020 were bad years in most of the world. What should the lines do in these years?""",
    (
        "python",
        """rates = pm.data("central banks")
four = ["Brazil", "United States", "Euro area", "Japan"]

rates[rates.country.isin(four)].plot("rate")""",
    ),
    """**What happened?** From the end of 2007 to the end of 2009, all four rates fell. In 2020, Brazil and the United States lowered their rates again. The euro area and Japan could hardly do it, because they were already at zero or below. In 2022, prices rose fast, and only Japan stayed where it was.

The line of Japan has holes. In these years, its central bank chose an amount of money and not a rate, so there is no number. The central bank of the euro area has several rates. Here you see what it asks for loans, and since the autumn of 2024 what it pays on deposits.

Brazil has by far the highest line. Is its central bank the strictest one? You know from Section 6 that you have to look at prices too. The dotted line in the next graph is inflation.

**Try this:** read the rough real rate of 2024 under the title. Then choose Japan, the United States, and the euro area in the list.""",
    ("python", 'pm.policy(country="Brazil").plot()'),
    """**What happened?** In 2024, the rate minus inflation was about 7.9 percent in Brazil, 1.5 in the United States, 0.7 in the euro area, and −2.5 in Japan. So this time the high rate is not only the result of high inflation.

But this is only a **rough real rate**, and it cannot tell you which bank is the strictest. There are three reasons. The rate is the one of December, and inflation is the one of the whole year. A real rate needs the inflation that people expect, and here you see the inflation that came. And the normal real rate may be higher in Brazil than elsewhere.""",
    """## 12. The test of 2020

In the spring of 2020, a pandemic came to almost all countries at once. Some central banks had high rates on that day, and others had no room left. Here are 39 of them. A point on the dotted line is a bank that did not lower its rate.

**Predict:** where do you expect the large cuts? And who did nothing?

**Try this:** pull the slider of the months back to 0, and press **Play**.""",
    ("python", 'pm.policy().plot("world", country="Peru")'),
    """**What happened?** By June 2021, only 5 of the 39 banks had made no cut. Twenty banks started with a rate above 2 percent, and a typical cut among them was 1.75 points. Among the other 19, it was only 0.65 points.

The five orange points are Denmark, the euro area, Japan, Sweden, and Switzerland. They were also the only ones at zero or below when the bad year began, and none of them went lower. So the limit near zero is real.

**Be careful with the rest.** This picture is no proof that our model is right. The 39 places differ in many ways: in inflation, in the size of the shock, and in the help that governments gave. Most of the banks with high rates also stopped long before zero. The five banks at the limit are the strongest evidence here.""",
    """## 13. Your own experiment

1. Another island has **b** = 4, because its people react strongly to interest rates. Is the job of its central bank easier or harder? Compare `pm.policy(a=-2, b=4).plot()` with your own island, and then do the same with `.plot("room")`.
2. After a crisis, worried banks ask for more than your rate. The number **premium** is this extra interest. Open `pm.policy(premium=3).plot()`. How far do you have to go?
3. Choose a country with `pm.policy(country="...").plot()`, and find a year in which its rough real rate was below zero. Write two sentences: who was happy about this, and who was not?

**Where to go next:** see what a bad year does to jobs in [Good years and bad years](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/good-and-bad-years.ipynb), or watch a whole economy in [What happens if ...?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/move-an-economy.ipynb).""",
    """## 14. Extra: try every rate in plain Python

You can skip this part. You found the right rate with a slider and with a formula. A computer has a third way: it tries every rate, and it keeps the best one. You need two ideas:

- A **function** is a small machine. You give it a rate, and it returns a gap.
- **if** asks a question. The lines below it run only when the answer is yes.

The word `abs` takes away a minus sign, because a gap of −2 is as far from zero as a gap of 2.""",
    (
        "python",
        """def gap(i, a, expected=2):
    R = i - expected
    return a - 2 * (R - 2)

best = 0

for i in range(0, 11):
    if abs(gap(i, a=-2)) < abs(gap(best, a=-2)):
        best = i

pm.table({"best rate": best, "gap": gap(best, a=-2)}, title="The year of the fear")""",
    ),
    """The program starts with a rate of 0. Then it goes from 0 to 10, and each time that it finds a smaller gap, it remembers the new rate.

**Predict:** what does the same program find for the shock of Section 9? And for other shocks?""",
    (
        "python",
        """def best_rate(a, expected=2):
    best = 0
    for i in range(0, 11):
        if abs(gap(i, a, expected)) < abs(gap(best, a, expected)):
            best = i
    return best

pm.table({f"a = {a}": best_rate(a) for a in (2, 0, -2, -8, -10)}, title="Best rate for each shock")""",
    ),
    """**What happened?** The rates are 5, 4, 3, 0, and 0. For a shock of −10, the program also stops at zero, because `range(0, 11)` starts there. You built the limit into the program with one number.

The same way of thinking works with real data. Which banks lowered their rate from one December to the next?""",
    (
        "python",
        """before = rates[rates.year == 2019].set_index("country").rate
after = rates[rates.year == 2020].set_index("country").rate
lower = []

for country in before.index:
    if country in after.index and after[country] < before[country]:
        lower.append(country)

print(len(lower), "central banks had a lower rate in December 2020 than in December 2019:")
print(", ".join(lower))""",
    ),
    """**Your task:** change the program so that it finds the banks that raised their rates between December 2021 and December 2022. Why did so many of them do this in the same year?

**Sources:** the interest rates come from the Bank for International Settlements (BIS), central bank policy rates. The numbers for the United States are the effective federal funds rate of the Board of Governors of the Federal Reserve System. The library reads both from the public files of the book Macro 102. They are not a part of the library, and the BIS has its own terms of use. Inflation comes from the World Development Indicators of the World Bank (CC BY 4.0).""",
]


PRICES = [
    f"""# When prices speed up

{badge("when-prices-speed-up")}

A hairdresser on Islandia changes the prices in the window once a year. In most years this takes one minute. But this summer a festival came to the island, every chair is taken, and customers wait outside. How much more should a haircut cost now? And what will all the shops of the island do next year, when the festival is gone?

In this notebook you find out why prices rise faster in some years, why they do not slow down by themselves, and what it costs to slow them down.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. One good year

**Inflation**, written **π**, says how fast prices rise. On Islandia it is 2 percent in a calm year. The **output gap x** says how far output is above or below its usual level. In a year of a festival, x is 2.

The festival lasts for one year only. After that, the gap is zero again.

**Predict:** what is inflation in year 1? And in year 5, long after the festival? Write down two numbers.

**Try this:** move **x** to 2.""",
    ("python", "pm.inflation().plot()"),
    """**What happened?** Inflation rises from 2 to 3 percent. Most people expect this. But it also stays at 3 percent, in year 2, in year 5, and in year 9. The festival is over, and its mark on prices is still there.

**Try this:** move **x** to −2, a bad year for all shops. Does inflation come back this time?

It does not. It falls to 1 percent, and it stays there too. The next sections explain why.

The line under the title now has a new name in it, the **cumulative shortfall**. It adds up the gaps of all bad years, without the minus sign. A year with output 1 percent below its usual level counts as 1 **percentage-point year**, so your bad year counts as 2.""",
    """## 2. What a hairdresser thinks

A haircut costs 100 coins. For the new price, the hairdresser has two thoughts:

1. **What do the others do?** Rent, soap, and wages will probably cost 2 percent more. So a price of 102 only keeps up with the others.
2. **How full is my shop?** When customers wait outside, a little more is possible. When chairs are empty, a little less is wise.

On this island, half of the firms think about both. These are the watchful firms. The other half have contracts, like a cook who feeds a school for a fixed price. Once a year they raise it by what everybody expects, and they do not look at the queue.

**Predict:** in the year of the festival, a watchful firm adds 2 percent for the full shop. By how much do prices rise on average?

**Try this:** each bar is as wide as its part of all firms. Move **x** to −2 and look at the watchful firms. Then move **v**, the part of the firms that are watchful.""",
    ("python", 'pm.inflation().plot("firms")'),
    """**What happened?** Watchful firms add 4 percent, the others add 2, and the average is 3. In a bad year the watchful firms add nothing at all, so the average is 1. No price falls, but fewer prices rise.

So inflation has two parts, and you can write them as one line:

> π = expected π + v × x

The letter **v** is the strength of the second part. Here it is one half, because half of the firms are watchful.""",
    """## 3. Why the festival never ends

One number is still open. How do people know what inflation will be? They do not. The easiest guess is: the same as last year.

> expected π = past π

Let us call this **memory**. Economists speak of adaptive expectations.

**Predict:** in year 2 the gap is zero. The hairdresser remembers that prices rose by 3 percent last year. What does a careful hairdresser write in the window now?""",
    ("python", "pm.inflation(x=2).simulate(years=4).table()"),
    """**What happened?** Look at year 2. The shop is no longer full, so nothing is added for the customers. But past inflation is 3, everybody expects 3 again, and everybody adds 3. Nobody wanted this. Each firm runs only because all the others run, and so prices keep running.""",
    """## 4. Write the model yourself

Three lines hold the whole story, and one more letter waits for Section 7: **e** is a shock to prices. If your keyboard has no π, write `pi`.""",
    (
        "python",
        '''island = pm.learn.inflation("""
    past π = 2                  # inflation one year ago
    v = 1/2                     # part of the firms that are watchful
    x = 0                       # output gap
    e = 0                       # price shock
    expected π = past π         # what people expect
    π = expected π + v x + e    # inflation
""", name="Islandia")

island.check()''',
    ),
    """**Predict:** a festival with a gap of 2 comes to the island, and this time it stays for four years. Where is inflation at the end? Change the 3, and run the cell.""",
    ("python", "island.predict(x=2, years=4, π=3)"),
    """**What happened?** Each good year adds one point: 3, 4, 5, and 6 percent. And after the last festival, inflation stays at 6.""",
    """## 5. A line that moves one year later

Here is the same model as a line. For every gap, it shows how fast prices rise in that year. This year is a bad one, with a gap of −2.

**Predict:** next year the gap is zero again. Does the island walk back along its line, to the point where it started?

**Try this:** move the slider of the year from 1 to 2.""",
    ("python", 'pm.inflation(x=-2).plot("lines")'),
    """**What happened?** In year 1, the island walks down along its line. In year 2, the line itself moves down by one point, because people now expect 1 percent. So the island goes to the side, and not back.

So a gap works twice. This year it moves the point, and next year it moves the line.

This line is famous. In 1958, A. W. Phillips found something similar in old British data: when few people looked for work, wages rose faster. So other books call it the **Phillips curve**. In this library it is called the line of prices.

**High is not the same as rising.** A gap of zero does not say that inflation is low. It says that inflation does not change. An island can have a gap of zero with 2 percent, with 7 percent, or with any other number.""",
    """## 6. The offer of the mayor

The mayor likes festivals. In a year with a gap of 2, unemployment is 4 percent, and in a calm year it is 5. Five percent is the natural rate of this island, the unemployment of a year without a gap. "One more job for every hundred people, and we pay only one point of inflation," the mayor says. "Let us have a festival every year!"

**Predict:** what is inflation after ten years of festivals?""",
    ("python", 'pm.inflation().plot("busy")'),
    """**What happened?** It is 12 percent, and not 3. The price was one point in the first year. But people get used to it, and every year another point comes on top.

Now look at the interest rate of the central bank. The festival began with a lower rate, 3 percent and not 4. To keep it going, loans have to stay cheap. But people expect more inflation every year, so from year 2 on, the bank has to raise its rate every year, only to stand still.

**Try this:** put a tick at **forgets**. Now the bank leaves its rate at 3 percent. What happens to inflation?

**Answer:** it is 3, 5, 9, and 17 percent. With a fixed rate and more expected inflation, loans become cheaper and cheaper, and the gap doubles every year.

Around 1960, the offer of the mayor sounded good to many economists too. In the 1970s, several countries had high inflation and high unemployment at the same time. This bad pair got a name of its own, **stagflation**.""",
    """## 7. Fuel becomes expensive

Prices can also speed up when the shops are empty. The island buys its fuel abroad. One winter a pipe breaks there, and the costs of every firm rise by 2 percent. All firms pass this on, also those with contracts. This is a **price shock**, and it is the letter **e**.

**Predict:** the pipe stays broken, but fuel does not become expensive a second time. So e is 2 in year 1, and then it is zero. What is inflation in year 1 and in year 5?""",
    ("python", "fuel = island.change(e=2)\n\nfuel.plot()"),
    """**What happened?** Inflation jumps to 4 percent, and with memory it stays there.

**Your task:** you are the central bank. In the graph above, find the gap **x** that keeps inflation at 2 percent in the year of the shock.

**Answer:** −4. The gap has to take away two points, and each point needs a gap of −2. Unemployment would rise from 5 to 7 percent.

This is a hard choice. After a loss of confidence, a lower rate helps jobs and keeps prices calm at the same time. After a price shock, every step that helps prices hurts jobs, and the other way round.""",
    """## 8. Memory or trust?

There is another way to think about next year. Imagine that the central bank has a goal of 2 percent and has reached it for many years. Then people may say: "Fuel is expensive, but the bank will keep its word." They expect 2 percent, whatever happened last year. Let us call this **trust**. Economists speak of anchored expectations.

**Predict:** the same shock hits two islands. On one of them people remember, and on the other one they trust. What is different in year 1? And in year 2?""",
    ("python", 'pm.inflation(e=2).plot("trust")'),
    """**What happened?** Year 1 is the same on both islands. Nobody can talk away expensive fuel. But in year 2, the island with trust is back at 2 percent, without any lost jobs.

In your own model, trust is one other line. The next cell brings the festival to an island with trust.""",
    ("python", 'island.change("expected π = 2", x=2).plot()'),
    """**What happened?** Inflation goes up to 3 percent for one year, and then it is back.

Real people probably do a little of both. You can write this down too: one half of the guess is the goal, and the other half is last year.

**Predict:** fuel becomes expensive on this island in between. Does inflation stay at 4, does it fall to 2 at once, or does it do something else?""",
    (
        "python",
        """half = island.change("expected π = 1/2 × 2 + 1/2 × past π")

half.change(e=2).plot()""",
    ),
    """**What happened?** Each year, half of the shock is forgotten: 4, 3, 2.5, 2.25, and so on. So a little trust is already worth a lot.

Would trust also make the mayor happy? For a few years, yes. With trust, every festival year costs only one point. But then inflation is 3 percent every year, the goal of 2 is never reached, and at some time people stop believing in it. Trust is not a gift. The bank has to earn it again and again.""",
    """## 9. How high must the rate be?

After two winters with expensive fuel, the island with memory has inflation of 6 percent. Now 2 percent is the aim again, one point each year. How high must its rate be?

In a year without a gap, the real rate is 2 percent, and people expect 6. So a rate of 8 percent changes nothing.

**Predict:** which rate brings inflation down by one point? And what happens to the rate in the years after that?""",
    ("python", 'pm.inflation(start=6).plot("rate")'),
    """**What happened?** The first rate is 9 percent. Then the bank can lower its rate, year after year: 8, 7, and 6. This looks as if it gives up. But look at the blue part. It has the same height in all four years, 3 percent, so the bank is just as strict as in the first year. Its rate only follows what people expect.

You can also let the computer find the first rate. You write what you want, and you put a question mark for what you do not know.""",
    (
        "python",
        '''first_year = pm.learn.model("""
    expected π = 6          # what people expect
    v = 1/2                 # part of the firms that are watchful
    b = 2                   # how strongly spending answers to the real rate
    r = 2                   # real rate of a calm year
    R = i − expected π      # real rate
    x = −b (R − r)          # output gap
    π = expected π + v x    # inflation
    π = 5                   # what the bank wants
    i = ?                   # rate of the bank
""", name="Islandia")

first_year''',
    ),
    """With a pencil, it goes like this. Each point of lower inflation needs 1 / (b × v) more points of the rate:

> i = r + past π + (fall of inflation) / (b × v)

This is 2 + 6 + 1 = 9.""",
    """## 10. Fast or slowly?

Now count what the island pays. A year with output 2 percent below its usual level adds 2 percentage-point years to the cumulative shortfall. Three plans are on the table:

- **fast:** one year with a gap of −8
- **slow:** four years with a gap of −2
- **slump:** gaps of −2, −4, and −2

**Predict:** which plan is the cheapest? In the right graph, each part of a bar is one year.""",
    ("python", 'pm.inflation(start=6).plot("plans")'),
    """**What happened?** They all have a cumulative shortfall of 8 percentage-point years. In this model, the change of inflation is v times the gap, so the sum of the gaps decides, and not the speed:

> cumulative shortfall = (total fall of inflation) / v

Each point of inflation costs 1 / v = 2 percentage-point years. This price is called the **sacrifice ratio**.

**Try this:** move **v** up and down. Is it good or bad for the island when many firms are watchful?

You can also make a plan of your own, with one gap for each year. This one begins gently:""",
    ("python", "pm.inflation(start=6, x=[-1, -2, -3, -2]).plot()"),
    """**Your decision:** the bill is the same, but life is not. In the fast plan, 9 of 100 people look for work in one terrible year. With the slow one, it is 6 of 100 for four years, and prices rise fast for longer. Which plan do you choose? Write down your reason, and then explain your plan to somebody who loses a job because of it.

There is one more way. Imagine that the bank only announces its goal, and that everybody believes it on the same day.""",
    ("python", 'pm.inflation(start=6).plot("trust")'),
    """**What happened?** With trust, inflation is at 2 percent after one year, and no output is lost. Words are cheaper than jobs, if people believe them. But why should they? A bank that missed its goal for years has little trust left. Most real countries needed more than words.""",
    """## 11. The wave of 2022

Now real countries. After the pandemic, prices sped up almost everywhere. Put all countries in a row, from the lowest inflation to the highest one. The black line shows the one that stands in the middle. The gray area holds the middle half of all countries.

**Predict:** the graph has 117 countries. How many of them had more inflation in 2022 than one year earlier?""",
    ("python", 'pm.inflation(country="Chile").plot("wave")'),
    """**What happened?** In 108 of 117. When almost all countries have the same problem in the same year, it makes little sense to blame a single central bank. Food, energy, and many goods became scarce in the whole world at once.

**Try this:** move the year to 2024. The country in the middle is at 3.2 percent, after 7.9 in 2022. In Chile, inflation went from 11.6 to 4.3 percent.

Does this look like memory? Take the change of inflation from 2022 to 2023 in each of the 117 countries, and put these changes in a row. In the middle of this row stands a fall of 1.25 points. With memory alone and v = 1/2, such a fall needs a gap of −2.5. In 2023, the gap of the country in the middle was only about −0.7. So something else helped. Two parts of our model can do it:

- **Trust:** people expected that inflation would come back.
- **A shock below zero:** some food and energy became cheaper again. Then e is negative, and inflation falls even with memory.

Slower prices are not lower prices. When inflation falls from 7.9 to 3.2 percent, things still become more expensive every year, only less quickly.

It was not the same everywhere.""",
    ("python", 'pm.inflation(country="Ghana", other="Egypt").plot("wave")'),
    """**What happened?** Move the year to 2023: 38 percent in Ghana and 34 percent in Egypt. Memory only keeps inflation where it is, so new shocks must have come on top. The International Monetary Fund names them. In both countries, the currency lost value, so everything from abroad became more expensive. In Ghana, energy became expensive too, and the government paid a part of its bills with new money. For Egypt, the Fund also names the higher world prices of raw materials.""",
    """## 12. Can you see the line in the data?

In the model, one more point of the gap adds half a point to inflation. Is this true for a real country? Each point in the left graph is one year of Canada. In the right graph, each bar is one country with its best line.

**Predict:** will the points lie close to the line of the model?

**Try this:** move **rise** until the line runs through the middle of the points. Then find South Korea and Thailand in the list.""",
    ("python", 'pm.inflation(country="Canada").plot("world")'),
    """**What happened?** The best line of Canada rises by 0.27 for each point of the gap. In 33 of the 48 countries the line rises, as the model says. But the points are far from it, and the country in the middle has only 0.15.

**Be careful:** this number is not the v of the model. Three things make the line flatter than v:

- **Shocks:** after a bad harvest, food is expensive and output is low, both in the same year. Such a year has rising inflation and a low gap, so its point pulls the line the wrong way.
- **The central bank:** when a shock makes prices rise faster, the bank often answers with a higher interest rate. This lowers the gap while inflation is still rising, so it makes the line flatter too.
- **The gap:** nobody can measure it exactly, and such mistakes also make a line flatter.

If v were really 0.15, each point of lower inflation would cost almost 7 percentage-point years. Studies of real cases find much less.""",
    """## 13. Your own experiment

1. Fuel becomes expensive for two years in a row, and the bank does nothing. Open `pm.inflation(e=[2, 2]).plot()`. Then find a list of gaps that brings inflation back to 2 percent.
2. How much trust is enough? In Section 8, one half of the guess was the goal. Write a line with one tenth, and look at year 9.
3. Choose a country with `pm.inflation().plot("wave", country="...")`. Write two sentences: did it have more or less inflation than the country in the middle, and what could be the reason?

**Where to go next:** learn how the bank moves the gap in [Run the central bank](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-central-bank.ipynb), or watch a shock from start to end in [When a shock hits an island](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/when-a-shock-hits.ipynb).""",
    """## 14. Extra: a memory in plain Python

You can skip this part. How does a computer remember last year? With one name that gets a new value in every round of a loop. The list `gaps` holds one gap for each year.""",
    (
        "python",
        """v = 1/2
gaps = [2, 0, 0, 0]
past = 2
path = {}

for year in range(4):
    inflation = past + v * gaps[year]
    path[year + 1] = inflation
    past = inflation

pm.table(path, title="Inflation after one good year")""",
    ),
    """The last line of the loop, `past = inflation`, is the memory of the island. It carries the number of this year into the next one.

**Predict:** what does the program find when you take this line away? Put a `#` at its start, and run the cell again. Then take the `#` away.""",
    """**Answer:** the list becomes 3, 2, 2, 2. Without memory, `past` stays at 2 for ever. This is the island with trust. So the whole difference between the two islands is one line.

A **function** makes the program useful for any plan. The next cell checks the slump and the gentle plan of Section 10, and it adds up what they cost.""",
    (
        "python",
        """def end_and_cost(past, gaps, v=1/2):
    lost = 0
    for gap in gaps:
        past = past + v * gap
        lost = lost - gap
    return past, lost

for plan in ([-2, -4, -2], [-1, -2, -3, -2]):
    end, lost = end_and_cost(6, plan)
    print(plan, "inflation at the end:", end, " cumulative shortfall:", lost)""",
    ),
    """**Your task:** write a plan of six years that ends at 2 percent. What does it cost?

At last, real data. The question of Section 11 needs only a loop and an `if`. This time, all countries of the table count, also the very small ones.""",
    (
        "python",
        """prices = pm.data("prices")
before = prices[prices.year == 2021].set_index("country").inflation
after = prices[prices.year == 2022].set_index("country").inflation
faster = 0
both = 0

for country in before.index:
    if country in after.index:
        both = both + 1
        if after[country] > before[country]:
            faster = faster + 1

print("Inflation was higher in", faster, "of", both, "countries.")""",
    ),
    """**What happened?** It is 165 of 180. With more countries, the answer is almost the same.

**Your task:** change the two years to 2023 and 2024. In how many countries did inflation still rise?

**Sources:** inflation comes from the World Development Indicators of the World Bank (CC BY 4.0). The output gaps are own calculations with the Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015, CC BY 4.0). The line of prices goes back to A. W. Phillips, "The Relation Between Unemployment and the Rate of Change of Money Wage Rates in the United Kingdom, 1861–1957", *Economica*, 1958. For Ghana and Egypt, the source is the International Monetary Fund, Country Reports 23/168 and 24/098. The studies of real cases begin with L. Ball, "What Determines the Sacrifice Ratio?", in *Monetary Policy*, University of Chicago Press, 1994.""",
]


SHOCKS = [
    f"""# When a shock hits an island

{badge("when-a-shock-hits")}

Two letters lie on the desk of the central bank of Islandia this morning.

The first one comes from abroad: the supermarkets that buy the dried fish of the island will buy none this year. The second one comes from the harbor: the next ship brings the same fuel as always, but at a much higher price.

Both letters mean bad news for the island. Do they also mean the same work for the bank?

In this notebook you follow a shock from the first day to the last one. You find out which kind of shock is easy for a central bank and which kind is not, who pays for the way back, and what happens when a bank has no room left.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. The first letter: nobody buys the fish

We measure everything in percent. The **output gap x** says how far output is above or below its usual level, and **inflation π** says how fast prices rise. In a calm year, x is 0 and π is 2.

The lost orders are a **demand shock**, written **a**. If the central bank did nothing, output would be 3 percent below its usual level. Next year, the supermarkets order again.

**Predict:** the central bank does not sleep. How low is output in year 1? And is year 2 a normal year again?

**Try this:** move **a** to −3. Then move the slider of the year from 1 to 2.""",
    ("python", "pm.shocks().plot()"),
    """**What happened?** In year 1, output is 2 percent below its usual level, and not 3. The bank made loans cheaper, so families and firms bought more, and this filled one third of the hole. Inflation falls to 1 percent.

Year 2 is a surprise. Output is 0.7 percent *above* its usual level. People saw slow prices last year and expect slow prices again. So inflation is still below 2 percent, loans are still cheap, and the fish is sold as before. This makes a small boom.

Press **Play** and read the line under the title: added up over all years, what the island loses in year 1 comes back later.""",
    """## 2. A rule for the bank

How does the bank decide? It does not have to guess every time. Many economists describe a central bank with one short rule:

> R = r + m × (π − target)

Read it like this. **R** is the real interest rate, the true price of a loan. In a calm year it is **r** = 2. The bank wants inflation at its **target**, also 2. For every point above the target, it makes loans **m** points more expensive. For every point below, it makes them cheaper.

The bank of Islandia has m = 1/2. Let us call it a **patient** bank.

**Predict:** inflation is 4 percent. What real rate does the rule ask for? And with m = 2, a **strict** bank?""",
    ("python", 'pm.shocks().plot("rule")'),
    """**What happened?** The patient bank asks for 2 + 1/2 × 2 = 3 percent, and the strict bank asks for 2 + 2 × 2 = 6 percent. When inflation is on target, both do the same.

A bank cannot announce a real rate. It announces the rate **i** that people see in the newspaper, and there it has to add the inflation that people expect: i = R + past π.

**Try this:** move **m** below zero. This bank also raises i when prices run faster, but by less than inflation. Then loans become cheaper in truth, people buy more, and prices run even faster. So a good rule raises i by *more* than one point for each point of inflation. This is called the **Taylor principle**, after the economist John Taylor.""",
    """## 3. Write the model yourself

Now you have everything for a complete model. Seven numbers and two equations are enough. If your keyboard has no π, write `pi`.""",
    (
        "python",
        """island = pm.learn.shocks(\"\"\"
    m = 1/2                       # how patient or strict the bank is
    target = 2                    # the aim of the bank for inflation
    b = 2                         # what a more expensive loan does to spending
    v = 1/2                       # what a full shop does to prices
    past π = 2                    # inflation one year ago
    a = 0                         # demand shock from year 1
    e = 0                         # price shock in year 1
    x = a - b m (π - target)      # output gap
    π = past π + v x + e          # inflation
\"\"\", name="Islandia")

island.check()""",
    ),
    """The first equation joins two ideas that you may know. The rule says how much more expensive a loan is, m × (π − target), and people buy b percent less for each point. The second equation says that prices follow last year, the gap, and shocks.

In the graph of Section 1, these two equations are the two lines.

- **The demand line** falls. The higher inflation is, the more the bank slows down spending.
- **The supply line** rises. The more people buy, the faster firms raise their prices.

Both equations have to be true in the same year, so the island is where the lines cross. Other books say *aggregate demand curve* and *aggregate supply curve*.

**Predict:** the supermarkets abroad do the opposite and order more fish, with a = 3. What is inflation in year 1? Change the 5, and run the cell.""",
    ("python", "island.predict(a=3, π=5)"),
    """**What happened?** It is 3 percent. The gap is 2 and not 3, because the bank makes loans more expensive, and half of the gap goes into prices.""",
    """## 4. The second letter: expensive fuel

Now the ship arrives. Fuel costs 30 percent more, and it is one tenth of the costs of the firms. So all prices rise by 3 percent on top of everything else. This is a **price shock**, written **e**. Fuel stays expensive, but it does not become more expensive a second time. So e is 3 in year 1 and zero after that.

The line under the title adds up the whole bad time. It takes the gaps of all years together, without the minus sign. This sum is called the **cumulative shortfall**. A year with output 1 percent below its usual level counts as 1 **percentage-point year**. A good year is taken off the sum, and that is why nothing was left after the first letter.

**Predict:** after the first letter, output and inflation went down together. What do they do now?""",
    ("python", "island.change(e=3).plot()"),
    """**What happened?** This time they go in opposite directions. Inflation jumps to 4 percent, and output is 2 percent below its usual level. And there is no boom afterwards. Every single year is below normal, until inflation is back.

Look at the lines. The first letter moved the demand line. The second one moves the supply line, and the island slides up along its demand line.

This is why the second letter is so much worse for the bank. After the first one, cheap loans helped the jobs *and* the prices. After the second one, the bank has to choose. A higher rate is good for prices and bad for jobs. A lower rate is good for jobs and bad for prices.

**Try this:** move **m** to 0, a bank that does nothing. Nobody loses a job. But what happens to inflation in all the years that follow?""",
    """## 5. Follow the rate of the bank

The rate stands at 4 percent before the ship arrives, and at 5 percent in year 1. In year 2, the shock is over, and inflation is already falling.

**Predict:** does the bank lower its rate in year 2, does it wait, or does it go even higher?""",
    ("python", 'pm.shocks(e=3).plot("rate")'),
    """**What happened?** It goes higher, to 6.7 percent. In the newspaper this looks strange: prices slow down, and the bank still raises its rate. But look at the blue line, the real rate. It is highest in year 1 and falls after that. The bank has to raise i in year 2 because people now expect 4 percent. If it stayed at 5, the real rate would be only 1 percent, and loans would be cheap in the middle of the fight.""",
    """## 6. Patient or strict?

Two islands get the same expensive fuel. The first one has a patient bank, with m = 1/2. The second one has a strict bank, with m = 2.

**Predict:** on which island do more people lose their job in year 1? And over all years together, which island has the larger cumulative shortfall?""",
    ("python", 'pm.shocks(e=3).plot("banks")'),
    """**What happened?** The strict bank makes year 1 twice as bad: a gap of −4 instead of −2. In return, inflation rises only to 3 percent, and the bad time is almost over after three years. With the patient bank, a little pain lasts for a long time.

But add up all the blue bars, and then all the orange bars. Both sums are 6, so each island has a cumulative shortfall of 6 percentage-point years. The reason is simple. Fuel added 3 points to inflation, and only empty shops can take them away again. With v = 1/2, a gap of 2 is needed for each point:

> cumulative shortfall = e / v = 3 / (1/2) = 6

So the bank sets the speed, and the fuel sets the bill.

**Try this:** move **m1** and **m2** as you like. The bill stays the same, as long as both banks do something. Then move **v**. What does it help when firms answer faster to empty shops?

**Be careful:** this result needs two things. People expect the inflation of last year, and v is the same number in all years. Section 8 changes the first one.""",
    """## 7. Three years without fish orders

Back to the first letter, but now the supermarkets stay away for three years. This graph is a map. Left and right is the output gap, up and down is inflation, and each point is one year.

**Predict:** in year 4, the orders come back. Does the island go back on the way it came?

**Try this:** press **Play**.""",
    ("python", 'pm.shocks(a=-3, years=3).plot("loop")'),
    """**What happened?** The island walks around in a loop. In year 1, the gap is −2. In year 3, there are still no orders, but the gap is only −0.9, because the bank made loans cheaper every year. Prices even fall a little in this year. When prices fall in the whole country, we speak of **deflation**.

Then the orders return, and loans are still very cheap. So year 4 is a boom of 1.4 percent. After that, the island climbs back to where it started.

Bad years with slow prices, good years right after them: with a demand shock, the numbers balance. With a price shock, they do not.""",
    """## 8. A new target, and what trust is worth

Another island has lived with inflation of 5 percent for a long time. One day its bank announces a new target of 2 percent. There is no bad letter this time. The bank itself is the shock.

**Predict:** what does this announcement cost?""",
    ("python", "pm.shocks(target=5, start=5).change(target=2).plot()"),
    """**What happened?** The announcement costs as much as the expensive fuel, a cumulative shortfall of 6 percentage-point years. Nobody believes the bank on the first day. Everybody expects 5 percent again, and the bank has to prove with empty shops that it means what it says.

Now imagine people who trust the bank. For them, last year does not matter, only the target does. In your own model, you change one line:

> π = target + v x + e

**Predict:** there are two shocks, expensive fuel and a new target, and two kinds of people. Which of the four cases is the cheapest?""",
    ("python", 'pm.shocks(e=3).plot("trust")'),
    """**What happened?** With trust, the cumulative shortfall after the expensive fuel is 2 percentage-point years and not 6, because the bad time is over after one year. And the new target costs nothing at all. People hear it, they believe it, and prices slow down in the same year.

Test it with the model that you typed:""",
    ("python", 'island.change("π = target + v x + e").change(e=3).plot()'),
    """**What happened?** One bad year, and then everything is back. This is why central banks publish their target and explain every step in public. In 1990, New Zealand was the first country whose central bank worked with such a target. Many followed.

Does a target create trust by itself? This is not sure. Two economists, Laurence Ball and Niamh Sheridan, compared rich countries with and without a target. Inflation became calmer in both groups. A target is a promise, and a promise has to be kept for years.""",
    """## 9. When the bank has no room left

Until now, the bank could always do what the rule asks for. But a rate cannot fall far below zero, because people would take their money out of the bank and keep it at home.

This time, two terrible years are coming: a = −10 in year 1 and in year 2.

**Predict:** which rate does the rule ask for in year 2?

**Try this:** read the line under the title. Then put a tick at **zero limit**. Now the bank stops at zero.""",
    ("python", 'pm.shocks(a=-10, years=2).plot("rate")'),
    """**What happened?** The rule asks for −2.1 percent in year 2 and for −3.4 percent in year 3. A bank that stops at zero cannot give this help, and the island is in a trap:

1. Prices fall, so people expect falling prices.
2. A loan with a rate of zero is then expensive, because you pay it back with money that is worth more.
3. People buy less, so prices fall even faster.

Inflation goes from −1.3 to −5.7 and then to −9.3 percent, although the terrible years are over after year 2. The rule that always brought the island home does not work any more.

**Try this:** move **years of a** to 1. After one terrible year, the island still comes back, a little more slowly.

This is a model, and it is more dramatic than most real cases. But it shows why central banks fear deflation, and why most of them want an inflation of 2 or 3 percent, and not zero. A little inflation keeps some room above zero. When the room is gone, somebody else has to help, for example the government.""",
    """## 10. Two letters for the whole world

In 2008, both letters arrived, one after the other. In the first half of the year, oil became more expensive than ever before. In the autumn, large banks were close to failure, and people and firms stopped buying.

Each point in the next graph is one country. Points on the right have a higher output gap than in the year before, and points in the upper half have faster prices.

**Predict:** where are most points in 2008? And where do they go in 2009?

**Try this:** move the year from 2008 to 2009.""",
    ("python", 'pm.shocks().plot("world", country="Chile")'),
    """**What happened?** In 2008, almost all points are in the upper half: prices sped up in 110 of the 118 countries. This looks like the second letter. In 2009, the cloud falls down to the left: of 120 countries, 88 have a lower gap and slower prices at the same time. This looks like the first letter.

Chile shows both. In 2008, its inflation rose by 4.3 points. One year later, it fell by 8.4 points, and the gap fell by 5 points.

**Be careful:** after a price shock, output should fall in our model. In 2008, this is not what you see. The gap rose in about half of the countries. The year began well, and one year can hold several shocks. The corners also fit only the first year of a new shock. On the way back from a price shock, the gap closes and prices slow down, and this looks like cheap fuel. A cloud of points also proves no cause.

**Try this:** look at 2020 and at 2022. In 2022, prices sped up almost everywhere, as after the second letter. But in most countries the gap rose too, because output was still coming back from 2020. So one year can hold a new shock and the way back from an old one.""",
    """## 11. A real bank and our rule

Does a real central bank follow such a simple rule? The rule of the island asks for the rate i = r + past π + m × (π − target). The orange line calculates it with real inflation. The blue line is the true rate.

**Predict:** prices in Chile rose by 11.6 percent in 2022. Did the bank do more than the rule asks for, less, or about the same?""",
    ("python", 'pm.policy(country="Chile").plot("rule")'),
    """**What happened?** Move the year to 2022. The rule asks for 11.4 percent, and the bank had 11.3. But look at the years before and after. In 2020 and 2023, the bank was far below the rule.

Chile is not an exception. In 2022, only 4 of 39 central banks were at the rule or above it. One year later, inflation fell in most countries all the same. You know two possible reasons already: trust, and fuel that became cheaper again.

**Be careful:** this rule has the numbers of Islandia, a target of 2 percent and a normal real rate of 2 percent. The bank of Chile has a target of 3 percent. Real banks also look at jobs, at the world, and at many other things. So watch the direction, and do not take the exact number too seriously.

**Try this:** move **target** to 3. Then choose Japan in the list. What is different there?""",
    """## 12. Your own experiment

1. Both letters arrive in the same year: `pm.shocks(a=-3, e=3).plot()`. What happens to inflation, and what happens to output? Which one of the two is easier for the bank?
2. Section 9 has a bank with a target of 2 percent. Find out if a target of 4 percent helps: `pm.shocks(a=-10, years=2, target=4, start=4).plot("rate")`. Put a tick at **zero limit**. What could speak against such a target?
3. Choose a country with `pm.shocks().plot("world", country="...")` and one year. Write two sentences: which shock does this year look like, and what do you know about this country that fits?

**Where to go next:** find out where inflation comes from in [When prices speed up](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/when-prices-speed-up.ipynb), or how the bank moves spending in [Run the central bank](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-central-bank.ipynb).""",
    """## 13. Extra: one year in plain Python

You can skip this part. The graphs solve two equations for each year. With a pencil, you put the second equation into the first one, and you find the gap:

> x = (a − b m (past π + e − target)) / (1 + b m v)

A **function** can hold this year. It takes what the year brings, and it gives back the gap and inflation.""",
    (
        "python",
        """def one_year(past, a, e, m=1/2, target=2, b=2, v=1/2):
    gap = (a - b * m * (past + e - target)) / (1 + b * m * v)
    inflation = past + v * gap + e
    return gap, inflation

one_year(past=2, a=0, e=3)""",
    ),
    """These are the two numbers of Section 4, the year in which the ship arrives.

A **loop** joins the years. The inflation of this year is the past of the next year. The list `orders` holds the demand shock of each year, and here the supermarkets stay away for three years.

**Predict:** which year has the highest gap?""",
    (
        "python",
        """orders = [-3, -3, -3, 0, 0, 0]
past = 2
gaps = {}
prices = {}

for year in range(6):
    gap, inflation = one_year(past, orders[year], e=0)
    gaps[year + 1] = gap
    prices[year + 1] = inflation
    past = inflation

pm.table({"output gap": gaps, "inflation": prices}, title="Three years without orders")""",
    ),
    """**What happened?** Year 4, with 1.4 percent. These are the points of the map in Section 7.

**Your task:** find the cumulative shortfall with a strict bank. The next cell counts it for the patient one. Change `m` and run it again.""",
    (
        "python",
        """past = 2
lost = 0

for year in range(50):
    gap, past = one_year(past, a=0, e=3 if year == 0 else 0, m=1/2)
    lost = lost - gap

print("Cumulative shortfall:", round(lost, 2), "percentage-point years")""",
    ),
    """**Answer:** it is 6 again.

And how do you teach the function about the limit at zero? With one `if`. First, the function finds the rate that the rule asks for. When this rate is below zero, it takes zero, and then spending follows the real rate that is left.""",
    (
        "python",
        """def one_year_with_limit(past, a, e, m=1/2, target=2, b=2, v=1/2, r=2):
    gap, inflation = one_year(past, a, e, m, target, b, v)
    rate = r + past + m * (inflation - target)
    if rate < 0:
        rate = 0
        gap = a - b * (rate - past - r)
        inflation = past + v * gap + e
    return rate, gap, inflation

past = 2
for year in range(1, 5):
    rate, gap, inflation = one_year_with_limit(past, a=-10 if year <= 2 else 0, e=0)
    print("Year", year, " rate:", round(rate, 1), " gap:", round(gap, 1), " inflation:", round(inflation, 1))
    past = inflation""",
    ),
    """**What happened?** You see the trap of Section 9 in four lines of numbers.

**Your task:** let the terrible time last for one year only. Change `year <= 2` to `year <= 1`.

At last, the rule with real numbers. The table has the rate and inflation of each year, and the loop needs the inflation of the year before.""",
    (
        "python",
        """banks = pm.data("central banks")
chile = banks[banks.country == "Chile"].set_index("year")
rule = {}
rate = {}

for year in range(2019, 2025):
    now = chile.inflation[year]
    before = chile.inflation[year - 1]
    rule[year] = 2 + before + 1/2 * (now - 2)
    rate[year] = chile.rate[year]

pm.table({"the rule asks for": rule, "rate in December": rate}, title="Chile and the rule")""",
    ),
    """**Your task:** write the target of Chile, 3 percent, into the rule. In which years does the bank come closer?

**Sources:** the rates of central banks come from the Bank for International Settlements, and for the United States from the Federal Reserve. They are read from the public files of the book Macro 102 when you run a cell, and they are not a part of this library. Inflation comes from the World Development Indicators of the World Bank (CC BY 4.0). The output gaps are own calculations with the Penn World Table 11.0 (Feenstra, Inklaar, and Timmer 2015, CC BY 4.0). The rule goes back to J. B. Taylor, "Discretion versus Policy Rules in Practice", *Carnegie-Rochester Conference Series on Public Policy*, 1993. On oil in 2008: J. D. Hamilton, "Causes and Consequences of the Oil Shock of 2007–08", *Brookings Papers on Economic Activity*, 2009. On targets: L. Ball and N. Sheridan, "Does Inflation Targeting Matter?", in *The Inflation-Targeting Debate*, University of Chicago Press, 2004.""",
]


DEBT = [
    f"""# Can a government borrow forever?

{badge("can-a-government-borrow-forever")}

The ferry of Islandia is 40 years old, and last night its engine stopped in the middle of the bay. Everybody is safe, but the island needs a new ferry before the winter.

The government has no savings. So it does what most governments do: it asks people for a loan. Fishermen, teachers, and a bank in Mainland give it money, and each of them receives a paper with a promise: *we pay you interest every year, and one day we pay everything back*.

"One day" is far away. When it comes, the government will probably borrow again to pay the old loans. Can this go on forever? Or does the debt become so large that it breaks the island?

In this notebook you follow the debt of the ferry for many years. You find out which two numbers decide about its future, what happens when lenders become nervous, and how much real governments owe.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Sixty years of loans

Islandia already has old loans. Together with the new one, the government owes half of what the island produces in one year. We write this as **debt = 0.5**, or 50 percent of output.

Every year, the government spends a little more than it collects in taxes, and it borrows the rest. This is the **deficit**: 1 percent of output, before it pays any interest. The interest rate **i** is 4 percent, and output, counted in coins, grows by **g** = 5 percent a year.

**Be careful with the numbers:** here you write 4 percent as 0.04, and not as 4. The rate multiplies the debt, as in 0.04 × 350 coins = 14 coins of interest. If you write 4, the library stops and asks you.

**Predict:** the government never saves and always borrows. How large is the debt after 60 years?

**Try this:** move **i** from 0.04 to 0.06.""",
    ("python", "pm.debt().plot()"),
    """**What happened?** At first, the news is good. The debt climbs very slowly, to 73 percent after 60 years, and it would never pass 100 percent. So yes, this government can borrow every year, forever.

With i = 0.06, the news is bad. The same government with the same taxes owes 172.5 percent after 60 years, and there is no end. Two points of interest decide between a boring story and a sad one.

The rest of this notebook explains why.""",
    """## 2. One year in the books

Let us look at one year from close by, in units and not in percent. The island produces 700 units. The debt of 350 units is the first number that everybody talks about. But the government also has to live from day to day.

**Predict:** the government spends 126 units on schools, doctors, and the harbor, and taxes bring 119 units. Why does it have to borrow three times as much as the difference?""",
    ("python", 'pm.debt().plot("budget")'),
    """**What happened?** The difference is only 7 units. This is the **primary deficit**, the part that the government decides this year. But the old loans cost 14 units of interest, and nobody asked the government of today about them. So it borrows 21 units.

The two columns are always equally high. A government cannot spend a coin that comes from nowhere.

**Try this:** move **T** until the government borrows nothing. How high are the taxes then? And is the debt gone?""",
    """## 3. A frightening number

A newspaper writes: *in 30 years, our government will owe five times as much as today!* The number is correct.

**Predict:** is the island in danger?""",
    ("python", 'pm.debt().plot("units")'),
    """**What happened?** The left picture shows what the newspaper saw. The orange line goes from 350 to 1,890 units. But the black line goes up too, from 700 to 3,025 units, and taxes come from output. The right picture compares the two: the debt goes from 50 to 62.5 percent of output.

This is why economists do not ask how large a debt is. They ask how large it is *for this country*. The answer is the **debt ratio**, debt divided by nominal GDP, the output of the year at the prices of that year.

**Try this:** move **g** to 0. Now both pictures look alarming, and this time the newspaper is right.""",
    """## 4. Three forces

What moves the debt ratio from one year to the next? There are only three forces.

- **Interest** makes the debt larger.
- **Growth** makes the island larger, so the same debt weighs less.
- **New loans** come on top.

**Predict:** you double the debt, from 0.5 to 1. Which bars become twice as long?""",
    ("python", 'pm.debt().plot("forces")'),
    """**What happened?** Interest and growth double, because both work on the old debt. New loans stay at 1 point. With a debt of 100 percent, the bars are +4, −5, and +1, and together they are zero. This is the place where the debt of Section 1 comes to rest.

So a high interest rate alone is not the problem, and a low one is not the solution. The question is who runs faster: interest or growth.""",
    """## 5. Write the model yourself

The three bars fit into one line. The change of the debt ratio is

> Δdebt = (i − g) × debt + deficit

The sign Δ means "change of". If your keyboard has no Δ, write `Delta debt`. Take an island that owes a little less, 40 percent of its output.""",
    (
        "python",
        """island = pm.learn.debt(\"\"\"
    debt = 0.4                         # what the government owes, as a part of output
    deficit = 0.01                     # new loans each year, before interest
    i = 0.04                           # what lenders ask for
    g = 0.05                           # how fast output grows, in coins
    Δdebt = (i - g) debt + deficit     # what the three forces do together
\"\"\", name="Islandia")

island.check()""",
    ),
    """Where does the debt rest? At rest, nothing changes, so Δdebt = 0. With a pencil, you find

> debt at rest = deficit / (g − i) = 0.01 / 0.01 = 1

It does not matter where the debt starts. But the formula only works when g is larger than i.

**Predict:** now the island grows by only 3 percent a year. Is the debt after 60 years higher or lower than 100 percent of output?""",
    ("python", "island.predict(g=0.03, debt=1, after=60)"),
    """**What happened?** It is 154 percent, and the graph has no dotted line any more. No debt can rest here, because interest wins the race.

Is there a way out? Yes: taxes have to be higher than spending. A negative deficit is called a **surplus**.""",
    ("python", "island.change(g=0.03, deficit=-0.005).plot()"),
    """**What happened?** A surplus of half a percent of output is enough, and the debt falls. But read the line under the title: it is enough only for a debt below 50 percent. The higher the debt, the more a government has to save, only to stand still:

> surplus that holds the debt = (i − g) × debt

**Try this:** move **debt** to 0.8. How large does the surplus have to be now?""",
    """## 6. Does the past matter?

Here are five governments. They have the same taxes, the same spending, and the same lenders. Only their debts of today are different.

**Predict:** where are they after 80 years?

**Try this:** move **g** from 0.05 to 0.03, and compare.""",
    ("python", 'pm.debt().plot("starts")'),
    """**What happened?** When growth wins, the paths come closer to each other. In the long run, all five governments owe the same, and the past is forgotten. But this takes a very long time: each year, they get closer by only 1 percent of what is left.

When interest wins, the paths move apart. A small difference today is a large one for the next generation.""",
    """## 7. Lenders read the news too

Until now, the lenders asked for 4 percent, whatever the government did. Real lenders ask themselves: *will I get my money back?* When the debt is high, they want a higher rate, because they take a larger risk.

Suppose that they ask for 2 percent when there is no debt at all. For a debt of 100 percent of output, **fear** adds 4 points.

> i = base + fear × debt

**Predict:** today, this rate is 4 percent again, so nothing seems to change. Does the debt still come to rest at 100 percent?""",
    ("python", 'pm.debt().plot("lenders")'),
    """**What happened?** For about 20 years, you hardly see a difference. Then the two lines on the right separate. More debt means a higher rate, and a higher rate means more debt. When the debt passes 75 percent, the lenders ask for more than growth gives, and nothing holds the debt back.

This is what makes public debt dangerous. For a long time everything looks fine, and then it goes quickly.

**Try this:** move **fear** down, step by step. When does a resting point appear? Then imagine a rumor: somebody writes that the government will not pay. Move **base** to 0.04. Nothing real has changed on the island. What happens to the debt?""",
    """## 8. Early or late

You can test the same lenders in your own model. A number becomes an equation, and this needs quotation marks.

Two governments decide to stop their primary deficit completely. The blue one does it today, with a debt of 50 percent. The orange one waits, and does it when its debt is 80 percent.

**Predict:** both now have the same budget. Do both debts fall?""",
    (
        "python",
        """nervous = island.change("i = 0.02 + 0.04 debt")
nervous.change(debt=0.5, deficit=0).plot("starts")""",
    ),
    """**What happened?** The debt of the blue government falls, and the debt of the orange one climbs. Between them lies a **tipping point** at 75 percent. Below it, growth is stronger than interest, and above it, interest is stronger.

**Try this:** move the start of the orange government slowly from 0.8 to 0.7. Somewhere on the way, its future turns around.

**Be careful:** 75 percent is the number of this island and of these lenders. No number is right for every country. You will see this in Section 10.""",
    """## 9. Who pays for the ferry?

The government wants to be nice. It gives every family a part of 7 units, and it borrows the money for it. Next year, taxes have to bring the money back.

**Predict:** how much richer are the families?""",
    ("python", 'pm.debt().plot("gift")'),
    """**What happened?** They are not richer at all. If a family puts its gift in the bank, at the same interest rate, it has exactly enough for the tax. Economists call this idea **Ricardian equivalence**, after David Ricardo, and Robert Barro made it famous again in 1974. If everybody thinks like this, a gift of borrowed money changes nothing.

Many people do not think like this. Some need the money today, and some do not expect the tax. So in real life, such a gift moves spending a little.

**Try this:** move **years** to 30. In coins, the tax is almost six times as large as the gift. As a part of output, it is larger too: 1.33 percent, and not 1, because i is above g. Then move **i** to 0.04. Now the tax becomes lighter for the island, and the government could also wait forever. But other people may have to pay it.

Later taxes are only one way to pay. The government can spend less later. It can let prices rise, so that the coins of the lenders buy less. It can break its promise. And sometimes growth pays. In every case but the last one, somebody loses something. When you hear about a public debt, ask who this somebody is.""",
    """## 10. Real governments

Now real numbers. The World Bank publishes the debt of 191 countries. In 2007, the government of Ireland owed only 24 percent of output, and it looked like a model for others.

**Predict:** what does its debt look like five years later?

**Try this:** press **Play**, or point at the line.""",
    ("python", 'pm.debt(country="Ireland", other="Kenya").plot()'),
    """**What happened?** In 2012, it was 119 percent. The banks of Ireland had lost a lot of money on houses, and the government had to save them. At the same time, output fell, so taxes fell too. A low debt is good, but it does not protect a country from everything.

After that, the debt ratio fell quickly, to 38 percent in 2024. A large part of this comes from growth, the third force of Section 4. **Be careful:** many foreign firms report their profits in Ireland, so its output looks larger than what people there really earn.

Is this story typical? The next graph shows the country in the middle of the rich, of the middle-income, and of the poor countries.""",
    ("python", 'pm.debt(country="Kenya").plot("groups")'),
    """**What happened?** Look at the orange line. In 2000, a typical poor country owed almost as much as its output of one year. Ten years later, it was less than a third. One reason is that many lenders gave up a part of their claims. From its lowest year, 2011, to 2024, it more than doubled again.

In 2020, all lines jump. It was the first year of the pandemic, and the debt ratio rose in 175 of 189 countries.

Today, the three groups owe about the same. Do they also carry the same weight?

**Predict:** Germany and Kenya had nearly the same debt ratio in 2022. Which part of its income did each government spend on interest?""",
    ("python", 'pm.debt().plot("world", country="Kenya")'),
    """**What happened?** Interest took 22 percent of all the money that the government of Kenya collected, and only 1.5 percent in Germany. With every fifth coin, Kenya pays for the past, and this coin is missing in schools and hospitals.

There are two reasons. Lenders ask Kenya for a higher rate, and the government collects less from the same output.

**Be careful:** the debt counts all levels of government, and the interest only the central one. In a country with strong regions, the two numbers do not fit perfectly.""",
    """## 11. Your own experiment

1. A minister says: *growth will pay for our debt*. Start with `pm.debt(debt=1.2, i=0.05, g=0.04).plot()`. How much more growth does the minister need, so that the debt comes to rest?
2. Give your own model a government that becomes careful: `island.change("deficit = 0.03 - 0.04 debt").plot()`. What does this rule mean in words? Does the debt come to rest, and what happens when i is higher than g?
3. Choose your country with `pm.debt(country="...").plot()`. Find the year with the largest jump, and write down two possible reasons: one for the deficit, and one for output.

**Where to go next:** find out why a government borrows in a bad year in [Good years and bad years](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/good-and-bad-years.ipynb), or what happens when it makes new coins instead in [Who makes prices rise?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-model-of-money.ipynb).""",
    """## 12. Extra: the debt in plain Python

You can skip this part. One year of the model is one line. A **function** can hold it.""",
    (
        "python",
        """def next_debt(debt, deficit=0.01, i=0.04, g=0.05):
    return debt + (i - g) * debt + deficit

next_debt(0.5)""",
    ),
    """The debt climbs from 50 to 50.5 percent in one year. A **loop** repeats this for many years, and a second loop does it for several starts. The first list is the first path, the second list is the second path, and so on.""",
    (
        "python",
        """import plotly.graph_objects as go

picture = go.Figure()

for start in [0, 0.5, 1, 1.5]:
    path = [start]
    for year in range(80):
        path.append(next_debt(path[-1]))
    picture.add_scatter(y=path, name=f"start at {start:.0%}")

picture.update_layout(xaxis_title="Year", yaxis_title="Debt ratio", yaxis_tickformat=".0%")
picture""",
    ),
    """This is the picture of Section 6, without sliders.

**Your task:** let the lenders be nervous. Write `i=0.02 + 0.04 * path[-1]` inside the brackets of `next_debt`, after `path[-1]`. Which starts have a future without end? Set `deficit=0` too.

The model has one small secret. Our line of the three forces is not exactly the same as counting coins. The next cell does both.""",
    (
        "python",
        """debt = 350
output = 700
ratio = 0.5

for year in range(30):
    debt = debt + 0.04 * debt + 0.01 * output
    output = output * 1.05
    ratio = next_debt(ratio)

print("Counted in coins:", round(100 * debt / output, 1), "percent")
print("With our line:   ", round(100 * ratio, 1), "percent")""",
    ),
    """**What happened?** The difference is half a point after 30 years. The exact rule divides by 1 + g at the end of each year, and we leave this out, because the short rule is much easier to understand. A model does not have to be exact, but you should know what it leaves out.

At last, real numbers in plain Python. In which countries did the debt ratio rise the most between 2019 and 2020?""",
    (
        "python",
        """table = pm.data("public debt")
before = table[table.year == 2019].set_index("country").debt
after = table[table.year == 2020].set_index("country").debt
change = (after - before).dropna().sort_values(ascending=False)

pm.table({"2019": before[change.index[:8]], "2020": after[change.index[:8]]}, title="The largest jumps in the first year of the pandemic")""",
    ),
    """**Your task:** compare 2007 and 2009, the years of the financial crisis. Which kind of country is on the list now?

**Sources:** the debt comes from the World Bank, *A Cross-Country Database of Fiscal Space*, version of Fall 2026 (CC BY 4.0). It is described in M. A. Kose, S. Kurlat, F. Ohnsorge, and N. Sugawara, "A Cross-Country Database of Fiscal Space", *Journal of International Money and Finance* 128, 2022. The World Bank builds the series from its own data, from the World Economic Outlook of the International Monetary Fund, and from the OECD. The interest of governments and the income groups come from the World Development Indicators of the World Bank (CC BY 4.0). The rule for the resting point goes back to E. D. Domar, "The 'Burden of the Debt' and the National Income", *American Economic Review* 34, 1944. On gifts and taxes: R. J. Barro, "Are Government Bonds Net Wealth?", *Journal of Political Economy* 82, 1974.""",
]


TRADE = [
    f"""# What can a small island sell?

{badge("what-can-an-island-sell")}

Look at the label in your shirt, and then at the back of your phone. You probably made neither of them. Somebody far away did it for you, and you did something for somebody else.

A class in the school of Islandia has a radical idea: *let us buy nothing from others for one year!* The children make a list. Bread is easy. Shoes are hard. And a phone?

"Mainland should make everything," says one girl. "They are better at everything." "Then what do we give them?" asks the boy beside her. Nobody has an answer.

In this notebook you find the answer. You also find out why some people on both sides do not like it. In the second half, you look at the whole island for one year, and you ask whether a country should worry when more boxes come in than go out.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Two workers, two goods

For the first five sections, the world has only two goods: fish, in baskets, and shoes, in pairs. In one week, a worker of Islandia catches 4 baskets **or** makes 1 pair. A worker of Mainland catches 16 baskets **or** makes 8 pairs.

(These baskets are small, because they are for one person and one week. The units of a whole island, as in Section 6, are something else.)

The black lines show what one worker can have alone. With half of the week for each good, the worker of Islandia has 2 baskets and half a pair. The letter **p** is the world price: so many baskets of fish for one pair of shoes.

**Predict:** Mainland is better at both goods. Is there a price at which *both* workers can have more than alone?

**Try this:** move **p** slowly from 2 to 5.""",
    ("python", "pm.trade().plot()"),
    """**What happened?** Between 2 and 4, a blue line appears in both pictures, and it lies outside the black one. At a price of 3, the worker of Islandia only fishes and can buy up to 1.33 pairs. The worker of Mainland only makes shoes and can buy up to 24 baskets. The week is not longer, and there is no new machine.

At 5, the blue lines are gone. So it is not enough that there is a price. It has to be the right one.""",
    """## 2. What does a pair of shoes cost at home?

Nobody on Islandia needs a shop to know this. Whoever makes a pair needs a week for it, and a week is also 4 baskets of fish. So this is the price. You can write this rule yourself.

**Predict:** what does a pair cost on Mainland, where a worker makes 16 baskets or 8 pairs? Change the last number, and run the cell.""",
    (
        "python",
        """worker = pm.learn.trade(\"\"\"
    fish = 4                        # baskets in one week
    shoes = 1                       # or pairs in one week
    price of shoes = fish / shoes   # what we give up for one pair
\"\"\")

worker.predict(fish=16, shoes=8, price_of_shoes=8)""",
    ),
    """**What happened?** On Mainland, a pair costs only 2 baskets. This number has a name, *opportunity cost*: what you give up to get something.

Now you can answer the children. For one pair, Mainland loses 2 baskets and Islandia loses 4. So shoes are cheap on Mainland, and this makes its fish expensive. Islandia sells fish, although its workers catch less. Economists call this a *comparative advantage*. As long as the two prices differ, each country has one.

**Try this:** make the worker of Islandia twice as good at both goods, with `worker.change(fish=8, shoes=2).plot()`. Does the island sell something else now?""",
    """## 3. Who gets the larger part?

The next graph shows every possible price at once. Each line says how much more a worker can have than alone.

**Predict:** which price is the best one for Islandia? And which one is the best for Mainland?""",
    ("python", 'pm.trade(p=3).plot("limits")'),
    """**What happened?** Islandia wins the most when shoes cost hardly more than on Mainland. Mainland wins the most when they cost almost as much as on Islandia. So both want to trade, and still they argue about the price.

Read the words above the graph too. At a price of 3, the pay on Mainland is six times the pay on Islandia. Trade makes both richer, but it does not make them equal. In shoes, Mainland is eight times as good, so it can pay six times as much and still sell. In fish, it is only four times as good, and its fish becomes too expensive.

**Try this:** give Mainland better boats. Move **foreign fish** from 16 to 32. What happens to trade?""",
    """## 4. Nobody works more

Where do the extra goods come from? Let some people change their jobs. On Islandia, **n** shoemakers begin to fish. On Mainland, **m** fishers begin to make shoes. Here n and m count people. They are not the growth of the population or the answer of a central bank.

**Your task:** find numbers so that the world has more fish *and* more shoes.""",
    ("python", 'pm.trade().plot("workers")'),
    """**What happened?** With one person on Mainland, you need five, six, or seven people on Islandia. With six, the world gets 8 more baskets and 2 more pairs every week. No machine is new, and nobody works on Sunday. Only the work is in better places.""",
    """## 5. The one who stays

Until now, everybody changed the job on a Monday morning. Real people have a workshop, a family, and one thing that they do well.

Look at a street of Islandia with ten workers. On the day of the first ship, half of them fish, and the other half make shoes. All of them earn 4 baskets a week, and all of them buy the same: 2 baskets of fish and half a pair of shoes. The black line shows what this shopping costs now.

**Predict:** shoes become cheaper, and everybody buys shoes. Is everybody better off?""",
    ("python", 'pm.trade(p=3).plot("winners")'),
    """**What happened?** The fishers have something left. A shoemaker who stays gets only 3 baskets for a pair and cannot pay for the old shopping any more. On Mainland, the same happens to the fishers. So trade does not divide the world into winning and losing *countries*. It divides people, on both sides.

**Try this:** move **n**. With every shoemaker who learns to fish, there is one more winner and one less loser. With three, the gains of the eight are 4 baskets, and the losses of the two are 1 basket. So the street could pay for the two and still be richer. Whether it does so is a decision, and no graph makes it.

**Try this too:** the shoemakers ask for a tax on foreign shoes, a *tariff*. Move **tariff** to 0.5. Who is happier now, and who is not? What happens at 1?

People disagree about tariffs, and there are good reasons on both sides. With a tariff, a shoemaker has more time to change, a new industry can grow up, and a country can keep some goods at home for a bad day. But every family pays more, firms that need foreign parts pay more, and other countries may answer in the same way. The graph shows who pays and who receives. It cannot tell you what is fair.""",
    """## 6. The whole island, one year later

Now forget the baskets. We look at everything that the island makes in one year, and we count in units.

Output **Y** is 700 units. Families consume 420 (**C**), and the government uses 126 (**G**). What is left is the saving of the island: S = 700 − 420 − 126 = 154. Of this, 140 units become new tools at home (**I**). And the last 14? They leave on ships. This is the *trade balance* **NX**, exports minus imports.

**Predict:** the island builds a new fishing fleet, and new tools rise from 140 to 175 units. What happens to the trade balance?""",
    (
        "python",
        """island = pm.learn.balance(\"\"\"
    Y = 700            # what the island makes
    C = 420            # families
    G = 126            # government
    I = 140            # boats, nets, and machines
    S = Y - C - G      # what is left: saving
    NX = S - I         # and what is left after the new tools
\"\"\")

island.predict(I=175, NX=0)""",
    ),
    """**What happened?** The trade balance falls to −21. The island uses more than it makes, so 21 units have to come from others.

**Predict:** this time there is no fleet. The families have a very good summer and consume 35 units more. How does the trade balance look now? Say it aloud, and then move **C** to 455.""",
    ("python", "island.plot()"),
    """**What happened?** It is −21 again. From the harbor, a fleet and a good summer look exactly the same: the same ships bring the same number of boxes. But after the fleet, there are 35 units more of tools. After the summer, there are photos.

So when somebody says that a trade deficit is bad, or that it is good, ask one question first: *what did they do with it?*""",
    """## 7. Where do the savings go?

Families, the government, and other countries meet in one place. The left column shows who saves or lends. The right column shows who uses it.

**Predict:** which slider brings other countries from the right side to the left side?""",
    ("python", 'pm.balance().plot("uses")'),
    """**What happened?** More new tools can do it, and so can more consumption, more goods for the government, or less output. Lower taxes alone cannot. Move **T** and look: the government saves less, families save more, and the ships do not notice. In this graph, families keep every coin of a lower tax. What would happen if they spent it?""",
    """## 8. Can a tariff close the gap?

It is the year of the fleet, with a deficit of 21 units. A politician says: "Tax the foreign goods! Then we import less, and the deficit is gone." The tariff works, and it keeps 21 units of imports away.

**Predict:** is the trade balance now 0?

**Try this:** move **cut** to 21.""",
    ("python", 'pm.balance(I=175).plot("tariff")'),
    """**What happened?** Imports fall, exports fall as much, and the deficit stays. The equation NX = S − I leaves no choice: people save as before, and the shipyard builds as before. The people who now make shoes at home cannot fish at the same time, so there is less to sell.

Be careful, because this is a model. If the tariff makes families consume less, or if the fleet becomes too expensive, then S or I moves, and the deficit falls. And in a bad year, many people look for work. They can take the new jobs, and nobody has to leave a boat. So the right question is not "how much do we import?" but "what happens to saving and to new tools?"

**Your task:** close the deficit without the tariff. How much less do families have to consume?""",
    """## 9. Goods now, goods later

The fleet came on credit. The island owes 21 units to others, and they want 4 percent interest. From next year on, there are calm years again, with a trade balance of +14.

**Predict:** when is the loan gone? And how do you pay back a loan with fish?""",
    ("python", 'pm.balance(I=175).plot("loan")'),
    """**What happened?** After two calm years, nothing is left of the loan. To pay back the 21 units and a bit more than 1 unit of interest, the island needed about 22 units of goods. It sent 28, so at the end others owe it about 6 units. So a deficit of today is a surplus of tomorrow, if the lenders want their goods back.

**Try this:** move **later** to −5. The island borrows a little more every year. What does the blue line do?

You can write the rule for the loan too. A line with Δ says how a number changes from one year to the next.

**Predict:** what does the island own or owe after three calm years?""",
    (
        "python",
        """loan = pm.learn.model(\"\"\"
    assets = -21                     # what the island owns abroad, minus what it owes
    return = 0.04                    # interest, as a part of one
    NX = 14                          # trade balance of each year
    Δassets = return assets + NX
\"\"\", name="Islandia")

loan.predict(assets=0, after=3)""",
    ),
    """## 10. Real countries

Now real numbers from the World Bank. Exports and imports are in percent of GDP.

**Predict:** in 2023, Ireland exported goods and services for 138 percent of its GDP. How can a country sell more than it makes?""",
    ("python", 'pm.trade(country="Ireland", other="Bolivia").plot()'),
    """**What happened?** GDP counts only what is added in the country. Exports count the whole box, also the parts that came from abroad a week before. Look at the imports of Ireland: they are above 100 percent too.

In Bolivia, the two lines cross several times. Compare them with the years in which gas and metals were expensive, from about 2004 to 2014.

Now all countries together.

**Predict:** how many of 143 countries buy more than they sell? A few, half of them, or most of them?""",
    ("python", 'pm.trade().plot("world", country="Philippines")'),
    """**What happened?** In 2023, it was 79 of 143, so a trade deficit is nothing special. The Philippines are one of them, with a deficit of 14 percent of GDP. Many of their people work abroad and send money home, and this pays for a part of the foreign goods. Our small model does not know this money. So a deficit is not always a loan.

**Try this:** choose Singapore. The picture has to become larger for it.

Section 6 says: look at saving and new tools, and not at the harbor.

**Predict:** China invests more than almost everybody else. Does it buy or sell more?""",
    ("python", 'pm.balance().plot("world", country="China")'),
    """**What happened?** China invests 41 percent of its GDP, and it saves even more. So it sells more than it buys. The United States invest about half as much and save even less, so they buy more than they sell. Neither the size nor the income of a country decides this.

Our last picture shows two countries that built very much with goods of others.

**Predict:** find the year in which the lenders of Thailand became afraid.""",
    ("python", 'pm.balance(country="South Korea", other="Thailand").plot()'),
    """**What happened?** In 1980, South Korea invested 34.5 percent of its GDP and saved only 25.7. The rest came from abroad. Since 1998, it has sold more than it bought in almost every year. This is Section 9 in real life.

Thailand borrowed too. In 1997, lenders took their money back in a few months, and the value of the currency fell. Investment dropped from 42.5 percent of GDP in 1996 to 20 percent in 1998. The trade balance became positive, but nobody celebrated. So a surplus can also be a sign of trouble.

*In these data, saving is investment plus exports minus imports.*""",
    """## 11. Your own experiment

1. Two students share a flat. In one hour, Aiko cooks 4 meals or cleans 4 rooms. Ben cooks 1 meal or cleans 2 rooms. Use `pm.trade(fish=..., shoes=..., foreign_fish=..., foreign_shoes=...)`, with meals as fish and rooms as shoes. Who should cook? Does Ben need to be better at something?
2. Your island has to earn money for a hospital, and the machines come from abroad for 40 units. Use `pm.balance(I=180).plot("loan")`. How large does the later trade balance have to be, so that the loan is gone after four years? What do the people give up for it?
3. Choose your country with `pm.balance(country="...").plot()`. Find the year with the largest distance between the two lines. What was built, bought, or lost in this year? Ask somebody who remembers it.

**Where to go next:** find out how a *government* lives with its loans in [Can a government borrow forever?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/can-a-government-borrow-forever.ipynb), or what a currency is worth in [What is a coin worth?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/what-is-a-coin-worth.ipynb).""",
    """## 12. Extra: a table in plain Python

You can skip this part. Real data often come as a table, and `pandas` is the tool for tables. The first line loads one with exports, imports, and investment for each country and each year.""",
    (
        "python",
        """table = pm.data("trade")
table[(table.country == "Thailand") & (table.year >= 1996)].head(4)""",
    ),
    """Each column works like one long number. You subtract one column from another one, and Python does it for all rows at once.""",
    (
        "python",
        """table["NX"] = table.exports - table.imports
year = table[table.year == 2023].set_index("country")

print("Countries with a deficit:", (year.NX < 0).sum(), "of", len(year))
year.NX.sort_values().head(5)""",
    ),
    """This count has more countries than Section 10, because here one year of data is enough.

Do countries with a deficit invest a lot, or do they save little? Put the countries into two groups, and look at the one in the middle of each group.""",
    (
        "python",
        """year["group"] = year.NX.apply(lambda nx: "surplus" if nx > 0 else "deficit")
year.groupby("group")[["saving", "investment"]].median().round(1)""",
    ),
    """**What happened?** Both groups invest about the same. The difference is in the saving. This is only a picture of one year, and it proves no cause. But it tells you where to look.

And here is the loan of Section 9 as a loop, with one line for each year.""",
    (
        "python",
        """assets = -21

for year_number in range(1, 5):
    assets = assets * 1.04 + 14
    print("Year", year_number, "->", round(assets, 2))""",
    ),
    """**Your task:** change the 14 into a 5, and add more years. When is the loan gone? Then let the loop stop by itself, with `while assets < 0:`.

*Sources: the World Development Indicators of the World Bank (CC BY 4.0). The idea of comparative advantage comes from D. Ricardo, "On the Principles of Political Economy and Taxation", 1817, Chapter 7.*""",
]

COIN = [
    f"""# What is a coin worth?

{badge("what-is-a-coin-worth")}

The oldest class of the school of Islandia is going on a trip. For one week, they will sleep in a youth hostel on Mainland, and everybody has saved some coins. But on Mainland people pay with notes made of paper.

"My brother went last year," says Ines. "He got more notes for a coin than we do." Tomas is not worried. "Then we wait until it goes up again." "And if it goes down?" asks the teacher.

Can somebody know this? In this notebook you find out what pulls at the price of a coin over many years, and what makes it jump in one morning. Then you help the island with a hard question: should it promise that a coin always has the same value? At the end, you look at the money of real countries.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. How many notes for one coin?

The letter **E** is the number of notes that you get for one coin. When E goes up, the coin gets *stronger*. When E goes down, it gets *weaker*.

Think of a basket with things that a ship can carry, such as rice, fish, and shoes. It costs 2 coins on Islandia (**P**) and 200 notes on Mainland (**foreign P**).

**Predict:** all prices on the island double. What is a coin worth then? More, the same, or half?

**Try this:** move **P** from 2 to 4. Put it back, and double the prices on Mainland.""",
    ("python", 'pm.currency(fixed=False).plot("prices")'),
    """**What happened?** A coin that buys half as much at home is worth half as much abroad: 50 notes and not 100. When prices on Mainland double, a coin is worth 200 notes.

Why does the point stay on this line? Suppose a coin were worth 120 notes. Then somebody could buy a basket on Mainland for 200 notes, sell it on the island for 2 coins, and get 240 notes for them. Many people would do this, all of them would want to change coins into notes, and the coin would become weaker until the trip brings nothing. Real ships cost money, so in real life a small gap stays open.""",
    """## 2. Write the rule yourself

In the same money, the basket costs the same on both sides. This is one line. The question mark says which number the library has to find.

**Predict:** things on the island become *cheaper*, and the basket now costs 1.6 coins. What is a coin worth? Change the 100, and run the cell.""",
    (
        "python",
        """coin = pm.learn.currency(\"\"\"
    P = 2                   # coins for one basket at home
    foreign P = 200         # notes for one basket on Mainland
    E × P = foreign P       # the same price on both sides
    E = ?
\"\"\")

coin.predict(P=1.6, E=100)""",
    ),
    """**What happened?** 125 × 1.6 = 200, so the coin is stronger. Try `coin.plot()` in a new cell, and say which slider moves the point and which one moves the whole line.

Economists call this rule the *law of one price*. For a whole country, they call it *purchasing power parity*.""",
    """## 3. Why is a haircut so cheap in some countries?

Rice travels. A haircut does not, because nobody sends hair by ship.

A worker on Islandia makes 4 baskets of fish in a week, and a worker on Mainland earns 24. A barber needs the same time in both countries, 20 haircuts in a week. But no barber stays if other work pays more, so a barber earns as much as the others.

**Predict:** the workers of the island get better boats and catch twice as much. The barbers change nothing. What happens to the price of a haircut?

**Try this:** move **fish** from 4 to 8, and then to 24.""",
    ("python", 'pm.currency().plot("haircut")'),
    """**What happened?** The haircut costs twice as much, although the scissors are the same. And when both countries have equal workers, life costs the same on both sides.

So a country with few tools is cheap, and it becomes more expensive while it catches up. The price of one country compared with another one, in the same money, is the *real exchange rate*. When it is 0.4, your money goes far there. This does not mean that the coin of this country is too weak.""",
    """## 4. The morning when everybody runs

Prices move slowly. But a coin can lose 5 percent in one morning. Who does this?

People with savings. Last night, banks on both sides paid 4 percent. This morning, Mainland pays 5 percent, and everybody expects this to last for five years.

**Predict:** the coin becomes weaker at once, because people want notes. But when does the run stop? Does the coin fall by 1 percent, by 5 percent, or until nobody has coins any more?""",
    ("python", 'pm.currency().plot("jump")'),
    """**What happened?** The coin falls to about 95 notes and stops there. From this day on, people expect it to climb by about 1 percent a year, back to the 100 notes that the prices ask for. This is exactly what is missing in the interest at home. Whoever keeps coins and whoever takes notes has the same after one year, so nobody has a reason to run.

**Try this:** turn it around, and let the island pay 1 point *more* than Mainland. Then let the difference last for ten years and not five. What makes the jump large?

This rule is called *interest parity*. It is about what people expect, and people can be wrong.""",
    """## 5. A second way for the interest rate

In [Interest rates and spending](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/interest-rates-and-spending.ipynb), a higher rate makes loans expensive, so people build less. There, the coin stood still. Now it can move, and a higher rate at home makes it stronger.

**Predict:** a stronger coin makes the hotels of the island expensive for guests from Mainland. Does one point of interest now do *more* or *less* to output than before?

**Try this:** move **R**, and compare the two points. Then make **trade** larger.""",
    ("python", 'pm.currency().plot("ways")'),
    """**What happened?** One point takes away 2 percent through loans and 1 more percent through trade. So with a coin that moves, the bank has a stronger lever. The first island is still right for a coin that does not move. Section 6 shows such a coin.""",
    """## 6. The same news, twice

"Then somebody should just stop the coin from moving!" says Tomas. A bank can promise this. It keeps a box with notes, and whoever brings a coin gets 100 of them. This is a *fixed exchange rate*. Without the promise, the coin is *flexible*.

But look at Section 4 again. When a coin cannot fall, savers run as long as Mainland pays more. So a bank with a fixed coin has to pay the same interest as Mainland.

**Predict:** the real rate on Mainland rises from 2 to 3 percent. One island has a flexible coin, and the other one a fixed coin. Which one has a good year, and which one has a bad year?

**Try this:** move **foreign R** to 3.""",
    ("python", 'pm.currency().plot("choice")'),
    """**What happened?** With the flexible coin, output is 1 percent *above* normal: the weak coin brings guests and buyers. With the fixed coin, it is 2 percent *below* normal: loans are expensive, and the coin cannot help. The news is the same.

Now the trouble comes from the island itself. Put **foreign R** back to 2, and move **a** to −2, because people are afraid and buy less.

**Predict:** which bank can help its people? Then tick **aim**, so that the bank with the flexible coin chooses its best rate.

**What happened?** A real rate of 1.33 percent brings the flexible island back to its normal output. The bank with the fixed coin can only watch. If it lowered its rate, its box of notes would soon be empty.

You can write both islands in one model. The letter **fixed** is a switch: 0 for a flexible coin, and 1 for a fixed one.""",
    (
        "python",
        """island = pm.learn.currency(\"\"\"
    r = 2                                      # normal real interest rate
    foreign R = 2                              # real interest rate of Mainland
    own R = 2                                  # the rate that the bank wants
    fixed = 0                                  # the value of the coin is fixed
    R = own R + fixed × (foreign R - own R)    # real interest rate
    E = 100 (1 + 5 (R - foreign R) / 100)      # value of a coin
    x = -2 (R - r) - 1 (R - foreign R)         # output gap
\"\"\")

island.predict(foreign_R=4, fixed=1, x=0)""",
    ),
    """**What happened?** With a fixed coin and a rate of 4 percent abroad, output is 4 percent below normal. Write `island.change(foreign_R=4).plot()` in a new cell for the flexible coin, and tick **fixed** there.""",
    """## 7. Three wishes

The island has three wishes. It wants a coin that keeps its value, so that everybody can plan. It wants its own interest rate, to help in bad years. And it wants an open border for money, so that a family can keep its savings anywhere.

**Predict:** can you light up all three corners?

**Try this:** tick and untick the two boxes. Then move **foreign i** to 5 for each choice, and read what it costs.""",
    ("python", 'pm.currency().plot("goals")'),
    """**What happened?** Each choice gives you two corners and takes one away. Economists call this the *trilemma*. With limits at the border, the savers cannot run. Then a fixed coin and an own interest rate go together. But then nobody may take their savings where they want.

**In class:** which corner would you give up, and who on the island would disagree? A hotel, a family with a loan, and a fisher who sells to Mainland may give three different answers. The model shows what each choice does to interest and output. It does not see everything. It does not see the calm of a merchant who knows tomorrow's price, or the trust that a new bank can win with a promise.""",
    """## 8. The good years send a bill

Back to the flexible island. For three years, Mainland pays more interest, and the weak coin brings many guests. The central bank of the island uses its usual rule against inflation.

**Predict:** in year 4, the rate of Mainland is normal again. Is the output of the island above normal, normal, or below normal?

Press **Play**.""",
    ("python", 'pm.currency(fixed=False).plot("bill")'),
    """**What happened?** Below normal, by about half a percent. Three busy years made prices rise faster, and people got used to it. When the guests are gone, the bank keeps its rate high until inflation is back at 2 percent. The notebook [When a shock hits an island](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/when-a-shock-hits.ipynb) has more of such stories.""",
    """## 9. A box that looks full

Now the island has a fixed coin. But prices at home rise 5 percent a year faster than on Mainland, and E may not follow. So each year, the island becomes more expensive for others.

The bars show what the island sells minus what it buys. These notes go into the box of the bank, and the line shows what is in the box.

**Predict:** after four years, the box is fuller than ever. Is the promise safe?""",
    ("python", 'pm.currency().plot("box")'),
    """**What happened?** Four years of good news, and in year 9 the box is empty. The bars gave the warning from the start: each one is shorter than the one before.

**Try this:** find the largest **speed** with which the box still holds notes after 20 years.

In real life, nobody waits until year 9. Suppose you know that a coin will soon be worth 64 notes, and today the bank still gives 100. What do you do? Everybody does the same, so the box is empty much earlier. This is a *currency crisis*, and the people in the line are not mad. They have understood the graph.""",
    """## 10. Debt in the money of others

A weak coin brings guests to the hotels. Still, many countries had a terrible year when their money fell. One reason is what they owed.

The debt of the government is half as large as the output of one year. A fifth of it is in notes.

**Predict:** the coin loses half of its value. Nobody borrows anything new. How large is the debt now?

**Try this:** move **E** to 50. Then move **part**. How much of the debt can be in notes, before it reaches the tipping point at 75 percent?""",
    ("python", 'pm.currency().plot("debt")'),
    """**What happened?** The debt is 60 percent with a fifth in notes, and it reaches 75 percent when half of it is in notes. With all of it in notes, it would double to 100 percent in one day. The tipping point comes from [Can a government borrow forever?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/can-a-government-borrow-forever.ipynb). Above it, lenders become nervous, and the debt climbs by itself.""",
    """## 11. The money of real countries

Now real numbers, from the Penn World Table. The line shows the value of a currency in dollars, so **up means stronger**, as with our E. The news often turns this around and shows the price of one dollar. Then a higher number is a *weaker* currency. Always ask: whose price is this?

**Predict:** until July 1997, Thailand held its money at a fixed value. How much of this value was left one year later? And when did South Korea follow?""",
    ("python", 'pm.currency(country="Thailand", other="South Korea", since=1996).plot()'),
    """**What happened?** In 1998, the money of Thailand was worth 61 percent of its value of 1996, and the money of South Korea 57 percent. Both became stronger again later, but by 2023, neither was back at 100. Each point is the average of a whole year, so some weeks were even worse.

**Try this:** choose Türkiye, and then Denmark. The money of Türkiye fell for many years. The one of Denmark is fixed, but to the euro. Does its line stand still against the *dollar*?

Next, are prices the reason? Each point is a country. From left to right, you see how much faster its prices rose than those of the United States. From bottom to top, you see how fast the dollar became more expensive. So in this graph, up means *weaker*.

**Predict:** do the points come close to the line in one year? And over 30 years?

Press **Play**.""",
    ("python", 'pm.currency().plot("world", country="Mexico")'),
    """**What happened?** In one year, the countries are 5.6 points away from the line on average. Over 30 years, it is 1.2. In Mexico, prices rose 5.3 points a year faster than those of the United States, and each year a dollar cost 6 percent more. So Section 1 is a good guide for 30 years and a bad guide for your next holiday. The graph shows a link, and not what caused what: a weak currency also makes foreign goods expensive.

**One last question:** are prices in a country high or low, compared with the United States? The data compare the prices of all output. Output is more than what families buy, so this is not the cost of living.

**Predict:** in 1995, were these prices higher in Switzerland than in the United States? And in Viet Nam?""",
    ("python", 'pm.currency(country="Switzerland", other="Viet Nam").plot("prices")'),
    """**What happened?** In Switzerland, the prices of all output were on average 76 percent higher in 1995, and about the same as in the United States in 2023. In Viet Nam, they were always much lower. In 1980 they were a tenth of those in the United States, and in 2023 less than a third. This is Section 3: while a country catches up, its haircuts become more expensive. But look at how the lines jump. Tools and barbers do not change that fast. The price of the dollar does: savers can move it in one morning, and where it is official, a government can.

*The exchange rates are official ones. In some countries and years, people could not get dollars at this price and paid more.*""",
    """## 12. Your own experiment

1. Ines will travel in one year. Banks on Islandia pay 3 percent, and banks on Mainland pay 5, and everybody expects this for two years. Use `pm.currency().plot("jump")`. Should she change her coins today or next year? What does the rule of Section 4 say about such tricks?
2. The island has a fixed coin, and Mainland raises its rate to 6 percent. Use `pm.currency().change(foreign=6).plot()`. Save the output of the island with one tick. What do you give up?
3. Choose your own country with `pm.currency(country="...").plot()`. Find the year with the largest change. Ask somebody who remembers it what happened to their shopping, their work, or their travels.

**Where to go next:** see why countries trade at all in [What can a small island sell?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/what-can-an-island-sell.ipynb), or put everything together in [Run the whole economy](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-whole-economy.ipynb).""",
    """## 13. Extra: join two tables in plain Python

You can skip this part. The question of Section 11 needs two databases. One has the price of a dollar, and the other one has inflation. Real work with data often begins like this, with two tables that do not know each other.""",
    (
        "python",
        """dollars = pm.data("penn")[["country", "iso3", "year", "dollar_price"]]
prices = pm.data("prices")[["code", "year", "inflation"]]

print(len(dollars), "rows about dollars, and", len(prices), "rows about prices")
prices.head(3)""",
    ),
    """Both tables have a short code for each country and a year. `merge` puts the rows with the same code and the same year side by side. The code has another name in each table, so you say both.""",
    (
        "python",
        """both = dollars.merge(prices, left_on=["iso3", "year"], right_on=["code", "year"])
both = both.dropna()

print(len(both), "rows have both numbers")
both[(both.country == "Mexico") & (both.year >= 1994)].head(3)""",
    ),
    """The short codes are safer than the names, because one table may write "Viet Nam" and the other one "Vietnam".

Now compare two groups: the years with calm prices, and the years with fast prices. `groupby` with `shift` finds the price of the dollar one year before.""",
    (
        "python",
        """before = both.groupby("country").dollar_price.shift(1)
both["rise"] = 100 * (both.dollar_price / before - 1)

calm = both[both.inflation < 5]
fast = both[both.inflation > 20]
print("Calm prices: the dollar rose by", round(calm.rise.median(), 1), "percent in the year in the middle")
print("Fast prices: the dollar rose by", round(fast.rise.median(), 1), "percent in the year in the middle")""",
    ),
    """**What happened?** Where prices ran, the currency usually fell. This is a link and not a cause, as before.

And here is the box of Section 9 as a loop. It stops by itself when the box is empty.""",
    (
        "python",
        """real = 1     # how expensive the island is
box = 14     # notes in the box
year = 0

while box > 0:
    box = box + 14 - 70 * (real - 1)
    real = real * 1.05
    year = year + 1

print("The box is empty in year", year)""",
    ),
    """**Your task:** let prices rise by 8 percent. Then try 1 percent, and add `and year < 100` after `box > 0`, so that the loop cannot run forever.

*Sources: Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015, CC BY 4.0) and the World Development Indicators of the World Bank (CC BY 4.0). On prices: G. Cassel, "Abnormal Deviations in International Exchanges", Economic Journal 28, 1918. On cheap haircuts: B. Balassa, "The Purchasing-Power Parity Doctrine: A Reappraisal", Journal of Political Economy 72, 1964. On three wishes: R. A. Mundell, "Capital Mobility and Stabilization Policy under Fixed and Flexible Exchange Rates", Canadian Journal of Economics and Political Science 29, 1963. On empty boxes: P. Krugman, "A Model of Balance-of-Payments Crises", Journal of Money, Credit and Banking 11, 1979.*""",
]

WHOLE = [
    f"""# Run the whole economy

{badge("run-the-whole-economy")}

On the last day of school, one class of Islandia plays the whole island. Four groups sit in four corners of the room: the central bank, the builders, the shops, and the government. After five minutes, everybody is shouting.

"We can't order new boats before the bank tells us the interest rate!" say the builders. "And we can't choose a rate before the shops tell us their prices," says the bank. "But our prices depend on how much the builders buy," say the shops.

"Now you see it," says the teacher. "You have learned each part. Today you find out what happens when they need each other."

In this notebook you are first one group, then the central bank for 20 years, and then the whole government. At the end, you take the island to a real country, with a question of your own.

{HOW}""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Two changes, forty years

The island starts with an output of 700 units. It has 1,077 units of tools, and each year there are more people and better ideas. When nothing special happens, output grows by 3 percent a year. This is its **path**.

Two things can happen in year 1. The first one is a **price shock** (**e**): fuel becomes expensive, and this alone would lift inflation by 3 points. The second one is a new habit (**s**): the island puts 25 percent of its path into new tools every year, and no longer 20 percent.

**Predict:** which of the two do you still see after 40 years?

**Try this:** move **e** to 3, and read the sentence under the title. Then press **Back to the start**, and move **s** to 0.25.""",
    ("python", "pm.economy().plot()"),
    """**What happened?** Expensive fuel costs the island 2 percent of its output in year 1, and most of this is over after ten years. The new habit does nothing in year 1, because the new tools are ready only in year 2. But it moves the path itself, and after 40 years output is 11.5 percent higher.

In the left graph, you can hardly see the fuel. So look at the right one. It shows only how far the island is from the place where it would be without your change.

**Try this:** which other slider moves the path? Go through them one by one, and make two lists: *it passes* and *it stays*.""",
    """## 2. Who hands a number to whom?

Here is the classroom in one picture, for one year. Each box needs a number from another box, and each arrow shows who gives it.

**Predict:** fuel becomes expensive again. The price shock touches only one box, inflation. How many boxes have a new number in the end?

**Try this:** move **e** to 3, and follow the arrows with your finger. Tell the story to somebody, one sentence for each arrow.""",
    ("python", 'pm.economy().plot("map")'),
    """**What happened?** All boxes change except one. Prices rise faster, so the bank announces 5 percent and not 4. Loans become expensive, so people order fewer tools and buy less, output falls, and some workers lose their jobs. Even the government feels it, because it collects less from taxes, and its debt is now larger compared with the output of the island.

Only potential output stays, because the island has the same people, tools, and ideas as before. But look at the box of the new tools: 137 and not 144. What does this mean for *next* year?""",
    """## 3. The mark that stays

Seven units of tools are missing. They are the bridge between a bad year and the years after it: fewer new tools today mean a slightly lower path tomorrow.

The line under the title adds up all 40 years. A year with output 1 percent below its old path counts as 1 **percentage-point year**.

**Predict:** how large is this mark after 40 years? Is output 100 units lower, 10 units, or less than 1?""",
    ("python", "pm.economy().change(e=3).plot()"),
    """**What happened?** Less than 1 unit of almost 2,300. The black line at the right is the path itself. It falls by 0.4 percent, and then it climbs back, because with fewer tools, fewer tools wear out.

So the two halves of this course fit together. The long run decides where the path goes, and the short run is the walk around it. Remember this result, because in Section 10 real countries will disagree with it.""",
    """## 4. Write the island yourself

You know every line of this model from earlier notebooks. Now they stand together, and each line uses a letter of another one.

**Predict:** this time, fuel becomes *cheap*, with **e** = −3. What is the output gap in year 1? Change the number behind **x**, and run the cell.""",
    (
        "python",
        """island = pm.learn.economy(\"\"\"
    s = 0.2                 # share of the path that becomes new tools
    m = 1/2                 # how strongly the central bank answers
    e = 0                   # price shock
    past π = 2              # inflation of last year
    K = 1077                # tools
    potential Y = 700       # the path

    loan rate = 2 + m (π - 2)                                       # the central bank
    x = -2 (loan rate - 2)                                          # the buyers
    π = past π + x / 2 + e                                          # the shops
    Y = potential Y (1 + x / 100)                                   # output
    ΔK = (s - (loan rate - 2) / 100) potential Y - 0.1 K            # the builders
    Δpotential Y = (0.02 + ΔK / (3 K)) potential Y                  # people, ideas, and tools
\"\"\")

island.predict(e=-3, x=0, after=1)""",
    ),
    """**What happened?** Cheap fuel brings a good year, with 2 percent more output than normal. The story of Section 1 stands on its head.

Find the circle in the text: the rate needs inflation, the buyers need the rate, and inflation needs the buyers. The library solves the three lines together, like three people who agree on one meeting time.

**Try this:** the next cell draws your own island. Then change one line above, such as `m = 1/2`, and run both cells again.""",
    ("python", "island.change(e=-3).plot()"),
    """## 5. When a bank loses money

There is one group that nobody has asked so far: the owners of the banks. Families bring their savings to a bank, and the bank lends them to others. But a careful bank also puts in some money of its own.

The banks of Islandia have lent 420 units. The savings of the families are 378 units of this, and 42 units belong to the owners.

**Predict:** some borrowers cannot pay back, and 5 percent of the loans are lost. How much do the owners lose: 5 percent, 10 percent, or half of their money?""",
    ("python", 'pm.economy().plot("banks")'),
    """**What happened?** Half of it! The families want every coin back, so the owners carry the whole loss. A small loss of the bank is a large loss of its owners.

**Try this:** move **loss** to 10. Then move **own** to 25, and look for the largest loss that this bank can still pay.

A bank whose own money is almost gone does not lend much. It becomes careful, and it asks for extra interest, because every new borrower could be the next one who does not pay. This extra is called the **premium**. Now the central bank can announce a low rate, and the builders still pay a high one.""",
    """## 6. The worst years

Now everything comes at once. Families are careful for three years, with **a** = −2, and the banks are afraid, so they add a premium of 4 points. The central bank does all it can. But its rate cannot fall below zero, because people would rather keep their coins at home.

The only other help comes from the government, which can give the banks new own money. In this graph, the help comes in year 4, when the careful years are over.

The line under the title gives the **cumulative shortfall**. This is the sum of the output gaps of all bad years, without the minus sign, in percentage-point years.

**Predict:** in year 4, the premium is gone, and families buy again. Is the output gap back at zero?""",
    ("python", 'pm.economy().plot("crisis")'),
    """**What happened?** No! The crisis goes on without its cause. Look at the black line at the right. Prices fall, and people expect them to fall further. Who takes a loan today, when the money for paying it back is worth more every year? So even a rate of zero is too high. Economists call this a *deflationary spiral*.

**Predict:** the help comes one year earlier, in year 3. How much does one year change?

**Try this:** move **help** to 3, and then to 2. Then put it back to 4, and tick **trust**. Now people do not look at the prices of last year. They believe in the target of the central bank.

**What happened?** One year decides everything. With help in year 3, the bad time is over after two years, and the cumulative shortfall is 6 percentage-point years and not 32. And with trust, output is 2 percent below normal for three years, but nothing gets worse and worse. So the trust that a central bank wins in good years is worth most in bad ones.

**In class:** help for banks makes many people angry. Why should everybody pay for the mistakes of a few owners? Collect reasons for both sides. The graph can tell you what waiting costs. It cannot tell you what is fair.""",
    """## 7. Twenty years at the wheel

You are the central bank of Islandia. Each year brings news, or no news, and then you choose the real interest rate **R**. The gray line is a simple rule that never sleeps.

Keep a pencil ready. For each year with news, write one word: *demand* or *prices*.

**Predict:** in which kind of year will you be in trouble?""",
    ("python", 'pm.economy(surprises=7).plot("game")'),
    """**What happened?** At the end, you get two numbers: how far output was from its path in a usual year, and how far inflation was from its target. There is no score, and this is on purpose. The next graph shows why.

Write your two numbers down. Everybody who plays with the number 7 gets the same 20 years, so you can compare them in class.""",
    """## 8. Is there a perfect player?

Imagine a player who never makes a mistake. This player cancels every demand shock in the same year. Is every year calm now?

**Predict:** where is this player in the graph: in the corner at the lower left, where both distances are zero, or somewhere else?

**Try this:** move **answer** from 0 to 1. Then type your own two numbers from the game.""",
    ("python", 'pm.economy(surprises=7).plot("players")'),
    """**What happened?** Nobody reaches the corner. A player who never fights a price shock keeps every job, but inflation stays high for years. A player who fights each one at once keeps prices calm, and one year has an unemployment rate of 9 percent. The players who answer every shock in the same way stand on the line between them.

Along the line, one goal pays for the other. Now tick **pass**: this player lets cheap fuel pass, because it brings inflation down for free. In game 7, this point is below the line, so it is better for both goals. A clever bank can move closer to the corner, but it cannot reach it, because expensive fuel always hurts one of the two goals. The model shows the price of each choice, and people have to choose.""",
    """## 9. A plan for the whole island

Now you are the government. You have 20 years, the same surprises, and three levers:

- 🔨 **s**, new tools: people consume less now, and the island builds more
- 🪙 **deficit**: families pay lower taxes, and the government borrows more
- 🏦 **m**: the central bank answers strongly to prices, or only a little

**Predict:** is there a plan that makes all five results better?""",
    ("python", 'pm.economy(surprises=7).plot("plans")'),
    """**What happened?** Every lever gives something and takes something. More tools make the island richer in year 20, and families consume less until then. Lower taxes feel good each year, and the debt climbs. A strict central bank keeps prices calm, and more people lose their jobs in the worst year.

**In class:** four groups choose a plan each, for a family with small children, for a retired fisher with savings, for a young worker, and for somebody who is not born yet. Then compare. Do you disagree about how the island works, or about what matters?

The five bars do not show everything. Which result would you add?""",
    """## 10. What happened in real crises?

On our island, output comes back to its old path. Is this also true outside of the classroom?

The World Bank has a list of the crises of banks in the world. For 114 of them, we know output for ten years before and ten years after. The graph draws the old path of each country forward, and then it shows how far output is from it. The orange line is the middle of all crises in each year: half of them went better, and half went worse.

**Predict:** draw the orange line in the air before you run the cell. Does it fall? When is it back at zero?""",
    ("python", 'pm.economy().plot("world", country="Mexico")'),
    """**What happened?** It falls, and it does not come back. In the middle of all crises, output is still about 5 percent below the old path after ten years.

**Try this:** move **place** to 25 and to 75. The countries are very different, and many of them were above their old path after ten years. Then look for a country that you know in **Find a crisis**.

Be careful with the word *because*. Perhaps some countries grew too fast before their crisis, so the old path was never possible. Some had a war in the same years. The graph shows what came after a crisis, and not what the crisis alone has done.

So the model says one thing, and the data say another. This is no reason to throw the model away. It is a reason to ask what is missing in it. Do workers forget what they have learned, when they have no job for years? Do young firms with new ideas get no loan? You have found a question that economists still work on.""",
    """## 11. The island beside a real country

In 1997, the banks of South Korea were in deep trouble. The next year was the worst one. Can our island explain it?

First, look only at the country. The black lines are South Korea, and the dotted blue lines are an island without any shock.

**Predict:** which shocks would you give to the island? Think of **a**, **premium**, and **e**, and write down three numbers.

**Try this:** move the sliders until the blue lines come close to the black ones. In this graph, the central bank sees a demand shock in time and lowers its rate against it. So a small shock does nothing, until the rate is at zero.""",
    ("python", 'pm.economy(country="South Korea", since=1998).plot()'),
    """Here is one try, with families and firms that stop buying (**a** = −7) and banks with a high premium.""",
    ("python", 'pm.economy(country="South Korea", since=1998, a=-7, premium=4).plot()'),
    """Output is almost right: 7 percent below normal on the island, and 7.2 percent in South Korea. But look at the right graph. Prices fall on the island, and in South Korea they rose by 7.5 percent.

This mistake is the most useful part of the picture, because it asks a question. What did we forget? In [What is a coin worth?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/what-is-a-coin-worth.ipynb), you saw that the money of South Korea lost much of its value in these months. So everything from abroad became expensive. On our island, this is a price shock.

**Try this:** move **e** to 8, and tick **trust**. Now both lines are close.

Did we *prove* the story? No. With enough sliders, many stories can fit three years. A good story also has to fit things that you did not use when you chose the numbers. What would you look at next?""",
    """# Your final project

Now it is your turn. Choose a country and an event, and work through six short parts. Double-click a cell to write in it, and press **Shift** and **Enter** when you are ready.

Two pages are enough, with three figures at most, and each figure needs a title. Your project is good when it is honest. You do not lose anything when your prediction is wrong, but do not change it later.

*Your name, the country, and the event:* """,
    """## Part 1. A question

One sentence about one event. "Did prices in Peru fall after 2008?" fits on two pages. "Why are countries poor?" needs a whole library.

*Write here:* """,
    """## Part 2. A prediction

Write this part **before** you run any cell below, and put the date of today next to it. What do you expect for output, for inflation, and for jobs? Up or down? For how long? Why?

*Write here:* """,
    """## Part 3. A model

Which part of the island do you need, and which parts can you leave out? The smallest model that answers your question is the best one. These are your tools:

- 📉 `pm.shocks()` for one shock, a central bank, and prices
- 💸 `pm.spending()` for interest rates and what people buy
- 🏦 `pm.economy().plot("crisis")` for a crisis of banks
- 🏛️ `pm.debt()` for a government that borrows
- 🚢 `pm.currency()` and `pm.trade()` for news from abroad

*Write here which model you take, and what you leave out:* """,
    """## Part 4. A simulation

Hit the island with your shock, and note the first three years. The line below is only an example. Change it, so that it fits your question.""",
    ("python", "pm.shocks(a=-1).plot()"),
    """*Write here what the island does, and which numbers you have chosen, and why:* """,
    """## Part 5. A comparison

Now open the data, for the first time. Change the name of the country and the year. If your question is about jobs, prices, debt, or trade, one of these lines may fit better:

`pm.jobs().plot("world", country="Peru")` · `pm.inflation(country="Peru").plot("wave")` · `pm.policy(country="Peru").plot()` · `pm.debt(country="Peru").plot()` · `pm.trade(country="Peru").plot()`""",
    ("python", 'pm.economy(country="Peru", since=2009).plot()'),
    """*Write here where the island and the country agree, and where they do not. You find the source under each graph:* """,
    """So that others can check you, add a list on an extra page. Name the source, the years, and the unit of all your numbers, and put your code or your calculations there too.

*Write your list here:* """,
    """## Part 6. What the model misses

Take the largest difference of Part 5. Give one reason for it. Then give another reason that could be true instead. Which data would show you which of the two is right? This is the most important part, so give it one third of your text or more.

*Write here:* """,
    """**In class:** give your project to somebody else, without Part 6. Which difference does this person find? Then compare your reasons.

**Where to go next:** go back to the first notebook, [Start here: four big questions](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/start-here.ipynb). Now you know what is behind its sliders. Open a graph again, and ask it a question of your own.""",
    """# Extra: the whole island in plain Python

You can skip this part. The island needs no library. It is a loop, and each turn of the loop is one year. The circle of Section 4 is already solved by hand in the line with **x**.""",
    (
        "python",
        """path = 700        # potential output
tools = 1077
past = 2          # inflation of last year

for year in range(0, 11):
    e = 3 if year == 1 else 0                      # fuel is expensive in year 1 only
    x = 2 * 0.5 * (2 - past - e) / (1 + 0.5)       # the output gap
    inflation = past + x / 2 + e
    rate = 2 + 0.5 * (inflation - 2)
    output = path * (1 + x / 100)
    print(year, round(output, 1), round(x, 2), round(inflation, 2))

    growth = (0.2 - (rate - 2) / 100) * path - 0.1 * tools
    path = path * (1.02 + growth / (3 * tools))
    tools = tools + growth
    past = inflation""",
    ),
    """The crisis of Section 6 needs three more ideas. `max` keeps the rate of the bank from falling below zero, and two lines with `if` say when the fear begins and ends.""",
    (
        "python",
        """rescue = 4        # the year in which the banks get help
past = 2

for year in range(1, 7):
    a = -2 if year <= 3 else 0               # careful families
    premium = 4 if year < rescue else 0      # worried banks
    wish = 2 + a / 2 - premium               # the real rate that would close the gap
    rate = max(0, wish + past)               # but the bank cannot announce less than zero
    x = a - 2 * (rate - past + premium - 2)
    past = past + x / 2
    print("year", year, "  gap", round(x, 1), "  inflation", round(past, 1))""",
    ),
    """**Your task:** change `rescue` to 3. Then write a second loop around this one, `for rescue in [2, 3, 4]:`, so that one cell shows all three stories.

And how many crises of banks began in each ten years? The list of the World Bank is a table with one row for each crisis.""",
    (
        "python",
        """crises = pm.data("bank crises")
crises["ten years"] = crises.start // 10 * 10
crises.groupby("ten years").country.count()""",
    ),
    """`//` divides and forgets the rest, so 1997 becomes 199, and then 1990. The list ends in 2017, so the last number is about eight years only.

*Sources: Global Financial Development Database of the World Bank, September 2022 (CC BY 4.0), with the list of L. Laeven and F. Valencia, "Systemic Banking Crises Revisited", IMF Working Paper 18/206, 2018. Penn World Table 11.0 (R. C. Feenstra, R. Inklaar, and M. P. Timmer, "The Next Generation of the Penn World Table", American Economic Review 105, 2015, CC BY 4.0) and the World Development Indicators of the World Bank (CC BY 4.0). On output after a crisis: V. Cerra and S. C. Saxena, "Growth Dynamics: The Myth of Economic Recovery", American Economic Review 98, 2008. On falling prices and debt: I. Fisher, "The Debt-Deflation Theory of Great Depressions", Econometrica 1, 1933.*""",
]

NOTEBOOKS = {
    "start-here": START,
    "count-an-economy": COUNT,
    "try-the-production-model": PRODUCTION,
    "try-the-model-of-saving": SAVING,
    "try-the-model-of-ideas": IDEAS,
    "boats-or-ideas": GIFTS,
    "try-the-model-of-jobs": JOBS,
    "try-the-model-of-money": MONEY,
    "good-and-bad-years": YEARS,
    "interest-rates-and-spending": SPEND,
    "run-the-central-bank": BANK,
    "when-prices-speed-up": PRICES,
    "when-a-shock-hits": SHOCKS,
    "can-a-government-borrow-forever": DEBT,
    "what-can-an-island-sell": TRADE,
    "what-is-a-coin-worth": COIN,
    "run-the-whole-economy": WHOLE,
    "move-an-economy": MOVE,
    "money-trade-and-the-world": WORLD,
    "models-and-real-countries": REAL,
}
NOTEBOOKS = {name: prepare(rows, name) for name, rows in NOTEBOOKS.items()}


def build(rows: list) -> nbformat.NotebookNode:
    cells = [new_markdown_cell(c) if isinstance(c, str) else new_code_cell(c[1]) for c in rows]
    for i, cell in enumerate(cells):
        cell["id"] = f"cell-{i:02d}"
    book = new_notebook(cells=cells)
    book.metadata = {
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python"},
    }
    return book


if __name__ == "__main__":
    edition.check()
    FOLDER.mkdir(exist_ok=True)
    for name in sys.argv[1:] or NOTEBOOKS:
        rows = NOTEBOOKS[name]
        kept = name in edition.KEPT
        test = build(rows)
        for cell in test.cells:
            if cell.source == INSTALL:
                cell.source = "import pymacro101 as pm"  # test the code of this folder and not the published one
        NotebookClient(test, timeout=120, kernel_name="python3").execute()
        if not kept:
            nbformat.write(build(rows), FOLDER / f"{name}.ipynb")
        print(name, "runs without an error,", len(test.cells), "cells" + (", and its file stays as it is" if kept else ""))
