# Changes

## 0.26.1

This version has corrections only. No function or argument is new.

- **The same axis on every computer:** where a curve has no end, such as prices in `pm.budget().plot(x="V", y="π")` with extreme numbers, the axis depended on the processor of the computer. Now it is the same everywhere. No other graph changes.
- **Output after a crisis of banks:** in `pm.economy().plot("world")`, the gray line of the countries without a crisis now leaves out the Democratic Republic of the Congo, because the series of crises has gaps for this country. A wrong name in the code had kept it in since version 0.23.0. After ten years, the line ends at 2.42 percent, and not at 2.04. The crises and their line are the same as before.
- **Numbers are rounded only once, in the graphs:** the graphs with real data kept their numbers with two decimals, and a sentence or a label rounded them again. So `pm.spending().plot("world")` said that consumption in Thailand fell by 1.8 percent in 2009, and its table said 1.7. Now both say 1.7. The last digit of a number changes for some countries and years, most often in `pm.spending()`, `pm.saving()`, `pm.cycle()`, `pm.money()`, `pm.shocks()`, and `pm.currency()`.
- **Numbers are rounded only once, in the tables:** the tables of `pm.facts` kept four digits first and rounded a second time. So `pm.facts.sources_of_income_gaps(country="South Korea").table()` said 1.39, and its sentence said 1.38. Now both say 1.38. The last digit of a few numbers changes, and `.data` has all decimals.
- **A number exactly half way goes up everywhere:** exports of 18.85 percent are 18.9 in a sentence, at a point of a graph, and in a table. Before, the table of `pm.trade(country="Albania")` said 18.8. Below zero, −18.85 becomes −18.9. It no longer matters how the computer stores a number, so 18.65 becomes 18.7. The last digit changes in some tables and labels, also in the models: income in year 3 of `pm.learn.ideas()` with the numbers of the lesson is 4.845, and the table says 4.85.
- **Clearer sentences about growth from ideas:** growth stays steady only while the number of researchers grows. With a fixed number, income still rises, but its growth fades. This is in the lessons about ideas and about moving an economy, and on the page of `pm.facts.researchers_and_growth()`. When the steps of `pm.ideas()` cannot open, the message says that the share has to be above zero at the start and after the change.
- **Clearer sentences about the central bank:** below zero, nobody would leave coins with the bank. The 7 more coins of the lesson are coins that go around on the island, and not the amount of new loans.
- **A rough real rate:** `pm.policy(country="Brazil").plot()` says that the rate minus inflation is only a rough real rate, because it compares one month with a whole year.
- **Why the line of prices is so flat:** the lesson about inflation gives better reasons in Section 12. After a bad harvest, inflation rises while the output gap is low. The central bank often answers such a shock with a higher rate, and this lowers the gap too. Mistakes in the gap also make a line flatter.
- **Ecuador before 2000:** the Penn World Table counts these years in dollars, although the money of Ecuador was the sucre. So its price of a dollar is 1 in every year. `pm.currency().plot("world")` and `pm.currency(country="Ecuador").plot()` now say so when their years begin before 2000. The same holds for the currency functions of `pm.facts`. No number changes.

## 0.26.0

- **New:** `pm.facts`, 49 functions with real data, one for each topic, such as `pm.facts.inflation()`, `pm.facts.unemployment_rate()`, or `pm.facts.currency_crises()`. The name of a function is the name of its topic. You choose the countries, a group of countries, the years, and the form of the numbers: level, growth, change, ratio scale, index, or percent of the United States. The answer has `.plot()`, `.table()`, `.text`, `.sources()`, `.change()`, `.compare()`, `.python()`, and `.data`, and `data=` takes your own table.
- **New pages:** a page and a notebook for each of these functions, [a gallery](https://quarcs-lab.github.io/pymacro101/facts/gallery.html) with all graphs, and [Countries, years, and forms](https://quarcs-lab.github.io/pymacro101/choose-data.html), which explains the words that they share. The page of a model shows the data functions for the same topic.
- **Small graphs on a phone:** graphs with three or more small pictures have the numbers of **Look closer**, one for each picture, and not only graphs with four.
- **New data:** unemployment in 51 more countries, the employment rate, the labor share, and the Big Mac index. All of them have the license CC BY 4.0.
- **Prices of all output:** `pm.currency(country="Japan").plot("prices")` compares the prices of all output with those of the United States. Its words no longer call this the cost of living.
- **Estimates:** the changes of consumption and investment in `pm.spending(country="Spain")` are called estimates, because both use the price of all output.
- **Cumulative shortfall:** a sum of output gaps in percent has this name now, in percentage-point years. Lost output counts units. A line says when good years are taken off the sum. `pm.economy().change(e=3)` compares output with its old path, so it says "below its old path".
- The line under a graph names the bars, boxes, or small graphs where an axis has no title. When two bars have the same name, it says left bar and right bar.
- In nine lessons, the sentences that introduce the next step stand outside the closed answers.
- Eight lessons follow the newest text of the book: three tasks, four words, and the change of inflation from 2022 to 2023, which is −1.25 points in the middle of 117 countries.
- The models, their numbers, and the lines of their graphs are the same as in version 0.25.1.

## 0.25.1

- Parameter constraints now apply to constructors, typed assignments, keyword changes, sweeps, and scheduled simulation values. Invalid inputs get the same explanation through each interface.
- Exported Python starts at the model's selected equilibrium, checks solver convergence and equation residuals, and leaves stocks and outputs at the same final date as `simulate()`.
- Teaching-step buttons keep keyboard focus. Graphs provide a live **View values** table for visible series and points, with keyboard navigation through longer lists.
- Invalid numbers in graph controls produce an accessible explanation and preserve the last valid experiment. Conditional controls explain their dependency at full text contrast.
- Four-panel print exports keep both rows of the legend inside the image.
- All 20 lessons keep explanations closed in Colab, provide spaces for predictions and reasons, and end with a transfer question and instructor discussion notes.
- Added mathematical, lesson, export, and real-browser regression checks; browser checks run in CI.
- All 73 Colab notebooks pin the immutable library commit for this release.

## 0.25.0

- **New:** the button **Step by step** in the graphs of the main models, or `.plot(steps=True)`. Move one slider and press **Next**. The graph explains the change in small steps: a line shift (green), the gap at the old point, a movement along a line (orange), and the new equilibrium. A turn of a line has its own name. When a model has years, the steps go on year by year. When a movement along a line would not be true, the step is left out.
- **New:** a story in four linked graphs, `pm.saving().plot("gifts", guide=True)`: which gift lasts, boats or ideas? It asks a question first, and the student chooses an answer. Then it opens one graph after the other, and at the end it answers the choice. A strip under the title shows one number for each graph, because each result enters the next graph. Green shows what changed, and orange shows the year, as in **Step by step**. Without `guide=True`, all four graphs stand there at once. On a phone, one graph at a time gets the whole width.
- Below the four graphs, right before the sliders, one card for each graph shows its equations. Every letter has its number of the year below it, so the numbers move with the sliders and with **Play**.
- A new notebook, "Which gift lasts: boats or ideas?", is a lesson with this story. It comes after the lessons on saving and on ideas.
- **New:** every function has its own notebook, and every page of the reference has the button **Open in Colab**. The notebooks show the function alone: the question, the graph, the equations, a change, and all arguments. Now the ten commands of every model, such as `.plot()`, `.table()`, and `.compare()`, have a page and a notebook too.
- **New page:** [Graphs and tables](https://quarcs-lab.github.io/pymacro101/graphs-and-tables.html) explains every argument of `.plot()` and `.table()`, says what cannot go together, and lists all graphs. The help of each model names all its graphs.
- **Changed:** `.plot("rest", x="k", y="y")` is refused, because a graph with a name has its own axes. Before, the library left out `x` and `y` without a word. `.simulate(...).plot("k", steps=True)`, `.compare(...).plot("y")`, and a wrong letter in `.table(yeers=5)` get an answer in words.
- **Fixed:** `pm.data("jobs").table(every=10)` shows every tenth row. Before, each number after `every=` showed all rows.

### Economics corrected after a review of every model

These lines were wrong in version 0.24.0. The number of the chapter comes first.

- **Chapter 1:** `pm.growth()` with two islands shows the income of the second island in year 0, and not in year 30, when the mouse is on its line
- **Chapter 2:** `pm.accounts()` says "sells less than it buys, and the difference is 4.8 percent of GDP", and no longer "sells 4.8 percent less". A GDP below zero gets a warning. GDP counts final goods.
- **Chapter 3:** the rent of a tool falls when each person has more tools, and the words now say so also when tools and people change together. `.plot("extra")` asks about the first ten tools, because the last of 800 tools adds only 0.167. With other powers, the shares and the equations are those of the student. After a new equation, the words name it as a cause.
- **Chapter 4 and all models with years:** a change of saving or wear leaves the curve of income as it is, and works only through the next years. Before, the words said that the whole curve moves. Income "with y = A k" has no resting point.
- **Chapters 4 and 6:** in graphs of the long run, such as `pm.saving().plot(x="s", y="k*")` and `pm.jobs().plot(x="s", y="u*")`, no arrow follows the curve, because the way to the new resting point takes many years or months and is not on this curve. `pm.saving().change("y = A k^(1/2)")` says that k* and y* still come from the old equation.
- **Chapter 4 and all models with years:** `.simulate(years=6, k={3: 4})` keeps the tools that are left after the storm. Before, the old number of tools came back in the next year. In `pm.economy()`, tools can be lost only in year 0, with `.change(K=800)`.
- **Chapter 5:** `pm.ideas().plot("share")` has no slider for the growth of the population, because the picture compares islands and not years. With a share of zero, income stays, and does not fall by 100 percent. Beside a saving island, income takes another path after a change of research, but in the very long run it grows as fast as before. The axis shows fast growth in full.
- **Chapter 6:** at a lower wage, some people stop working. The number of people with a job and the wage cannot fall below zero in `.check()`. The year with the lowest unemployment is the latest of equal years.
- **Chapter 7:** In `pm.budget()`, the government takes coins out of use when taxes and new loans bring in more than it spends. An inflation below −100 percent has no answer. `pm.loan()` compares with what was agreed. The real rate of a country uses the exact rule. More money growth leaves the curve of prices as it is. `pm.budget()` says that prices fall because output grows faster than money, even when there are new coins. `pm.loan(expected=7)` asks for π = 12, and not for the 7 that everybody expects.
- **Chapter 8:** `pm.cycle().plot(x="x", y="Y")` shows output of year 1, so 690.43 and not 670.32 at a gap of −2. `x=[4, 4]` has one year in which output falls. An unemployment rate below zero gets a warning. At a rate of zero, `.plot("map")` says that the bank cannot lower it.
- **Chapters 8 to 10, and 16:** bars of three or more islands (`.compare().plot()`) keep a shock in its own year. Before, a shock of one year came back in each year.
- **Chapter 9:** `.plot("projects")` answers only for the numbers of its table: b = 2, r = 2, and R from 0 to 5
- **Chapter 10:** in `.plot("strict")`, a new normal rate moves the calm year too. `.plot("late")` adds the gaps without their signs and says when a rate goes the wrong way. The rate that people pay includes the premium. Without a shock, or with b = 0, or when people expect falling prices, the questions and the words are others, because no rate closes a gap then. `.plot("parts")` asks who buys less when the rate is too high, and says when firms would buy less than nothing.
- **Chapter 11:** a rate of −6 is told as a fall of prices. Gaps of 100 percent get a warning. The lesson on the website says 165 of 180 countries, and not 167, and 7.9, and not 7.8. The bank first lowers its rate from 4 to 3, and raises it later.
- **Chapter 12:** the trap at a rate of zero begins at an inflation of −2 percent. A price shock costs e / v of output in total. `.plot("banks")` says 6 percent and more than 60 years for a very weak bank. With m or v at zero, or with a new target, the island does not walk back to the old point, and the words say so. `.plot("rate")` looks at all ten years before it says that a rate of zero changes nothing. `pm.shocks(m=-1)` is refused, because demand and supply find no balance.
- **Chapter 13:** the debt comes closer and closer to its rest. Its future depends on the primary surplus and on (i − g) × debt. Savings and a debt of zero have their own words: the interest on savings is money that comes in, also in the picture of `.plot("budget")`.
- **Chapter 14:** with other wages or prices, `.plot("winners")` no longer says that everybody can buy the old basket when this is false. When the world price is at the limit, a trip brings no gain, and `.plot("prices")` says so.
- **Chapter 15:** `pm.currency()` has a new number, `promise`: the value at which a bank fixes its coin. A fixed coin stays at 100 when prices double, and "normal E" is the value that prices ask for, now 50. Tables and equations have one more row. `c` goes from 0 to 10. `.plot("jump")` starts at the value of the prices. `.plot("choice")` never shows an announced rate below zero. `.plot("bill")` needs a trade larger than zero. Countries whose numbers begin in 1990 are not told as if they began in 1970.
- **Chapter 15:** `pm.balance().plot("tariff")` never shows imports below zero. When families use more than their income, `.plot("uses")` says so, and no longer "save −39 units".
- **Chapter 16:** in `pm.economy(e=3)`, output of one year is 13.2 percent of a year lower in total, and not 6. `.change(s=0.3)` gives 721 in year 1, and not 736.2. `.change(K=800)` lowers output, and it comes back slowly. `.table()` shows year 1, the year of the shock, also for `pm.economy(start=5)`. `island["Y"]` gives the same number as `.table()`, so 706.58 with e = 3, and not 686. A number that you gave, such as K, stays as you gave it. Curves of one year say that they use the tools of year 0.
- `.check()` of a coin, `pm.learn.currency(...)`, answers a wrong equation. Before, it stopped with an error.

### Assumptions that the graphs now name

These points were choices of a simple model, and not errors. Most of them add one sentence.

- **Changed:** `pm.debt().plot("gift")` starts with i = 0.06 and g = 0.05, because the government could wait with the tax forever when the interest rate is not above growth. The tax after one year is 7.42 units, and not 7.28. When you write i or g, it uses your numbers, also 0.04. All other graphs of `pm.debt()` keep i = 0.04 and g = 0.05.
- **New:** `pm.policy(a=-2).plot("late")` has a slider **years of a**: the shock lasts one to four years. Help that comes late also ends late. After a shock of three years, help one year late is better than no help.
- **Changed:** in the steps of `pm.saving()`, a storm is a jump from one point to another one, without an arrow, because no year passes.
- `pm.accounts().plot("counts")` has an eleventh thing, a pension. In `pm.budget()`, G is all that the government pays, also pensions.
- A line below the graph, the line below the title, or the help says what a model leaves out: all rounds of spending in one year, the rule of `pm.policy(country=...).plot("rule")`, equal bills only with memory and a fixed v, a new interest rate for all of the debt at once, a weaker coin that makes foreign goods more expensive, a coin that becomes stronger after a tariff, builders who look only at the interest rate, and the central bank of each graph of `pm.economy()`.
- `pm.economy().plot("crisis")` says when a gap is as deep as it rarely is in real countries, and the game says that its rate has no lower limit.
- The page for teachers explains the trend of `pm.cycle(country=...)`: `bend = 2` is a Hodrick-Prescott filter with λ = 200.

### Before and after, and other changes

- **Fixed:** the button "Back to the start" brings back the picture that the graph opened with. Before, a graph that opened with a change, a shock, or a prediction lost it, so many lines became flat. The button now also stops **Play** and brings back the first scale.
- **Changed:** every graph shows before and after in the same way. A solid line is now. A dashed line is the same line before, in a lighter tone of its own color, and a dashed line has no other meaning. An open circle is the old point, an open square the old resting point, and a gray frame the old bar. A key above the graph says so as soon as something moved, and it explains only what is there. In graphs over the years, the word is "without the change", because the dashed line shows the same years.
- **Changed:** in graphs with several lines, a few words tell what each line did: it moved with the same slope, it turned, or it stayed. A dashed line that would hide behind its solid line is not drawn.
- **Changed:** other lines are dotted or solid now, and they have a name: a target, a limit, steady growth, a level that you choose, or the island beside a real country.
- **Fixed:** when the lowest wage was very high, the market for labor counted fewer than zero people with a job. Now it stops at zero.
- **Fixed:** in the graph of `.check()`, the line of the library uses the numbers of the sliders, as the words already did.
- **Fixed:** some axes cut the line of before, or the point of now, after a large change: the graphs of central banks, inflation from new coins, the debt in units, two coins, and the comparison of countries. The graph of good and bad years no longer jumps to another scale.
- `pm.save` makes a picture of four linked graphs 5.6 inches high when you write no height. All other pictures stay 3.6 inches high.
- **Changed:** people **consume** a part of their income, and they no longer "use" it. The graphs and the website say so now.
- All notebooks load version 0.25.0. The words of the older lessons fit its graphs.
- **Fixed:** words about GDP, money, loans, and good and bad years after a review of the economics. In a real country, trade is told in percent of GDP, and moved sliders are no longer told as facts of a year. A government that gets more than it spends takes coins out of use, and the graph shows them. A surprise is told as more or less than both sides agreed on. In `pm.money(country="Bolivia")`, a change of V is only a possibility in years of very fast inflation, because money is counted in December.
- **Fixed:** `pm.budget().plot(x="V", y="π")` ends at the limit of new coins, and no longer shows inflation below −100 percent. `pm.cycle().plot(x="x", y="Y")` shows output of year 1, the first year with a gap. When a slider changes only later years, the words say that the curve stays.

## 0.24.0

- **Changed:** every notebook now loads this version, always the same one, and no longer the newest. So its graphs show the same numbers next year. The README tells how to move the notebooks to a later version.
- **Changed:** all numbers from the World Development Indicators now come from one update of the World Bank, the one of December 16, 2026. Before, spending, trade, prices, money, income at two prices, and researchers came from older updates. Between 1980 and 2024, the World Bank revised the spending and trade of more than 80 countries, so a graph can show another number than before.
- Most differences are small. They are large in Guinea, Lebanon, the Central African Republic, Benin, Cyprus, Iraq, Senegal, and Uzbekistan.
- These numbers were read page by page from the site of the World Bank, in its update of December 16, 2026. So some percentages can differ from the original file by up to 0.02, and incomes by one dollar.
- New: the inflation of Venezuela from 2017 to 2024, and the researchers of the Philippines
- Gone at the source: the spending and trade of Tanzania before 2016, and the inflation of Nepal after 2016. Graphs that need every year now leave these countries out. So `pm.trade().plot("world")` has 143 countries, `pm.money().plot("world")` 90, `pm.currency().plot("world")` 128, and `pm.inflation(country="Egypt").plot()` 152 in its list. `pm.spending().plot("world")` has Oman as a new country and shows 81, and `pm.ideas().plot("world")` shows 80.

## 0.23.0

- A new notebook, "Run the whole economy", is the last lesson. Students follow one shock through the whole island, write all its lines in one model, live through a crisis of banks, steer the island for 20 years, choose a plan for the government, compare the island with 114 real crises, and do a project of their own in six parts.
- **Changed:** `pm.economy()` now shows an island that grows. It starts with an output of 700 units and 1,077 units of tools, and people and ideas add 2 percent a year, so output grows by 3 percent. New tools follow the interest rate of a loan, so a bad year leaves a small mark on the path. Before, the model had the income of one person and no growth. The letters are `Y`, `K`, and `potential Y` in place of `y`, `k`, and `potential y`. `.change(growth=1)` changes the growth of people and ideas.
- The first graph of `pm.economy()` shows output and its path at the left, and at the right how far both are from the island without your change. It has sliders for a demand shock and for a `premium`, and for the years that they last.
- `pm.economy().plot("map")` shows one year in nine boxes, `.plot("banks")` the books of the banks, and `.plot("crisis")` a crisis over five years, with a rate that stops at zero, with early or late help, and with people who trust their bank
- `pm.economy(surprises=7).plot("players")` draws the line of careful players, with a place for your own result, and `.plot("plans")` compares three plans for 20 years
- `pm.economy().plot("world", country="Thailand")` follows output after 114 crises of banks since 1980, and `pm.economy(country="South Korea", since=1998, a=-7, premium=4)` puts the island beside the output gap and the inflation of a real country
- **Changed:** the last screen of the game gives your two distances and those of the rule, and no longer adds them up. So the graph names no winner.
- `pm.data("bank crises")` is a new table from the Global Financial Development Database of the World Bank (CC BY 4.0)
- When a number hardly changes, the words above a graph now give both values, such as "hardly changes (2,282.75, not 2,283.35)"

## 0.22.0

- A new notebook, "What is a coin worth?", is a lesson about currencies. Students find out what pulls at a coin in the long run, why it can jump in one morning, what a fixed currency gives and takes, how a full box of notes can be empty soon, and what happened to the money of real countries.
- **Corrected:** with a fixed coin, one point of interest from abroad now takes away 2 percent of output in `pm.currency()`, and no longer 3. The third percent comes from a coin that becomes stronger, and a fixed coin does not move. With a flexible coin, the same news now brings 1 percent more output, because the weaker coin helps exports. Before, the model left this out.
- **Changed:** `loans=2` and `trade=1` take the place of `b=3` in `pm.currency()`. A sentence above the graph names the interest rate that would bring normal output. The words speak of coins and notes, so the coin is stronger when `E` goes up.
- `pm.currency().plot("choice")` puts the same news on an island with a flexible coin and on one with a fixed coin. `.plot("goals")` is a triangle with three goals, and `.plot("ways")` compares spending with a coin that moves and with one that stands still.
- `.plot("haircut")` shows why life is cheap where workers have few tools, `.plot("jump")` a coin that falls at once and climbs back, and `.plot("bill")` the years after a high interest rate abroad
- `.plot("box")` shows a bank that defends its coin until it has no notes, and `.plot("debt")` a debt in the money of others
- `pm.currency(country="Mexico", other="Argentina", since=1994)` shows the value of real currencies in dollars since 1970, and `.plot("prices")` shows how expensive life is, compared with the United States
- `pm.data("currency")` begins in 1970 and has a new column, `price_level`, from the Penn World Table 11.0 (CC BY 4.0)
- In the graph `pm.currency().plot("world")`, the words name the countries outside the picture, and a note says that up means weaker there
- `pm.learn.currency` takes a model with `fixed` as a switch, and draws the coin beside the line of spending
- In a model of your own, the words above a graph say when something falls below zero, and they leave out the unit of a comment such as `# notes in a box, in units`
- An output gap of 0.01 percent, from a rounded number such as `R=2.33`, reads "almost exactly its normal output"

## 0.21.0

- A new notebook, "What can a small island sell?", is a lesson about trade. Students find out why an island that is worse at everything still has something to sell, look for the winners and the losers, test a tariff, follow a loan until it is paid back, and look at saving and investment in real countries.
- **Changed:** the two goods of `pm.trade()` are fish and shoes now, and no longer apples and computers. The letters are `fish`, `shoes`, `foreign_fish`, and `foreign_shoes` in place of `a`, `c`, `A`, and `C`. A worker of Mainland makes 16 baskets of fish or 8 pairs of shoes, and the world price starts at 2, where nobody trades yet. In `pm.learn.trade`, the price of one worker is `price of shoes = fish / shoes`.
- `pm.trade(p=3).plot("limits")` shows how much each country wins at every price, and `.plot("winners")` compares the pay of people who change their job with the pay of people who stay, with a slider for a tariff
- `pm.balance()` and `pm.learn.balance` are new: saving, new tools, and the trade balance. `.plot("uses")` shows where the savings go, `.plot("tariff")` shows exports and imports when a tariff keeps goods away, and `.plot("loan")` shows what a country owes or owns abroad over ten years.
- `pm.trade(country="Kenya", other="Bolivia")` shows exports and imports since 1980, `pm.balance(country="Norway")` shows saving and investment, and `pm.balance().plot("world")` compares 144 countries
- In the graph `pm.trade().plot("world")`, the words name the countries outside the picture. When a student chooses one of them, such as Singapore, the picture becomes larger.
- `pm.data("trade")` is a new table of the World Bank (CC BY 4.0): exports, imports, investment, and saving. Norway begins in 1970.
- In a model of your own, a comment such as `# what we owe` reads well in the words above the graph

## 0.20.0

- A new notebook, "Can a government borrow forever?", is a lesson about public debt. Students find out why the same budget can have two futures, let interest run against growth, make lenders nervous, ask who pays in the end, and look at the debt of 191 countries.
- **Corrected:** when the interest rate of `pm.learn.debt` becomes an equation, such as `i = 0.02 + 0.04 debt`, the words above the graph follow the new model. Before, they still named the resting point of a fixed rate. The graph now finds a resting point and a tipping point, or says that there is none, and draws a dotted line at each one.
- `pm.debt().plot("forces")` shows interest, growth, and new loans in one year, as bars. `.plot("budget")` shows where the coins of one year come from and where they go, and `.plot("units")` shows the debt in units beside the debt as a share of output.
- `pm.debt().plot("starts")` compares governments with the same budget and different debts, and `.plot("lenders")` shows a rate that rises with the debt
- `pm.debt().plot("gift")` shows a gift of today and the tax that pays for it, one year or many years later
- `pm.debt(country="Ireland", other="Kenya")` shows the debt of real governments since 2000. `.plot("groups")` puts one country beside rich, middle-income, and poor countries, and `pm.debt().plot("world", country="Kenya")` compares debt with the interest bill of 114 governments.
- `pm.data("public debt")` and `pm.data("interest bill")` are new tables of the World Bank (CC BY 4.0)
- The library stops with a hint when somebody writes `debt=50` for 50 percent, or an equation such as `i = 2 + 4 debt`
- **Changed:** `pm.debt()` starts with a debt of 0.5 and an interest rate of 0.04. Before, it was 0.6 and 0.03. The axis shows percent, and the words say output and no longer GDP.

## 0.19.0

- A new notebook, "When a shock hits an island", is a lesson about demand shocks and price shocks. Students follow a shock from the first year to the last one, compare a patient and a strict bank, find out what trust is worth, see a bank whose rate is stuck at zero, and look at 2008 and 2009 in 120 countries.
- `pm.shocks().plot("rule")` shows the real rate that a central bank wants for each inflation, and what happens when a bank breaks the Taylor principle
- `pm.shocks(e=3).plot("rate")` shows the rate of the bank in each year. A box to tick stops it at zero.
- `pm.shocks(e=3).plot("banks")` shows the same shock with a patient and with a strict bank, and `.plot("trust")` shows the bill with memory and with trust
- `pm.shocks(a=-3, years=3).plot("loop")` draws the output gap and inflation in one picture, with one point for each year
- `pm.shocks().plot("world", country="Chile")` shows how the gap and inflation changed in each country, for each year since 2000
- `pm.policy(country="Chile").plot("rule")` shows a real central bank beside a simple rule
- The words above the graph of `pm.shocks()` say when the rule asks for a rate below zero, and when inflation never comes back to the target
- **Changed:** in `pm.shocks()`, year 0 is always calm. When the target is not the inflation of year 0, as in `pm.shocks(target=1)`, it is a new target that begins in year 1. Before, a part of the change was already in year 0. The same holds for `pm.economy()`.
- **Changed:** in the graph of `pm.shocks()`, the names of the lines and of the year stand beside the lines and inside the picture
- `pm.table()` takes one dictionary for each column, such as `pm.table({"gap": {1: -2, 2: 0.7}, "inflation": {1: 1, 2: 1.3}})`

## 0.18.0

- A new notebook, "When prices speed up", is a lesson about inflation. Students find out why one good year leaves a mark on prices, compare people who remember with people who trust their bank, bring inflation down in three ways, and look at the wave of 2022 in 117 countries.
- `pm.inflation().plot("firms")` shows two kinds of firms and their average. `.plot("trust")` shows the same shock with memory and with trust, and `.plot("busy")` shows what a good year every year does to prices.
- `pm.inflation(start=6).plot("rate")` splits the rate of a strict bank into the real rate and expected inflation, and `.plot("plans")` compares a fast plan, a slow plan, and a slump
- `pm.inflation(x=-2).plot("lines")` shows the line of prices of each year: first the island moves along it, and one year later the whole line moves
- `pm.inflation(start=6, x=[-2, -4, -2])` and `pm.inflation(e=[2, 2])` give each year its own number
- `pm.inflation(country="Chile").plot("wave")` shows inflation in a real country beside the country in the middle, and `.plot("world")` compares the output gap with the change of inflation in 48 countries
- **Changed:** the graph of `pm.inflation()` first asks about a busy year, and no longer about fuel. Its two parts have the same labels for the years.
- **Changed:** `pm.inflation(x=-2).plot("curve")` speaks of a line, and no longer of a curve
- In `pm.learn.inflation`, the line `years of x = 1` can stay away. Before, the graph stopped with an error after a change of x.
- `.change("expected π = 2", x=2)` tells what x = 2 changes, also when the new line turns an equation into a number. The graph then says what people expect.
- `.check()` accepts an equation with a letter of your own, such as expected π = past π, when it is right for all numbers
- `i = ?` has a graph in your own model without any more words

## 0.17.1

- The rates of real central banks load more safely. When the first server is busy, the library asks a second one, waits a few seconds, and tries again.

## 0.17.0

- A new notebook, "Run the central bank", is a lesson about the rate that closes a gap, expected inflation, late help, and the limit at zero. Students play the central bank, let the computer find their rate, and look at 39 real central banks.
- **Changed:** `pm.policy` writes R = i − expected π, because a loan depends on the inflation that people expect. The slider and the table say "expected inflation". `inflation=3`, `change("π = 3")`, and a model that you typed with π still work.
- **Changed:** when a shock and a new interest rate stand in one graph, the first arrow is always the shock, and the second one is the answer along the new line. Before, it was the other way round. The last point is the same.
- **Changed:** `pm.spending()` and `pm.policy()` speak of the line of spending, and no longer of a curve
- `pm.policy(i=9, inflation=7).plot("strict")` splits a rate into the real rate and expected inflation. `pm.policy(i=[4, 3, 5, 9], inflation=[2, 2, 2, 7])` does this for several rates.
- `pm.policy(a=-2, i=3).plot("parts")` shows what families and firms buy when the bank waits and when it acts
- `pm.policy(a=-2).plot("late")` shows a shock of one year and help that arrives later
- `pm.policy(a=-10).plot("room")` shows how large a shock the bank can undo before its rate is at zero
- `pm.policy(country="Brazil", other="Japan")` shows real central banks since 2000, with inflation and a rough real rate, and `pm.policy().plot("world")` shows 39 of them in 2020
- `pm.data("central banks")` has these rates as a table. They come from the internet, and they are not a part of the library, because the Bank for International Settlements has its own terms of use.
- `i = ?` finds an interest rate in `pm.learn.policy`, also when the line `x = 0` stands after the equation of x
- The graph says "You closed the gap" also when it starts with a gap, and it asks for the rate as long as nobody has moved it

## 0.16.0

- A new notebook, "Interest rates and spending", is a lesson about loans, the rounds of spending, and fear. Students choose projects, find out who buys less, and learn why three points can fool a visitor.
- **Changed:** the letters a and b of `pm.spending` count the whole effect, with all rounds, as in every other model. The first change of spending has its own name, so write `pm.spending(first=-1, share=0.5)` and not `pm.spending(a=-1, share=0.5)`. The old line stops with a sentence that says so.
- The graph of the rounds of spending shows each round on top of the rounds before it, and a dashed line for all of them together. `pm.learn.spending` reads the same model as equations.
- `pm.spending().plot("projects")` puts 22 projects in a row, with the price of a loan
- `pm.spending().plot("parts")` shows how much families, firms, the government, and other countries buy, and which part of the change comes first
- `pm.spending().plot("saving")` shows what firms want and what saving leaves for new tools
- `pm.spending(R=[2, 3, 1], a=[0, 0, -4])` gives each year its own interest rate and shock, and shows what a person sees who has only the data
- `pm.spending(country="Spain")` shows investment and consumption since 1981, `.plot("world")` shows both in 80 countries, and `.plot("rates")` compares investment in years with low and high real interest rates in 11 countries
- In your own model, the slider of a letter such as `share` stays between 0 and 1. When the model has no answer at 1, it stops at 0.95.
- **Changed:** `pm.cycle` calls u* the "natural rate of unemployment". Before, it was the "unemployment rate at rest".
- In the graph of `pm.spending()`, the name "spending" stands beside its line, and no longer on it

## 0.15.0

- A new notebook, "Good years and bad years", is a lesson about output, its trend, and jobs. Students see bad years in which output grows, build a slump, and test how certain a trend is.
- **Changed:** `pm.cycle()` starts with one bad year in which output still grows: x = −2 for one year, a trend that grows by 3 percent, and output of 684 units in year 0. Before, it was x = −4 for three years, 2 percent, and 100 units. For the old island, write `pm.cycle(x=-4, years=3, g=2, start=100)`.
- **Changed:** the sentence above this graph compares output with its trend. A bad year is a year that is clearly below the trend, also when output grows. The word "recession" is gone.
- The graph of `pm.cycle()` shows a few years around the bad time, from closer, with the numbers of year 1. Its table shows the years, too.
- `pm.cycle(x=[-2, -4, -2])` gives each year its own gap and its own slider, and the sentence says what the slump costs. In your own words, it is `x1 = -2, x2 = -4, x3 = -2` in `pm.learn.cycle`.
- `pm.cycle(country="Spain", until=2007)` shows the trend that people could see in 2007. A new slider moves the last year of the data.
- `pm.cycle(country="Spain").plot("jobs")` tests the law of Okun in five countries
- `pm.cycle().plot("gaps", country="Egypt")` counts bad years against the trend in 127 countries. A tick changes between this and falling output.
- `pm.cycle().plot("shock", country="Peru")` shows growth and the output gap of 127 countries, year by year
- `pm.cycle().plot("map")` is a map with sliders, from the interest rate to jobs and prices
- `pm.learn.cycle` draws a model without time as a curve. Before, a change could end with an error of the computer.
- The graph of your own model without a name has a short title: "Output gap", and not "Output gap in My model"
- A year in a slider is written as 2007, and not as 2,007

## 0.14.1

- `pm.accounts(country="Tajikistan")` opens. Its only complete year is 2024, and before it showed an error of the computer.
- `pm.accounts(country="Djibouti")` opens with 2019, the newest year until 2023 in which no part is below zero, and the sentence above the graph says so
- When a table has no numbers for a real country, the message says this. Before, it could suggest another country, such as Niger for Nigeria.
- A new test opens every country in every graph of real countries

## 0.14.0

- A new notebook, "What does a whole country make?", is a lesson about GDP, prices, and a first model that students write themselves
- **Changed:** `pm.accounts()` starts with an island that makes 400 units: C = 240, I = 80, G = 72, exports = 80, and imports = 72. Before, it was 100. For the old island, write `pm.accounts(C=60, I=20, G=18, exports=20, imports=18)`.
- `pm.accounts().plot("counts")` is a game: ten things happen on the island, and you decide which ones belong to GDP
- `pm.accounts(country="China").plot("years")` shows the parts of GDP since 1980. A slider tests the rule that people always buy the same share.
- `pm.accounts(country="Germany").plot("prices")` divides the growth of GDP in money into more goods and higher prices, for 19 countries since 2014
- `pm.accounts().plot("world", country="India")` compares income at the exchange rate with income at common prices, for 191 countries since 2000
- Two new tables: `pm.data("growth")` and `pm.data("dollars")`
- When the newest complete year of a country is not 2023, the sentence above the graph of `pm.accounts(country=...)` says so
- The sentence above the graph of `pm.accounts()` uses your own numbers
- In a model that you type, the sentence after a change gives the result with its numbers: "With G = 96 instead of 72, new tools fall from 80 to 56."
- Sliders for whole numbers have finer steps, so G can go from 72 to 96. Every place where a slider could stand before is still there.
- The label of the old point no longer covers the curve, and a straight curve of your own model is called a line
- Words for many things get the right verb: "new tools fall", and not "new tools falls"

## 0.13.0

- A new notebook, "Start here: four big questions", is the first lesson for students who have never used Python
- `pm.growth(1, 3, names=["Islandia", "Mainland"])` gives the islands names in the graph, the sliders, and the tables
- `pm.growth(country="Japan", other="Bolivia", since=1950)` begins the graph of real countries in a year that you choose
- `pm.cycle().plot("world", country="Bolivia")`: in how many countries did output fall, year by year since 1971? The bad years of one country are blue, and a slider changes what counts as a bad year.
- `pm.inflation(country="Egypt", other="Japan").plot()` and `pm.data("prices")`: what goods for 100 coins of 1999 cost later, in 153 countries. A slider looks for the steady inflation between the first and the last price.
- When two islands have the same income, the sentence of `pm.growth()` says so, and both names can be read. Before, it said "1 times the income", and one name covered the other.
- The opening sentence of `pm.growth()` always asks a question
- A prediction that is much too high stays inside the graph of `pm.growth().predict()`. Before, it was above the picture.
- In a table over the years, the name of a column no longer ends with "in year 0"
- A mistyped command gets a short answer: "This model has no 'plott'. Did you mean 'plot'?"

## 0.12.1

- In the graph of `.compare()` for several countries, all labels have two decimals, such as 1.40 beside 1.33
- In a LaTeX table, the meanings below the letters begin at the same height
- The lessons about saving, ideas, and jobs show the first years with `.table()`, and the comments of the typed equations fit as names of the columns

## 0.12.0

**Tables**

- Every model and every result has `.table()` beside `.plot()`. The tables have a new look, drawn by the package Great Tables: the meaning stands below each letter, numbers below each other have the same decimals, and rows that changed are blue.
- `islandia.table(years=5)` and `islandia.table(k=[1, 8, 27])` are short forms of `simulate`. `.table("y", every=10)` shows only some letters and years.
- A long table shows about ten of its years and says so. `every=1` shows all of them.
- `pm.save(result, "table.tex")` writes a table for a printed book
- `pm.table({"Japan": 2.6, "Niger": 0.4})` makes a table of your own numbers
- **Changed:** the numbers for pandas are now in `.data`. Before, they were in `.table`, so write `.data["y"]` in the place of `.table["y"]`.

**Graphs**

- `.compare()` has a graph for every model. Two markets for labor stand beside each other, and one slider moves both.
- `pm.data("jobs").head(10).plot("unemployment", "self_employed")` draws any table of real data, as bars or as lines over the years
- `pm.production(country="United States", other="India").plot()` compares two countries, as the other models already do
- `pm.saving().plot("world")` begins in 1960 and has 149 countries. Before, it began in 1950 and had 142.
- `pm.jobs().simulate(months=6).plot()` draws the unemployment rate. Before, it drew its change.

**Words and messages**

- One description for each letter in all models, notebooks, and tables: depreciation rate, change in tools, share of researchers, consumption at rest
- In `pm.ideas()`, the power of ideas is the letter γ, and `gamma=0.5` sets it. The name `power` still works.
- `.steps()` keeps the order of your lines, and it writes negative numbers with a real minus sign
- Türkiye has the name that the country uses. `"Turkey"` still finds it.
- Clearer messages for a wrong number of years, for a comparison of two different models, and for a letter without a line

**Notebooks**

- The five lessons about growth, jobs, and money have the same instructions, the same last parts, and the same words as each other. Graphs come first, and tables follow when the numbers matter.

## 0.11.0

- `pm.loan()` shows a loan in coins and in goods, and the real interest rate for every inflation. The sliders are what both sides want, what they expect, and what comes. `pm.learn.loan` reads `i = R + π` and draws the same graph.
- `pm.budget()` shows a government that pays with new coins: `G = T + ΔB + ΔM`. Inflation rises faster and faster until a limit. `pm.learn.budget` reads the equation.
- `pm.money(country="Bolivia", other="Brazil").plot()`: money and prices in real countries since 1980. The sentence compares each year with the model and says when V changed.
- `pm.loan(country="Turkey").plot()`, `pm.loan().plot("world")`, and `pm.data("interest")`: interest on savings and inflation in twelve countries
- `pm.data("money")` has the growth of money in Bolivia since 1980
- `pm.money()` begins with a calm year: money grows by 5 percent, there are 342 coins and 684 units of output, and one unit costs 2 coins. Before, it began with 10 percent, 100 coins, and 200 units. A command that names its numbers gives the same results as before.
- The slider for the growth of money goes from -10 to 80 percent. Before, it stopped at 25.
- When prices fall, the sentence of `pm.money()` now says so in words
- A new notebook, "Who makes prices rise?", is a lesson about these models

## 0.10.1

- In the graph of `pm.labor()`, the label of the wage stands between the two lines. Before, it touched the line of demand.
- The notebook about jobs says more carefully what studies of the lowest wage find

## 0.10.0

- `pm.learn.labor` reads a market for work that a student types: `w = ?` and two lines for L. It draws the same graph as `pm.labor()`, and `.change("L = 230 - 20 w")` replaces the line that goes in the same direction.
- `pm.jobs().plot("diagram")` draws jobs lost and jobs found for every unemployment rate, with the resting point and a **Play** button
- `pm.jobs(country="Spain", other="Japan").plot()` and `pm.data("unemployment")`: unemployment in five real countries since 1991
- `pm.jobs().plot("world")` and `pm.data("jobs")`: unemployment, work for oneself, and income in 144 countries
- A model that counts months also takes months: `pm.jobs().simulate(months=6)` and `.python(months=36)`. The word `years` still works.
- The graph of `pm.labor()` keeps its scale when a slider moves, so two pictures of the same market can be compared. The line of the lowest wage no longer crosses the label of the wage.
- A new notebook, "Why is somebody always looking for a job?", is a lesson about both models

## 0.9.1

- The path of income in `pm.saving()` and `pm.ideas()` has room for twice the first income. The axis now often stays when a slider moves, so the graph before the move and the graph after it can be compared at a glance.
- On a phone, the graph stays in its place when the sentence above it becomes longer
- The notebooks say more carefully why growth from ideas goes on: everybody can use every idea, and the number of researchers grows. That ideas do not wear out is not the reason.
- The notebook about ideas uses the short commands `pm.ideas().plot()` and `pm.ideas().compare(pm.saving(k=1)).plot()`
- One spelling, "forever", in the graphs and the notebooks

## 0.9.0

- `pm.ideas().plot("share")` shows income this year and in the long run for every share of researchers. The number of the best share appears after the first move, so that students can look for it.
- `pm.ideas().plot("world")` and `pm.data("researchers")`: researchers, income, and growth in 79 real countries
- `pm.ideas()` begins with 100 people and 125 ideas, z = 0.5, and n = 0.02. Growth is then steady from the first year. Before, it began with 1,000 people and 1,000 ideas. A command that names its numbers gives the same results as before.
- The slider for z goes up to 2
- `pm.learn.ideas` also reads two lines for the path of steady growth: `A* = z × share × L / n` and `y* = (A*)^(1/3) (1 - share)`
- A new notebook, "Can growth go on for ever?", is a lesson about the model of ideas
- Repaired: when fewer people do research, the text now says that income is higher first and lower later. Before, it had the order wrong.
- Repaired: a graph with several curves, such as `y=["cost", "copy"]`, no longer becomes flat when one curve has no end near zero
- The notebook "Why are some countries richer than others?" begins with a new question: more tools, or more people?
- A new notebook, "Can a poor island catch up?", is a lesson about the model of saving
- Tests keep the commands that stand in print, and their results

## 0.8.0

- A game: `pm.economy(surprises=7).plot("game")` brings 20 years of news, and you choose the interest rate each year beside a simple rule. `.simulate(R=[2, 2, 4])` plays it in Python, and `pm.learn.economy(..., surprises=7)` plays it with your own equations.
- `pm.ideas().compare(pm.saving(k=1))` shows growth that goes on beside growth that fades
- `pm.learn.trade` reads the price of a computer in words: `price of a computer = apples per worker / computers per worker`
- Every graph of the world says how many countries it shows
- `pm.learn.model(...).plot()` finds a first graph by itself

## 0.7.0

- Income of 166 countries since 1870, from the Maddison Project Database 2023: `pm.data("income")`
- `pm.growth(country="South Korea", other="Ghana")`: find the steady growth that brings a country to its income of today
- `pm.growth().plot("world")`: who became rich since 1950, and who stayed poor?
- `pm.saving().plot("world")`: do poor countries catch up?
- The notebook with real countries has three new questions. It also says more carefully how weak the link between money and prices is in a single year.

## 0.6.0

- Real countries for five more models: `pm.accounts(country="Bolivia")`, `pm.cycle(country="Japan")`, and `.plot("world")` for `money`, `trade`, and `currency`
- `pm.cycle(output=...)` finds the good and bad years in your own numbers
- Five new tables in `pm.data()`, from the Penn World Table and the World Development Indicators
- A fourth notebook that puts the models beside the data
- A change without its own slider now gets a slider and a finding, such as `pm.money().change(M=200)`: twice the money, twice the prices
- `simulate(years=10)` always shows the main results, also when they stand still
- Messages name the word that you can type, such as `foreign` for foreign i
- A model with only some of its usual lines, such as `M V = P Y`, now has a graph too

## 0.5.0

- Six new models in both forms: `accounts`, `money`, `cycle`, `trade`, `currency`, and `economy`
- A box to tick for a choice of yes or no, such as a fixed currency
- A third notebook, built around predictions, with the six new models
- A changed economy says what the change means: "Islandia produces 2 percent less than normal"
- `check` also works for a letter that the library has to find, such as `P = ?`
- `predict(year=20)` gets the hint to write `after=20`

## 0.4.0

A revision with one question: can a student find the main idea of each graph in a minute?

- `predict` works with time, `after=20` or `after="rest"`, and with the words "up", "down", and "same"
- Every graph opens with a question or a finding, and each sentence says what a change means for the island
- `check` compares two equations over many numbers and not at one point
- The interest rate of the central bank stops at zero, and `pm.policy(premium=2)` adds a risk premium
- `pm.saving().plot("rest")` shows the income that people can consume for every saving rate
- `pm.labor()` shows the lowest wage as a line, and the people who find no job
- `pm.growth()`: the slider for the first income of the second island works now
- A slider that waits for a shock is pale, and the graph says what to move first
- Names in the graphs no longer cover each other, and the equations fit on a phone
- The notebooks ask for more predictions

## 0.3.0

- Ten new models: `growth`, `saving`, `ideas`, `jobs`, `labor`, `debt`, `spending`, `policy`, `inflation`, and `shocks`
- Eight of them also in the learning form, such as `pm.learn.saving`
- A Play button that lets the years pass, with the diagram and the path side by side
- A switch for a ratio scale
- `compare` draws the paths of two economies in one graph
- A saving rate of 20 gets a message that asks for 0.2
- The Python program of `python()` also puts a shock into the right years
- A second notebook with ten economies, and the commands for graphs of Macro 102

## 0.2.0

- Every graph has a slider for each number of the model. Several sliders move together, and the start stays visible.
- The browser calculates the model, so a graph also works in a saved web page: `pm.save(graph, "page.html")`
- `predict` shows your guess beside the answer
- `change` shows the start and now, with a sentence in plain words
- `check` separates a new idea from a mistake, and draws both equations
- `plot(slider=...)` is gone, because every graph has its sliders. `plot(sliders=["A"])` shows only some of them.
- A new notebook, built around eight questions
- `A = 2, k = 8` in one row, and the signs ½, ⅓, and ⅔

## 0.1.0

- The production model in two forms: `pm.learn.production` and `pm.production`
- `pm.learn.model` for a model of your own
- Equations in normal mathematics, shown as in a book and turned into Python
- Interactive graphs, with sliders
- Income and capital of 148 countries from the Penn World Table 11.0
