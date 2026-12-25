"""Writes the notebooks and runs them.

    uv run python tools/build_notebook.py

Change this script and not the notebooks. A saved notebook has no output, so that it stays small.
"""

from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

FOLDER = Path(__file__).resolve().parents[1] / "notebooks"
INSTALL = "%pip install -q git+https://github.com/quarcs-lab/pymacro101\n\nimport pymacro101 as pm"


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
    """## 1. Meet the island

Every person on Islandia works with some tools: hammers, ovens, computers. One line opens the island.

**Try this:** move **k**, and then move **A**. One slider moves the point along the curve. The other one moves the whole curve. Which one does what?""",
    ("python", "pm.production(A=2, k=8).plot()"),
    """## 2. Write the model yourself

The graph came from one equation. Now you write it, in normal mathematics. A space means "times", and ^ means "to the power of". The words after # say what each letter means.""",
    (
        "python",
        'islandia = pm.learn.production("""\n    A = 2                 # productivity\n    k = 8                 # tools per person\n    y = A k^(1/3)         # income per person\n""")\n\nislandia.steps()',
    ),
    "This is the graph of *your* equation. It has a slider for each number that you typed.",
    ("python", "islandia.plot()"),
    """## 3. What do eight times the tools bring?

Today each person has 8 tools and an income of 4. A ship brings many new tools, and now each person has 64.

**Predict:** what is the new income? Replace the 32 by your own number, and run the cell.""",
    ("python", 'islandia.predict("k = 64", "y = 32")'),
    """**What happened?** Eight times the tools give only twice the income. One person can use only so many tools at the same time, so each new tool helps less than the one before.""",
    """## 4. Does the tenth tool help as much as the first?

Here is a small island with 8 people. Each bar is one more tool.

**Try this:** move the number of people. Do the last tools become more useful?""",
    ("python", 'small = pm.production(A=2, K=8, L=8)\nsmall.plot("extra")'),
    """**What happened?** The first tool adds the most, and every later tool adds less. Economists call this *diminishing returns*. More people make each tool more useful, but the bars still fall.""",
    """## 5. What if the island gets better ideas instead?

Productivity **A** is everything that makes the same tools and the same people produce more: better methods, better skills, better rules.

**Predict:** A goes from 2 to 4, and each person still has 8 tools. What is the new income?""",
    ("python", 'islandia.predict("A = 4", "y = 5")'),
    """**What happened?** Twice the productivity gives twice the income. It has no diminishing returns in this model. Look at the arrow: it points up, because the whole curve moved.""",
    """## 6. Who earns the output?

A whole island has 800 tools and 100 people. People earn wages, and the owners of tools earn rent.

**Predict:** the island gets many more tools. Does the share of the wages go up, go down, or stay? Say it aloud, and then move **K**.""",
    ("python", 'island = pm.production(A=2, K=800, L=100)\nisland.plot("shares")'),
    """**What happened?** The bar grows, but the two shares never change. The next graph shows why. Move **K** again: the rent of each tool falls, and the wage of each person rises.""",
    ("python", 'island.plot("markets")'),
    """## 7. Tools or productivity?

Mainland has 64 tools per person, and its productivity is 6. Its income is six times as high as in Islandia. Which part comes from tools, and which part from productivity?""",
    (
        "python",
        'mainland = pm.production(A=6, k=64, name="Mainland")\nmainland.compare(pm.production(A=2, k=8)).plot()',
    ),
    """Follow the arrows. The orange arrow shows what Islandia gains with the tools of Mainland. The green arrow shows what it still needs: productivity.

## 8. Real countries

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
    """## 9. Your own experiment

What if tools helped more than we think? Change the power 1/3 to 1/2, and compare your equation with the one of the library. Try other powers too.""",
    ("python", 'islandia.change("y = A k^(1/2)").check()'),
    """**Three questions for you:**

1. How many tools per person does Islandia need for an income of 6? Find it with a slider.
2. Islandia has twice the tools *and* twice the people. What happens to income per person? Use `island.predict(K=1600, L=200, y=8)`.
3. Choose your own country with `pm.production(country="...")`. What would its income be with the productivity of the United States?""",
    """## 10. Extra: the same results in plain Python

You can skip this part. It shows that the library hides nothing. This command writes the Python program of your equation:""",
    ("python", "islandia.python()"),
    "And this is the graph of Section 1, without the library and without its sliders:",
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


MOVE = [
    f"""# What happens if ...?

{badge("move-an-economy")}

Ten small economies stand in this notebook. Each one opens with one short line, and each one has sliders. You move something, and the economy answers.

You need no Python for this. Press the ▶ button at the left of each gray cell, from top to bottom. Read the question first, and say your answer aloud before you move a slider.

The graphs need the internet once, to load the drawing library. After that, the sliders work inside your browser.""",
    ("python", INSTALL),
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

NOTEBOOKS = {"try-the-production-model": PRODUCTION, "move-an-economy": MOVE}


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
    for name, rows in NOTEBOOKS.items():
        test = build(rows)
        for cell in test.cells:
            if cell.source == INSTALL:
                cell.source = "import pymacro101 as pm"  # test the code of this folder and not the published one
        NotebookClient(test, timeout=120, kernel_name="python3").execute()
        nbformat.write(build(rows), FOLDER / f"{name}.ipynb")
        print(name, "runs without an error,", len(test.cells), "cells")
