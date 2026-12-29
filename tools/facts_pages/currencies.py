from facts_pages.growth import YEARS
from facts_pages.shape import Page

OFFICIAL = "**This is the official exchange rate.** When a government fixes a rate that is not realistic, people pay another one in the street."
PROOF = "**The graph does not prove that banks were the cause.** A country can have a crisis of banks because its economy was already falling."

PAGES = {
    "currency_value": Page(
        "The value of a currency",
        "Which currencies become stronger, and which ones lose their value?",
        "A currency is worth as many dollars as people pay for it. In this graph, all currencies begin at 100. A line that goes **up** means a stronger currency: it buys more dollars than at the start. A line that goes down means that it lost value.",
        [
            ("Two countries", "In 1990, Bolivia had a young currency. **Predict:** did it lose value after that?", 'currency_value(["Japan", "Bolivia"], since=1990).plot()'),
            ("The price of a dollar", 'Newspapers often write how many shillings a dollar costs. This line goes the other way: up means **weaker**.', 'currency_value("Kenya", measure="price of a dollar", form="level").plot()'),
            ("A currency that falls for many years", "On a ratio scale, a straight line is a constant loss in percent.", 'currency_value(["Türkiye", "Ghana"], form="log", since=1990).plot()'),
        ],
        (OFFICIAL, "**A strong currency is not always good news.** People can buy more abroad, but the goods of the country become expensive for others.", "**The number of one dollar means nothing by itself.** One yen is worth less than one cent, and Japan is a rich country. Only the change matters."),
        "Your savings are in the money of your country, and your loan is in dollars. What happens to you when the line falls?",
        {"year": YEARS, "value": [0.36, 0.33, 0.29, 0.26, 0.24, 0.22]},
        "The value is in dollars for one unit of the currency.",
        model="currency",
    ),
    "currency_crises": Page(
        "Currency crises",
        "What happens when a currency falls in a few months?",
        "Sometimes a currency loses half of its value in one year. Then everything from abroad costs twice as much, and a debt in dollars becomes twice as heavy. The graph puts three famous crises on top of each other: the last year before the fall is 100 for all of them.",
        [
            ("The largest fall of a country", "The library looks for the largest fall in the years that you choose.", 'currency_crises(["Türkiye", "Ghana"], since=2000).plot()'),
            ("How many countries at once?", "For a group, the graph counts the currencies that lost at least 25 percent in a year. **Predict:** in which decade were such crises the most common?", 'currency_crises("all", since=1980).plot()'),
            ("Smaller falls", "`fall=` says how much a currency has to lose.", 'currency_crises("Latin America and Caribbean", fall=10).plot()'),
        ],
        (OFFICIAL, "**The numbers are averages of a year.** The worst day was often worse than the graph shows.", "**A currency can be weak for a good reason.** It can also bring more exports."),
        "A government promises that one coin will always be one dollar. Name two things that could break this promise.",
        {"year": [2016, 2017, 2018, 2019, 2020, 2021, 2022], "value": [0.50, 0.49, 0.48, 0.31, 0.25, 0.26, 0.24]},
        "The value is in dollars for one unit of the currency.",
        model="currency",
    ),
    "inflation_and_currency_value": Page(
        "Inflation and the value of a currency",
        "Why does the money of some countries lose value again and again?",
        "When prices rise faster in a country than in the United States, its goods become too expensive for people with dollars. In the long run, its currency has to lose value, and just about as fast as its prices rise. Each point is the average of thirty years. On the dashed line, both numbers are equal.",
        [
            ("Find a country", "**Predict:** did the currency of Bolivia lose more or less value than its prices explain?", 'inflation_and_currency_value(country="Bolivia", since=2000).plot()'),
            ("Only one year", "**Predict:** do the points still lie close to the line?", 'inflation_and_currency_value(year=2015).plot()'),
            ("One region", "**Predict:** which country of the region is the farthest away from the others?", 'inflation_and_currency_value("Latin America and Caribbean").plot()'),
        ],
        (OFFICIAL, "**In one year, almost everything can happen.** The rule is about many years.", "**Both numbers can also have the same cause:** a central bank that makes too much money."),
        "Inflation is 10 percent in your country and 2 percent in the United States. About how much value will your currency lose in ten years?",
        model="currency",
    ),
    "real_exchange_rate": Page(
        "The real exchange rate",
        "How high are the prices of a country, compared with the United States?",
        "The **real exchange rate** compares prices in dollars. Take everything that a country makes, its **output**. If it costs 100 dollars in the United States, how many dollars does the same output cost in Japan? In 1995, it was almost twice as much. In 2023, it was much less than 100. The number changes when prices at home rise, and also when the exchange rate moves.",
        [
            ("Two countries", "**Predict:** in which of the two are the prices of all output lower than in the United States?", 'real_exchange_rate(["Bolivia", "Switzerland"], since=1990).plot()'),
            ("One year, a group", "**Predict:** in how many members of the OECD are prices higher than in the United States?", 'real_exchange_rate("OECD", country="Japan", year=2023).plot()'),
            ("The regions of the world", "**Predict:** in which region are the prices of all output the lowest?", 'real_exchange_rate("all", by="region", since=1980).plot()'),
        ],
        ("**This is not the cost of living.** Output also holds machines, buildings, and schools, and families buy goods from abroad too. A visitor needs the prices in the shops.", "**Prices are lower in most poor countries,** because work costs less there. So a low number does not mean that a currency is too weak.", "**It is not easy to find the same goods everywhere.** Prices are compared for large lists of goods."),
        "The prices of Japan in dollars fell a lot after 2012. Which firms in Japan are happy about it, and which ones are not?",
        {"year": YEARS, "level": [38, 38, 37, 36, 35, 35]},
        "The number is the price of all output in dollars, when it is 100 in the United States.",
        model="currency",
    ),
    "output_after_bank_crises": Page(
        "Output after crises of banks",
        "Does an economy come back after a crisis of banks?",
        "When banks fail, firms get no loans, and people lose their savings and their jobs. The graph follows output for ten years after 114 crises. The line at zero is the **old path**: where output would be if it had grown as in the ten years before. The gray area holds the middle half of all crises.",
        [
            ("One country", "Sweden had two crises. **Predict:** which one left the larger scar?", 'output_after_bank_crises(country="Sweden").plot()'),
            ("Poor countries", "**Predict:** is the fall larger or smaller than in the whole world?", 'output_after_bank_crises("low income").plot()'),
            ("Only the crises since 2000", "**Predict:** did countries learn to come back faster?", 'output_after_bank_crises(since=2000).plot()'),
        ],
        (PROOF, "**The old path is not a promise.** Often the years before a crisis were too good, because banks gave too many loans.", "**The countries are very different.** The line is the country in the middle, and one half of them did worse. After ten years, output is above the old path in almost half of the crises."),
        "A bank in your country is about to fail. Should the government save it? Which cost of each answer do you see in this graph?",
        model="economy",
    ),
}
