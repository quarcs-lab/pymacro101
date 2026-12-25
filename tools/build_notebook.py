"""Writes the notebooks and runs them.

    uv run python tools/build_notebook.py

Change this script and not the notebooks. A saved notebook has no output, so that it stays small.
"""

import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

FOLDER = Path(__file__).resolve().parents[1] / "notebooks"
INSTALL = "%pip install -q git+https://github.com/quarcs-lab/pymacro101\n\nimport pymacro101 as pm"

AGAIN = "Do you see an error after an update of the library? Then choose **Runtime** and **Restart session and run all**, so that Colab loads the new version."


def badge(name: str) -> str:
    return (
        "[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
        f"(https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/{name}.ipynb)"
    )


PRODUCTION = [
    f"""# Why are some countries richer than others?

{badge("try-the-production-model")}

You will answer this question with a small model of an island, and then with data for 148 countries.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. The graphs have sliders, so move them. When a cell asks for a prediction, change the number first and then run the cell. A wrong prediction is useful, because it shows you where the model surprises you.""",
    ("python", INSTALL),
    AGAIN,
    """## 1. More tools, or more people?

A small workshop on the island of Islandia has 8 people and 8 tools: hammers, ovens, computers. Together they make 16 units of output a day.

**Predict:** the workshop gets 8 more tools. Does it make twice as much? And what if 8 more people come, but no new tools?

**Try this:** move **K**, the number of tools, and go back to the start. Then move **L**, the number of people. At the end, double both.""",
    ("python", 'pm.production(A=2, K=8, L=8).plot("output")'),
    """**What happened?** Twice the tools give only 1.26 times the output, because the same people have to use all of them. Twice the people give 1.59 times the output, because they have to share the tools. Only when both double does the output double too.""",
    """## 2. One person and the tools

Now look at one person instead of the whole workshop. A small **k** is the number of tools for each person. One line opens the graph.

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
    """## 4. What do eight times the tools bring?

Today each person has 8 tools and an income of 4. A ship brings many new tools, and now each person has 64.

**Predict:** what is the new income? Replace the 32 by your own number, and run the cell.""",
    ("python", 'islandia.predict("k = 64", "y = 32")'),
    """**What happened?** Eight times the tools give only twice the income. One person can use only so many tools at the same time, so each new tool helps less than the one before.""",
    """## 5. Does the tenth tool help as much as the first?

Here is a small island with 8 people. Each bar is one more tool.

**Try this:** move the number of people. Do the last tools become more useful?""",
    ("python", 'small = pm.production(A=2, K=8, L=8)\nsmall.plot("extra")'),
    """**What happened?** The first tool adds the most, and every later tool adds less. Economists call this *diminishing returns*. More people make each tool more useful, but the bars still fall.""",
    """## 6. What if the island gets better ideas instead?

Productivity **A** is everything that makes the same tools and the same people produce more: better methods, better skills, better rules.

**Predict:** A goes from 2 to 4, and each person still has 8 tools. What is the new income?""",
    ("python", 'islandia.predict("A = 4", "y = 5")'),
    """**What happened?** Twice the productivity gives twice the income. It has no diminishing returns in this model. Look at the arrow: it points up, because the whole curve moved.

You can also change your model without a graph, and read each step:""",
    ("python", 'islandia.change("A = 6").steps()'),
    """## 7. Who earns the output?

A whole island has 800 tools and 100 people. People earn wages, and the owners of tools earn rent.

**Predict:** the island gets many more tools. Does the share of the wages go up, go down, or stay? Say it aloud, and then move **K**.""",
    ("python", 'island = pm.production(A=2, K=800, L=100)\nisland.plot("shares")'),
    """**What happened?** The bar grows, but the two shares never change. The next graph shows why. Move **K** again: the rent of each tool falls, and the wage of each person rises.""",
    ("python", 'island.plot("markets")'),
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
    """**What happened?** For these four countries, productivity explains more of the gap than tools. Go to another country in the list below the graph, and compare again.

What if every country had the productivity of the United States? Each point below is a country. Put the mouse on a point to see its name.""",
    ("python", 'usa.plot("world")'),
    """**What happened?** Most points lie above the line, so the model expects these countries to be richer than they are. Tools alone do not explain why some countries are poor. The missing part is productivity, and that is the next question of economics: where does it come from?""",
    """## 10. Your own experiment

What if tools helped more than we think? Change the power 1/3 to 1/2, and compare your equation with the one of the library. Try other powers too.""",
    ("python", 'islandia.change("y = A k^(1/2)").check()'),
    """**Three questions for you:**

1. How many tools per person does Islandia need for an income of 6? Find it with a slider.
2. Islandia has twice the tools *and* twice the people. What happens to income per person? Use `island.predict(K=1600, L=200, y=8)`.
3. Choose your own country with `pm.production(country="...")`. What would its income be with the productivity of the United States?""",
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
        'print("your equation:", islandia.y)\nprint("one line:     ", pm.production(A=2, k=8).y)\nprint("plain Python: ", round(income(8, 2), 10))',
    ),
    "The data come from the Penn World Table 11.0 (Feenstra, Inklaar and Timmer 2015, CC BY 4.0).",
]


SAVING = [
    f"""# Can a poor island catch up?

{badge("try-the-model-of-saving")}

People can use all their income today, or save a part of it and make tools for later. You will find out how far saving can bring an island, and then you will look at 142 real countries.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. Read the question first, say your answer aloud, and then move a slider. A wrong prediction is useful, because it shows you where the model surprises you.""",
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

The graph came from two equations. Now you write them, in normal mathematics. A space means "times", ^ means "to the power of", and Δ means "change". So Δk is the change in the number of tools of each person.

**Predict:** in the first year after the storm, income is 2. How many tools does each person make, how many wear out, and how many are there one year later?""",
    (
        "python",
        'islandia = pm.learn.saving("""\n    A = 2              # productivity\n    s = 0.2            # saving rate: the part of income that people save\n    d = 0.1            # the part of the tools that wears out each year\n    k = 1              # tools per person, after the storm\n    y = A k^(1/3)      # income per person\n    Δk = s y - d k     # new tools minus worn tools\n""")\n\nislandia.steps()',
    ),
    """Each person makes 0.4 new tools and loses 0.1, so one tool becomes 1.3 tools. The computer can do the same for the next years:""",
    ("python", "islandia.simulate(years=5)"),
    """**What happened?** Look at the last column: in these years, each person gains about 0.3 tools a year. But income rises by 0.18 in the first year, and only by 0.11 in the fifth. Each new tool helps less than the one before, and this is one reason why growth becomes slower.""",
    """## 3. Can an island save its way to endless growth?

Now there is no storm. Each person has 8 tools, and the island rests at an income of 4. Then people decide to save 30 percent of their income, and not 20 percent.

**Predict:** does income now grow for ever? If not, where does it stop?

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
    """**What happened?** This island is poor, and it does not grow at all, because it already rests. A country does not grow fast because it is poor. It grows fast because it is far below its *own* resting point.""",
    """## 5. Is more saving always better?

More saving means more income at rest, but people cannot use the part that they save. In the next graph, y* is the income at rest, and c* is the part of it that people can use.

**Your task:** find the saving rate **s** that gives people the most to use. Then save much more than that. What do people win, and what do they lose?""",
    ("python", 'pm.saving().plot("rest")'),
    """**What happened?** The best saving rate is about one third. It is the same number as the power 1/3 in the equation of income. With more saving, income still rises, but people use so much of it to replace worn tools that less is left for them.""",
    """## 6. Do poor countries catch up?

Each point in this graph is a real country. Points on the left were poor in 1950, and points high up grew fast from then until 2022.

**Predict:** did the poor countries grow faster than the rich ones?

Look at all points first. Then look only at the orange ones. These 20 countries founded the OECD, a club of mostly rich countries.""",
    ("python", 'pm.saving().plot("world")'),
    """**What happened?** Among the orange countries, the poorer ones grew faster, and the distance became smaller. Among all 142 countries there is almost no such rule.

Section 4 gives you a possible reason. The founders of the OECD are similar in many ways, so their resting points may be close to each other. The world is much more different: countries do not save the same, and they do not have the same productivity. A graph alone cannot prove this, but it fits the model.

**Your task:** find your own country in the list below the graph. Did it grow faster or slower than the countries with a similar income in 1950?""",
    """## 7. Your own experiment

1. The storm of Section 1 comes again, but now people save 40 percent. After how many years is income back at 4? Use `pm.saving(k=1, s=0.4).plot("path")`.
2. Better ideas raise productivity from 2 to 3. Is income at rest 1.5 times as high, or more? Use `pm.saving(A=3)`, and look for y*. Why are there more tools too?
3. Write one question of your own that a slider can answer. Predict, move, and explain the result in two sentences.""",
    """## 8. Extra: the same years in plain Python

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
        'print("your equations:", islandia.simulate(years=50).table["y"].iloc[-1].round(6))\nprint("one line:      ", pm.saving(k=1).simulate(years=50).table["y"].iloc[-1].round(6))\nprint("plain Python:  ", round(incomes[-1], 6))',
    ),
    "The income of countries comes from the Maddison Project Database 2023 (Bolt and van Zanden 2025, CC BY 4.0). It is in dollars of 2022, without the differences in prices between countries.",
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

**Predict:** does the island ever come back to its old income? When does it grow fastest? Press **Play** and watch the thick bar between the two lines. It shows how many tools the island gains in a year.""",
    ("python", "pm.saving(k=1).plot()"),
    """**What happened?** The island grows fastest right after the storm. Then the new tools only replace the worn ones, and the island rests at its old income of 4.""",
    """## 3. Can an island save its way to endless growth?

Now nothing breaks, but people save 30 percent and not 20 percent.

**Predict:** income is 4 today. Where does it come to rest? Change the 6, and run the cell.""",
    ("python", 'pm.saving().predict(s=0.3, y=6, after="rest")'),
    """The next graph shows why. Press **Play**, and watch the thick bar again.""",
    ("python", "pm.saving().change(s=0.3).plot()"),
    """**What happened?** Income rises, and then it rests again, at a higher level. Saving more helps once. But people cannot use the part that they save.

**Your task:** the next graph shows the income at rest, y*, and the part that people can use, c*. Find the saving rate **s** that gives them the most.""",
    ("python", 'pm.saving().plot("rest")'),
    """## 4. What if more people look for new ideas?

Five percent of the people do research. Now it becomes ten percent. A researcher makes no goods, but everybody can use a new idea.

**Predict:** is income in the first year "up", "down", or the "same"? Write your word in the cell.""",
    ("python", 'pm.ideas().predict(share=0.1, y="up", after=1)'),
    """And later? This graph shows 100 years. Move **share** too: can a country do too much research?""",
    ("python", "pm.ideas().change(share=0.1).plot()"),
    """**What happened?** Income falls at once, and later the island passes its old path. Growth goes on, because everybody can use an idea at the same time.""",
    """Now put two islands side by side. One lost most of its tools in a storm and saves for new ones. The other one looks for new ideas.

**Predict:** which island is ahead after 20 years? And which one still grows after 150 years?""",
    ("python", "pm.ideas().compare(pm.saving(k=1)).plot()"),
    """**What happened?** Saving brings fast growth that fades, because more and more new tools only replace old ones. Ideas do not wear out, and everybody can use them at the same time. This growth is slow, but it goes on.""",
    """## 5. Why is the unemployment rate never zero?

Each month, 1 percent of the workers lose their job, and 19 percent of the unemployed people find one.

**Predict:** the rate starts at 10 percent. Where does it go?""",
    ("python", "pm.jobs().plot()"),
    """Now both numbers are half as large: fewer people lose their job, and fewer people find one.

**Predict:** where does the rate come to rest now? And what changes for a person without a job?""",
    ("python", 'pm.jobs().predict(s=0.005, f=0.095, u=2.5, after="rest")'),
    """**What happened?** People lose jobs all the time, so somebody is always searching. When both numbers are half as large, the rate stays at 5 percent, but each search takes twice as long.""",
    """## 6. What if the wage cannot fall?

Firms need fewer people. In this graph the wage cannot go below 6.

**Try this:** read how many people find no job. Then move **floor** to 0, so that the wage can fall. What do the workers win, and what do they lose?""",
    ("python", "pm.labor(floor=6).change(demand=170).plot()"),
    """# Good years and bad years

## 7. Along the curve, or the whole curve?

A higher real interest rate R makes loans expensive, so people spend less. The output gap x says how far output is above or below its normal level, in percent.

**Try this:** move **R**, and then move the demand shock **a**. Which one moves the point along the curve, and which one moves the whole curve?""",
    ("python", "pm.spending().plot()"),
    """## 8. You are the central bank

People lose confidence, and demand falls by 2 percent.

**Your task:** find the interest rate **i** that brings the output gap back to zero. A green star tells you when you hit it. Then set **a** to −10. Can you still do it?""",
    ("python", "pm.policy().change(a=-2).plot()"),
    """**What happened?** A rate of 3 percent closes the gap. For the large shock, even a rate of zero is not low enough. This happened to many central banks after 2008.""",
    """## 9. What does it cost to bring inflation down?

Fuel becomes expensive, and inflation jumps from 2 to 4 percent. In this model it stays there, because people expect next year what they saw this year.

**Your task:** bring inflation back to 2 percent with the output gap **x** and its **years**. Find two ways. The line under the title says how much output each way costs.""",
    ("python", "pm.inflation(e=2).plot()"),
    """**What happened?** One very bad year and four slightly bad years cost the same: together, 4 percent of the output of one normal year.""",
    """## 10. A shock from start to end

Now everything works together. Inflation rises by itself, the central bank answers, and output falls.

**Predict:** how do inflation and output come back? Press **Play**.""",
    ("python", "pm.shocks(e=3).plot()"),
    """**Try this:** move **m**. A strict central bank has a large m. Inflation rises less, but what happens to output in the first year? And does the island lose less output in all years together?

The next graph has a different shock: four good years.""",
    ("python", "pm.shocks(a=2, years=4).plot()"),
    """**What happened?** The boom feels good, and inflation rises slowly. When it ends, output falls below its normal level, until inflation is back. Over all years, the good years and the bad years cancel out.""",
    """## 11. When does public debt stop growing?

The debt of the government is 60 percent of GDP. Income grows by 5 percent, and the interest rate is 3 percent.

**Try this:** where does the debt come to rest?""",
    ("python", "pm.debt().plot()"),
    """**Predict:** the interest rate rises to 6 percent. How large is the debt after 60 years? 1 means 100 percent of GDP.""",
    ("python", "pm.debt().predict(i=0.06, debt=1, after=60)"),
    """**What happened?** When income grows faster than interest, the debt ratio comes to rest. When the interest rate is higher than the growth rate, the ratio rises faster and faster.""",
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
    ("python", 'island.predict("e = 3", "π = 5")'),
    ("python", 'island.change("e = 3").plot()'),
    """## Extra: the same model in plain Python

You can skip this part. The library writes the program for you:""",
    ("python", "pm.saving(k=1).python(years=60)"),
    "And these are the years as a table:",
    ("python", "pm.saving(k=1).simulate(years=10)"),
]

WORLD = [
    f"""# Money, trade, and the whole economy

{badge("money-trade-and-the-world")}

This notebook has six more economies that you can move. They show what a country makes, what its money is worth, and what it gains from other countries.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. When a cell asks for a prediction, change it first and then run the cell.""",
    ("python", INSTALL),
    AGAIN,
    """## 1. Does buying from abroad make a country richer or poorer?

GDP is the value of everything that the island makes in a year. Here it is 100.

A bakery on Islandia buys an oven from another country. The oven costs 5, so investment **I** rises from 20 to 25, and imports rise from 18 to 23.

**Predict:** does GDP go "up", "down", or stay the "same"?""",
    ("python", 'pm.accounts().predict(I=25, imports=23, Y="up")'),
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

The trend of output grows by 2 percent a year. In the three bad years, output is 4 percent below this trend.

**Predict:** the unemployment rate is 5 percent in a normal year. How high is it in the first bad year?""",
    ("python", "pm.cycle().predict(x=-4, u=9)"),
    """**What happened?** In this model, 1 percent less output means half a point more unemployment. So 4 percent less output gives 5 + 2 = 7 percent.

**Your task:** find an output gap **x** below zero for which output still grows in year 1. Is that a good year or a bad year?""",
    ("python", "pm.cycle().plot()"),
    """## 5. Why does a strong country trade with a weak one?

One worker of Mainland makes 6 apples or 3 computers. One worker of Islandia makes only 4 apples or 1 computer. Mainland is better at both.

**Predict:** can Islandia still offer something to Mainland? Move the world price **p** of a computer. For which prices do both countries have more than alone?""",
    ("python", "pm.trade().plot()"),
    """**What happened?** Both win when the price is between 2 and 4 apples. For one computer, Islandia gives up 4 apples and Mainland only 2. So Mainland makes computers, and Islandia makes apples. Economists call this *comparative advantage*.

**Your task:** move workers to other jobs, until the world has more apples *and* more computers. Nobody works more.""",
    ("python", 'pm.trade().plot("workers")'),
    """**Write it yourself:** the price of a computer is what a worker gives up to make one. Change the numbers, and see when a computer becomes cheap.""",
    (
        "python",
        """worker = pm.learn.trade(\"\"\"
    apples per worker = 4
    computers per worker = 1
    price of a computer = apples per worker / computers per worker
\"\"\")

worker.plot()""",
    ),
    """## 6. What is a currency worth?

The same basket of goods costs 2 coins on Islandia and 200 yen abroad. So one coin is worth 100 yen, and the basket costs the same everywhere.

**Predict:** prices on Islandia double. What is a coin worth then?""",
    ("python", 'pm.currency().predict("prices = 4", "normal E = 200")'),
    """## 7. Can a country choose everything?

Islandia keeps the value of its currency fixed, and money can cross the border freely. Then the interest rate abroad rises from 4 to 5 percent.

**Predict:** what happens to the output of Islandia? Change the "same" to "up" or "down" if you like.""",
    ("python", 'pm.currency().predict(foreign=5, x="same")'),
    """**What happened?** With a lower interest rate at home, everybody would move their money abroad. To keep the currency fixed, Islandia has to take the higher rate too, and people spend less.

**Your task:** save the output of Islandia. Use the two boxes, and say what the island gives up each time.""",
    ("python", "pm.currency().change(foreign=5).plot()"),
    """**What happened?** A country can have two of these three things: a fixed currency, an open border for money, and its own interest rate. It cannot have all three.""",
    """## 8. The whole economy

Now saving, tools, inflation, and the central bank work together.

**Predict:** a price shock makes the island poorer for some time. Is income still lower after 40 years?""",
    ("python", 'pm.economy().predict(e=3, y="down", after=40)'),
    """And when people save 30 percent of their income, and not 20 percent?""",
    ("python", 'pm.economy().predict(s=0.3, y="same", after=40)'),
    """**What happened?** Shocks pass. Saving and productivity move the trend, so their effect stays. Here you can try everything at once:""",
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
    V = 4                                   # how often a coin changes hands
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

In the middle of the 1950s, people in South Korea had less income than people in Ghana. The dashed line shows an economy that starts like South Korea in 1870 and grows by the same percentage every year.

**Predict:** which steady growth brings South Korea from its first income to its income of 2022: 3, 6, or 9 percent a year? Move **growth** until you find it.

**Try this:** tick **Ratio scale**. Steady growth is a straight line now. When was South Korea faster than its average?""",
    ("python", 'pm.growth(country="South Korea", other="Ghana").plot()'),
    """**What happened?** Fifty times the income needs only 2.6 percent a year, because it lasted 152 years. A small percentage is a very large change after a long time.

But the growth was not steady. Most of it came after 1960, and those years were much faster than the average.""",
    """## 3. Do poor countries catch up?

The model of saving says: a country far below its own resting point grows fast, and it slows down when it comes closer.

**Predict:** did the poor countries of 1950 grow faster than the rich ones?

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

**Your task:** write the name of your own country in the cell above, and run it again. Which bad years stay bad with every trend?""",
    """## Use your own numbers

`pm.data()` lists the tables behind these graphs, and each table is ready for your own questions.""",
    ("python", 'spending = pm.data("spending")\nspending[spending.country == "Kenya"].tail()'),
    """You can also give the numbers of any economy to the graph of good and bad years, one number for each year:""",
    ("python", 'pm.cycle(output=[100, 103, 107, 104, 105, 110, 114, 118, 113, 117], name="My town").plot()'),
]

NOTEBOOKS = {
    "try-the-production-model": PRODUCTION,
    "try-the-model-of-saving": SAVING,
    "move-an-economy": MOVE,
    "money-trade-and-the-world": WORLD,
    "models-and-real-countries": REAL,
}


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
    FOLDER.mkdir(exist_ok=True)
    for name in sys.argv[1:] or NOTEBOOKS:
        rows = NOTEBOOKS[name]
        test = build(rows)
        for cell in test.cells:
            if cell.source == INSTALL:
                cell.source = "import pymacro101 as pm"  # test the code of this folder and not the published one
        NotebookClient(test, timeout=120, kernel_name="python3").execute()
        nbformat.write(build(rows), FOLDER / f"{name}.ipynb")
        print(name, "runs without an error,", len(test.cells), "cells")
