# pymacro101

[![Tests](https://github.com/quarcs-lab/pymacro101/actions/workflows/tests.yml/badge.svg)](https://github.com/quarcs-lab/pymacro101/actions/workflows/tests.yml)
[![Website](https://github.com/quarcs-lab/pymacro101/actions/workflows/docs.yml/badge.svg)](https://quarcs-lab.github.io/pymacro101/)

**Website: [quarcs-lab.github.io/pymacro101](https://quarcs-lab.github.io/pymacro101/)** with all [lessons](https://quarcs-lab.github.io/pymacro101/lessons/), all [models](https://quarcs-lab.github.io/pymacro101/models/), a [reference](https://quarcs-lab.github.io/pymacro101/reference/), and a [page for teachers](https://quarcs-lab.github.io/pymacro101/teachers.html). The graphs move there too.

Macroeconomic models for a first course, in Python. Every graph has a slider for each number of the model, so students move an economy and watch what happens.

```python
import pymacro101 as pm

pm.production(A=2, k=8).plot()
```

Every model comes in two forms that give the same numbers and the same graphs:

- **Learn:** write the numbers and the equations in normal mathematics, and see each step.
- **Simulate:** get the results in one line.

Twenty lessons open in Google Colab, with nothing to install on your computer:

- [Start here: four big questions](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/start-here.ipynb) The first lesson, for students who have never used Python: growth, bad years, prices, and trade.
- [What does a whole country make?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/count-an-economy.ipynb) One lesson about GDP, prices, and a first model of your own, with data for 191 countries.
- [What happens if ...?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/move-an-economy.ipynb) Ten economies that you can move, from growth to public debt.
- [Money, trade, and the whole economy](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/money-trade-and-the-world.ipynb) Six more economies: GDP, money, good and bad years, trade, the currency, and all together.
- [Do the models work in real countries?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/models-and-real-countries.ipynb) Seven models beside the data of three public databases.
- [Why are some countries richer than others?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-production-model.ipynb) One lesson about the production model, with data for 148 countries.
- [Can a poor island catch up?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-model-of-saving.ipynb) One lesson about the model of saving, with data for 149 countries.
- [Can growth go on forever?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-model-of-ideas.ipynb) One lesson about the model of ideas, with data for 80 countries.
- [Which gift lasts: boats or ideas?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/boats-or-ideas.ipynb) One story in four linked graphs: a gift of tools, a gift of ideas, and the 40 years after them.
- [Why is somebody always looking for a job?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-model-of-jobs.ipynb) One lesson about wages and unemployment, with data for 144 countries.
- [Who makes prices rise?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/try-the-model-of-money.ipynb) One lesson about money, prices, loans, and very high inflation, with data for 90 countries.
- [Good years and bad years](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/good-and-bad-years.ipynb) One lesson about output, its trend, and jobs, with data for 127 countries.
- [Interest rates and spending](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/interest-rates-and-spending.ipynb) One lesson about loans, the rounds of spending, and fear, with data for 81 countries.
- [Run the central bank](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-central-bank.ipynb) One lesson about the rate that closes a gap, late help, and the limit at zero, with data for 39 central banks.
- [When prices speed up](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/when-prices-speed-up.ipynb) One lesson about firms, memory, trust, and the cost of lower inflation, with the wave of 2022 in 117 countries.
- [When a shock hits an island](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/when-a-shock-hits.ipynb) One lesson about demand shocks, price shocks, the rule of a central bank, and trust, with the years 2008 and 2009 in 120 countries.
- [Can a government borrow forever?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/can-a-government-borrow-forever.ipynb) One lesson about interest against growth, nervous lenders, and the question who pays, with the public debt of 191 countries.
- [What can a small island sell?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/what-can-an-island-sell.ipynb) One lesson about trade: what to sell, who wins and who loses, and what a trade deficit means, with data for 143 countries.
- [What is a coin worth?](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/what-is-a-coin-worth.ipynb) One lesson about exchange rates, fixed and flexible currencies, and currency crises, with data for 178 countries.
- [Run the whole economy](https://colab.research.google.com/github/quarcs-lab/pymacro101/blob/main/notebooks/run-the-whole-economy.ipynb) The last lesson: one shock on its way through the island, a crisis of banks, 20 years as the central bank, a plan for the government, 114 real crises, and a final project in six parts.

**One notebook for each function:** the [reference](https://quarcs-lab.github.io/pymacro101/reference/) lists all functions, the 49 data functions, and the ten commands of every model. Each of them has its own small notebook with the button **Open in Colab**, so you can try it alone. The files are in [notebooks/reference](notebooks/reference).

This is an early version, so names can still change.

## The models

- `pm.production(A=2, k=8)`: tools, people and productivity become income
- `pm.growth(1, 3)`: two islands that grow at different rates. `names=["North", "South"]` gives them names.
- `pm.saving(k=1)`: saving, wear, and the way to the resting point. **Play** lets the years pass. `.plot("gifts", guide=True)` tells a story in four linked graphs: which gift lasts, boats or ideas?
- `pm.ideas()`: more research means less income today and more income later. `.plot("share")` shows the best share of researchers.
- `pm.jobs()`: the unemployment rate, month by month. `pm.jobs().plot("diagram")` shows why it stops above zero, and `pm.jobs(country="Spain", other="Japan")` shows real countries.
- `pm.labor()`: demand and supply for labor, with a wage that moves or a lowest wage
- `pm.debt()`: public debt as a share of output, its resting point, and its tipping point. `.plot("forces")` shows what interest, growth, and new loans do in one year, `.plot("budget")` the coins of one year, and `.plot("units")` the same debt in units and as a share of output. `.plot("starts")` compares governments with different debts, `.plot("lenders")` shows lenders who become nervous, and `.plot("gift")` a gift that becomes a tax. `pm.debt(country="Ireland", other="Kenya")` shows real governments, `.plot("groups")` rich and poor countries, and `.plot("world", country="Kenya")` who pays the most interest.
- `pm.spending()`: the real interest rate and the output gap. `.plot("projects")` shows which plans are worth a loan, `.plot("parts")` who buys less, and `.plot("saving")` what saving leaves for new tools. `pm.spending(first=-1, share=0.5)` adds up the rounds of spending, and `pm.spending(country="Spain")` shows estimates of investment and consumption in a real country.
- `pm.policy()`: the interest rate of the central bank meets the line of spending. The rate stops at zero, and `premium=2` adds the extra interest that worried banks ask. `.plot("strict")` splits a rate into the real rate and expected inflation, `.plot("parts")` shows who fills a gap, `.plot("late")` shows help that comes too late, and `.plot("room")` shows how much the bank can undo. `pm.policy(country="Brazil")` opens a real central bank, and `.plot("rule")` puts a simple rule beside it.
- `pm.inflation()`: inflation, the output gap, and price shocks. `.plot("lines")` shows how the line of prices moves one year later, `.plot("firms")` shows two kinds of firms, `.plot("trust")` compares people who remember with people who trust their bank, `.plot("busy")` shows a good year every year, and `.plot("rate")` and `.plot("plans")` show the way back to low inflation. `pm.inflation(country="Chile").plot("wave")` shows the wave of 2022. `pm.inflation(country="Egypt", other="Japan")` shows what the same goods cost in real countries since 1999.
- `pm.shocks()`: demand and supply together, year by year, with **Play**. `.plot("rule")` shows the rate that a bank wants for each inflation, and `.plot("rate")` its rate in each year, with a box that stops it at zero. `.plot("banks")` compares a patient and a strict bank, `.plot("trust")` compares the cumulative shortfall with memory and with trust, and `.plot("loop")` draws the path of the island. `.plot("world", country="Chile")` shows which shock a real year looks like.
- `pm.accounts()`: the parts of GDP. `.plot("counts")` is a small game about what belongs to GDP, and `.plot("prices")` separates more goods from higher prices.
- `pm.money()`: the growth of money, output, and prices. `pm.money(country="Bolivia", other="Brazil")` shows real countries since 1980.
- `pm.loan()`: what a loan pays in coins and in goods, and who wins when prices rise by surprise. `pm.loan(country="Türkiye")` shows savings in a real bank.
- `pm.budget()`: a government that pays with new coins, and the inflation that follows
- `pm.cycle()`: output around its trend, and the unemployment rate. `x=[-2, -4, -2]` gives each year its own gap, and `.plot("map")` shows the way from the interest rate to jobs and prices.
- `pm.trade()`: fish and shoes, two countries, and why both can win. `.plot("limits")` shows between which prices they trade, `.plot("workers")` the same workers in other jobs, and `.plot("winners")` who wins, who loses, and what a tariff does. `pm.trade(country="Kenya")` shows the exports and imports of a real country.
- `pm.balance()`: saving, new tools, and the trade balance, NX = S − I. `.plot("uses")` shows where the savings go, `.plot("tariff")` why a tariff can leave a deficit as it is, and `.plot("loan")` how a country pays its loans back. `pm.balance(country="Norway")` shows a real country.
- `pm.currency()`: what a coin is worth in the notes of another country, and the interest rate abroad. Two boxes to tick fix the coin and open the border. `.plot("prices")` and `.plot("haircut")` show the long run, `.plot("jump")` one morning at the bank, `.plot("choice")` the same news with a flexible and with a fixed coin, `.plot("goals")` three goals of which a country can have two, `.plot("box")` a bank that runs out of notes, and `.plot("debt")` a debt in the money of others. `pm.currency(country="Japan", other="Mexico")` shows the money of real countries since 1970.
- `pm.economy()`: the whole island. It grows for 40 years, and shocks push output away from its path, so the long run and the short run meet. `.plot("map")` shows how one year goes from the rate to jobs, tools, and public debt. `.plot("banks")` shows who carries a loss, and `.plot("crisis")` a crisis with early or late help and a rate that stops at zero. `.plot("players")` compares careful players of the game, and `.plot("plans")` three plans for 20 years. `.plot("world", country="Mexico")` follows output after 114 crises of banks, and `pm.economy(country="South Korea", since=1998, a=-7, premium=4)` puts the island beside a real country.

**Play:** `pm.economy(surprises=7).plot("game")` makes you the central bank for 20 years. News arrives each year, you choose the interest rate, and a simple rule plays beside you. The same number always brings the same surprises, so a class can play one game. `pm.economy(surprises=7).simulate(R=[2, 2, 4])` plays it with a list of rates.

**Compare two ways to grow:** `pm.ideas().compare(pm.saving(k=1)).plot()` shows growth that goes on beside growth that fades.

`help(pm.saving)` shows the numbers that a model takes. Interest rates, inflation, and gaps are in percent, so 2 is 2 percent. Shares are parts of one, so a saving rate of 0.2 is 20 percent. The rates of `pm.debt()` are parts of one too, because they multiply the debt: 0.04 is 4 percent.

## Real data

`pm.facts` has 49 functions for real countries, one for each topic. The name of the function is the name of the topic. You choose the countries and the years:

```python
pm.facts.inflation(["Bolivia", "Peru", "Japan"], since=1992).plot()  # your countries and your years
pm.facts.income_per_person(["South Korea", "Bolivia"], form="relative", since=1950).plot()  # the United States is 100
pm.facts.unemployment_rate("OECD", country="Greece", since=2000).plot()  # a group, and one country in color
pm.facts.government_debt_ratio("Latin America and Caribbean", year=2024).plot()  # one year, as bars
```

- **Growth and income:** `income_per_person`, `income_then_and_now`, `growth_and_income`, `researchers_and_income`, `researchers_and_growth`, `predicted_and_actual_income`, `sources_of_income_gaps`, `capital_per_person`, `productivity`, `investment_and_income`, `population`
- **Output in good and bad years:** `countries_with_falling_output`, `real_and_nominal_growth`, `income_at_common_prices`, `parts_of_output`, `real_output`, `output_and_trend`, `output_gap`, `growth_and_output_gap`, `output_gap_and_unemployment`, `output_gap_and_inflation`, `growth_of_investment_and_consumption`
- **Work:** `unemployment_rate`, `employment_rate`, `labor_share`, `unemployment_and_income`, `self_employment_and_income`
- **Prices and money:** `inflation`, `price_of_a_basket`, `money_growth`, `money_growth_and_inflation`, `deposit_rate_and_inflation`, `countries_with_high_inflation`, `real_interest_rate`, `real_interest_rate_and_investment`, `big_mac_index`
- **Central banks:** `central_bank_rate`, `central_bank_rate_cuts`, `central_bank_rate_and_inflation`
- **Government:** `government_debt_ratio`, `debt_and_interest_payments`
- **Trade:** `exports_and_imports`, `trade_balance`, `saving_and_investment`
- **Currencies and crises:** `currency_value`, `currency_crises`, `inflation_and_currency_value`, `real_exchange_rate`, `output_after_bank_crises`

`since=`, `until=`, and `year=` choose the years. `form=` is `"level"`, `"growth"`, `"change"`, `"log"`, `"index"`, or `"relative"`. `by="region"` compares groups of countries, and `data=` takes your own table. `.table()`, `.text`, `.sources()`, `.change()`, and `.compare()` work too. [Countries, years, and forms](https://quarcs-lab.github.io/pymacro101/choose-data.html) shows all of this with examples, and [the gallery](https://quarcs-lab.github.io/pymacro101/facts/gallery.html) has all graphs.

`pm.inflation()` is the model of inflation, and `pm.facts.inflation()` shows real countries.

## Plot or table?

Begin with `.plot()`. A graph shows a pattern, and its sliders let students try something. Use `.table()` when the numbers themselves matter.

```python
island = pm.saving(k=1)

island.plot()  # the graph
island.table()  # every number of the model, with its letter and its meaning
island.table(years=5)  # the first five years, the same as island.simulate(years=5)
island.simulate(years=50).table("y", every=10)  # only income, and only every tenth year
island.simulate(years=50).plot()  # the same years as a graph
island.change(s=0.3).plot(steps=True)  # the change in small steps, with a button for the next one
```

`.plot()` takes the name of a graph, or `x` and `y` for a graph of your own, and `sliders`, `country`, `steps`, and `guide`. `.table()` takes letters, `years`, `every`, and several values of one letter. [Graphs and tables](docs/graphs-and-tables.qmd) is the full guide: every argument with an example, what cannot go together, and the names of all graphs.

`.simulate()`, `.change()`, and `.compare()` give a result that has both: `.plot()` and `.table()`. Without either of them, a notebook shows the table. `.data` holds the numbers for pandas, with all decimals: `island.simulate(years=50).data["y"]`.

[Great Tables](https://posit-dev.github.io/great-tables/) draws the tables. `.table().gt` gives you its object, for your own colors. `pm.table({"Japan": 2.6, "Niger": 0.4}, title="Unemployment")` makes a table of your own numbers in the same look.

## Install

This line gives you version 0.26.0:

```bash
pip install git+https://github.com/quarcs-lab/pymacro101@f24b053172c3ce775870bf95934194e3548098d5
```

For the newest version, leave out the `@` and everything after it. In Google Colab, put `%pip install -q` in the place of `pip install`.

A notebook always loads the same version, so its graphs show the same numbers next year. All notebooks load version 0.26.0.

## What a graph shows

- **Several sliders at once**, or a box to type a number.
- **The start stays visible.** An orange arrow is a move along the curve. A green arrow is a move of the whole curve.
- **Step by step.** In most model graphs, move one slider and press the button **Step by step**. Then **Next** explains the change: a line shifts (green), the old point is no equilibrium, the economy moves along the other line (orange), and it arrives at a new equilibrium. In a model with years, the steps go on year by year. `.plot(steps=True)` opens a graph in this way.
- **The equation with its numbers**, such as y = A k^(1/3) = 2 × 64^(1/3) = 8.
- **A question at the start, and then a sentence in plain words**, such as "With 8 times the tools per person, Islandia has twice the income per person."

The browser calculates the model, so the sliders also work in a saved web page and in a notebook that is not running. The graph needs the internet once, to load the drawing library. `.figure` gives the same graph as a normal Plotly figure, without sliders.

## Learn: write the model yourself

```python
islandia = pm.learn.production("""
    A = 2                 # productivity
    k = 8                 # tools per person
    y = A k^(1/3)         # income per person
""")

islandia.equations()  # the equations, as in a book
islandia.steps()  # y = A k^(1/3) = 2 × 8^(1/3) = 4
islandia.plot()  # the graph of your equation, with its sliders
islandia.predict(k=64, y=32)  # say what you expect, and then see the answer
islandia.change(k=64)  # an experiment: the start and now, side by side
islandia.change("y = A k^(1/2)").check()  # compare your own equation with the library
islandia.python()  # the same calculation in Python
```

A change of a number needs no quotation marks, and a new equation does. The same works for `pm.learn.saving`, `ideas`, `jobs`, `labor`, `debt`, `spending`, `policy`, `inflation`, `shocks`, `accounts`, `money`, `loan`, `budget`, `cycle`, `trade`, `balance`, `currency`, and `economy`. `help(pm.learn.shocks)` shows the equations to type.

`pm.learn.model` does the same for a model of your own, with any letters. It gets its sliders from the numbers that you type:

```python
economy = pm.learn.model("""
    A = 2                 # productivity
    s = 0.2               # saving rate
    d = 0.1               # depreciation rate
    k = 1                 # tools per person
    y = A k^(1/3)         # income per person
    Δk = s y - d k        # change in tools
""")

economy.plot(x="k", y=["s y", "d k"])
economy.simulate(years=50).plot("y")
```

## Simulate: one line

```python
islandia = pm.production(A=2, k=8)
mainland = pm.production(A=6, k=64, name="Mainland")

islandia.y  # 4.0
islandia.predict(k=64, y=32)
islandia.change(k=64).plot()
islandia.simulate(k=[1, 8, 27])  # many experiments at once
mainland.compare(islandia).plot()  # how large is the gap, and why?

island = pm.production(A=2, K=800, L=100)  # a whole economy
island.plot("extra")  # what does each further tool add?
island.plot("markets")  # the rent of a tool and the wage of a person
island.plot("shares")  # who earns the output?
```

Say first what you expect. The graph shows your prediction beside the answer:

```python
pm.growth(1, 3).predict(gap=2)  # how many times as rich after 60 years?
pm.saving().predict(s=0.3, y=5, after="rest")  # where does income come to rest?
pm.shocks().predict(e=3, x="down", after=1)  # only a direction: up, down, or same
```

An experiment always keeps its start in the graph:

```python
pm.saving().change(s=0.3).plot()  # people save more
pm.policy().change(a=-2).plot()  # demand falls: which rate closes the gap?
pm.shocks(m=2).change(e=3).plot()  # a price shock and a strict central bank
pm.saving(k=1).compare(pm.saving(s=0.3, name="Mainland")).plot()  # two islands

moves = pm.labor(name="The wage moves").change(demand=170)
stays = pm.labor(floor=6, name="The wage stays").change(demand=170)
moves.compare(stays).plot()  # two markets beside each other, and one slider for both
```

Real countries work in the same way:

```python
usa = pm.production(country="United States")
usa.compare("Poland", "Brazil", "India").plot()
usa.plot("world")
pm.production(country="United States", other="India").plot()  # the same comparison for two countries

pm.growth(country="South Korea", other="Ghana").plot()  # income since 1870
pm.growth(country="Japan", other="Bolivia", since=1950).plot()  # the same with another first year
pm.inflation(country="Egypt", other="Japan").plot()  # what the same goods cost since 1999
pm.accounts(country="Bolivia").plot()  # the parts of GDP
pm.accounts(country="China").plot("years")  # the parts since 1980, and a rule about C that you can test
pm.accounts(country="Germany").plot("prices")  # more goods, or higher prices?
pm.cycle(country="Japan").plot()  # good and bad years, with a trend that you can bend
pm.cycle(country="Spain", until=2007).plot()  # the trend that people could see in 2007
pm.cycle(country="Spain").plot("jobs")  # does a bad year cost the same number of jobs everywhere?
pm.cycle(output=[100, 103, 107, 104, 105, 110]).plot()  # the same with your own numbers
```

A graph of the world puts a model beside many countries. **Play** lets the average cover more years, and a list finds your country:

```python
pm.growth().plot("world")  # who became rich since 1950?
pm.accounts().plot("world", country="India")  # what does the income of a country buy at home?
pm.cycle().plot("world")  # in which years did output fall, and where?
pm.cycle().plot("gaps", country="Egypt")  # in which years was output below its trend?
pm.cycle().plot("shock", country="Peru")  # growth and the output gap, year by year
pm.money().plot("world")  # do prices follow money?
pm.loan().plot("world")  # do banks pay more where prices rise faster?
pm.currency().plot("world", country="Mexico")  # does a currency lose value when prices rise?
pm.currency(country="Japan").plot("prices")  # the prices of all output, compared with the United States
pm.trade().plot("world")  # who sells more than it buys?
pm.balance().plot("world", country="India")  # who saves more than it invests?
pm.policy().plot("world", country="Peru")  # which central banks lowered their rates in 2020?
pm.inflation(country="Chile").plot("wave")  # the wave of 2022, in one country and in the middle of all
pm.inflation(country="Canada").plot("world")  # does inflation rise in good years?
pm.shocks().plot("world", country="Chile")  # which shock does a year look like?
pm.policy(country="Chile").plot("rule")  # a real central bank beside a simple rule
pm.ideas().plot("world")  # did countries with more researchers grow faster?
```

## How to write an equation

- **Multiply** with a space or with ×: `A k`, `1/3 × Y / K`. The name `AK` is one letter, and `A K` is a product.
- **Powers** use ^ with parentheses: `k^(1/3)`. The sign ⅓ works too.
- **Greek letters** can be written in words: `pi` becomes π.
- **Names** can have several words: `potential Y = 100`.
- **Time:** `Δk` is the change of k until the next year, and `past π` is the inflation of last year.
- **Unknown letters:** `P = ?` asks the library to find P from the other lines, for example from `M V = P Y`. When two answers are possible, `x = ? near 5` says where to look. After `x = a - b (R - r)`, the line `x = 0` says what you want, and `i = ?` finds the interest rate for it.
- **Several in one row:** `A = 2, k = 8` is the same as two lines.
- **Meaning:** the words after # explain a letter.

When a line can mean two things, such as `k^1/3`, the library stops and asks. It reads a fixed grammar and never runs the text as a program.

## Graphs of Macro 102

These commands draw model graphs of the book [Intermediate Macroeconomics: An Interactive Python Approach](https://quarcs-lab.github.io/macro102-site/) (Macro 102) again, with a slider for each number. [A test](tests/test_macro102.py) compares them with the numbers of the book, at two slider positions each.

- **Figure 4.1**, more machines: `pm.production(A=1, K=8, L=64).plot(x="K", y="Y")`
- **Figure 4.2**, the rent and the wage: `pm.production(A=1, K=1, L=1).plot("markets")`
- **Figure 5.1**, the Solow diagram: `pm.saving(A=1, s=0.4, k=2.7).plot()`
- **Figure 5.2**, saving and consumption: `pm.saving(A=1, s=0.4).plot("rest")`
- **Figures 5.4 and 5.5**, more saving: `pm.saving(A=1, s=0.4).change(s=0.6).plot()`
- **Figures 5.6 and 5.7**, machines wear out faster: `pm.saving(A=1, s=0.4).change(d=0.15).plot()`
- **Figures 5.12 and 5.13**, a disaster: `pm.saving(A=1, s=0.4).change(k=4).plot()`
- **Figure 6.4**, more research: `pm.ideas(share=0.03, z=1, n=0.05, power=0.6, L=100, A=60).change(share=0.35).plot()`
- **Figure 7.5**, a wage that moves: `pm.labor(demand=100, supply=-10, c=1, h=1).change(demand=80).plot()`
- **Figure 7.6**, a wage that does not move: add `floor=55` to the numbers of Figure 7.5
- **Unemployment in Chapter 7:** `pm.jobs(s=0.01, f=0.2, u=10).plot()`
- **Figures 11.3 and 11.4**, along the curve and the whole curve: `pm.spending(R=5, r=5).change(R=6).plot()` and `.change(a=2)`
- **Figure 12.5**, demand falls and the central bank answers: `pm.policy(i=7, r=5).change(a=-2).plot()`
- **Figure 12.12**, the cost of lower inflation: `pm.inflation(start=10, x=-2, years=5).plot()`
- **Figure 13.9**, a price shock: `pm.shocks(e=2, v=1).plot()`
- **Figure 13.11**, a lower target: `pm.shocks(v=1, target=4, start=4).change(target=2).plot()`
- **Figure 13.15**, a demand shock: `pm.shocks(a=2, years=9, v=1).plot()`

## Data

`pm.data()` lists the tables, and each one loads as a pandas table, for example `pm.data("production")` or `pm.data("money")`. It also has `.table()` and `.plot()`, such as `pm.data("jobs").head(10).plot("unemployment", "self_employed")`. They come from seven databases, and all of them have the license CC BY 4.0:

- [Penn World Table 11.0](https://doi.org/10.34894/FABVLR) (Feenstra, Inklaar and Timmer 2015): output, capital, population, and exchange rates
- [Maddison Project Database 2023](https://doi.org/10.34894/INZBF2) (Bolt and van Zanden 2025): income per person since 1870. When you show it in a graph, its authors ask you to cite the original papers for each country too. Its source sheet lists them.
- [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators) of the World Bank: the parts of GDP, growth and prices, income in two kinds of prices, trade, money, inflation, interest, researchers, and jobs
- [A Cross-Country Database of Fiscal Space](https://datacatalog.worldbank.org/search/dataset/0065313/a-cross-country-database-of-fiscal-space) of the World Bank: public debt
- [Global Financial Development Database](https://datacatalog.worldbank.org/search/dataset/0038648/global-financial-development) of the World Bank: the first and the last year of 137 crises of banks
- [AMECO](https://economy-finance.ec.europa.eu/economic-research-and-databases/economic-databases/ameco-database_en), the database of the European Commission: unemployment in most rich countries, in `pm.facts.unemployment_rate()`
- [The Big Mac index](https://github.com/TheEconomist/big-mac-data) of The Economist, in `pm.facts.big_mac_index()`
- Interest rates of central banks, in `pm.data("central banks")`: [Bank for International Settlements](https://data.bis.org/topics/CBPOL), and for the United States the effective federal funds rate of the Board of Governors of the Federal Reserve System. These rates are **not a part of the library**. It reads them from the public files of Macro 102 when you ask for them, so this table needs the internet. The Bank for International Settlements has [its own terms of use](https://www.bis.org/terms_statistics.htm): name it as the source, and do not charge more because of its numbers.

The numbers of the World Development Indicators were read page by page from the site of the World Bank, in its update of December 16, 2026. So some percentages can differ from the original file by up to 0.02, and incomes by one dollar.

The [notes on the data](src/pymacro101/datasets/README.md) say what each number measures and list the changes.

## Save a graph or a table

```python
pm.save(islandia.plot(), "islandia.html")  # a web page that keeps the sliders
pm.save(islandia.plot(), "figure.pdf")  # a picture for print
pm.save(islandia.table(), "table.tex")  # a LaTeX table for print, with the package booktabs
```

A picture also needs Google Chrome and two more packages:

```bash
pip install "pymacro101[print] @ git+https://github.com/quarcs-lab/pymacro101@f24b053172c3ce775870bf95934194e3548098d5"
```

## Develop

```bash
uv sync
uv run pytest
uv run ruff check
uv sync --group browser                 # real-browser regression tests
uv run playwright install chromium
uv run pytest tests/test_browser.py
uv run python tools/build_notebook.py     # after a change to a notebook
uv run python tools/build_reference_notebooks.py   # after a change to the help of a function
uv run python tools/build_site.py && quarto render docs   # the website, in docs/_site
uv run python tools/check_site.py         # tests the website
uv run python tools/build_background.py   # after a change to the background of the website
```

### Move the notebooks to a new version

A change of the library does not reach the notebooks by itself. This is on purpose. Do these steps when a new edition of a book or a course needs a newer version:

1. Write the new version in `pyproject.toml` and in `CHANGELOG.md`, run the tests, and push. The new version is now on GitHub, but no notebook uses it yet.
2. Copy the full name of this commit, with its 40 characters: `git rev-parse HEAD`.
3. Write the version and the commit in `tools/edition.py`. Put the same commit in the install lines of `README.md`, `docs/index.qmd`, and `docs/teachers.qmd`, and the version beside them.
4. Run `tools/build_notebook.py` and `tools/build_reference_notebooks.py`. Both stop when the commit does not have this version.
5. Run the tests again, and push. One test compares all notebooks and install lines with `tools/edition.py`.
6. Open some notebooks in Google Colab, and run them from the first cell to the last.

A notebook can only use functions of the version that it loads. So move them to the new version before a lesson uses a new function. The small notebooks in `notebooks/reference` show the help of the library, so finish all steps soon after a change of this help.

To validate a future release in Colab before publishing, build a wheel with `uv build`, upload it to a temporary Colab runtime, and install that wheel before importing the library. Replace the lesson's pinned installation cell with this wheel installation for the development check. Verify the public notebook links again after publishing and repinning.

Version tags build release artifacts in GitHub Actions. PyPI publishing is a separate manual run of the **Release** workflow: choose a version tag and enable `publish_to_pypi` after configuring Trusted Publishing. A GitHub release does not require PyPI publishing.

## License

The code has the [MIT license](LICENSE). The data keep their own license.
