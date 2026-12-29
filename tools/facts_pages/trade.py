from facts_pages.shape import Page

from facts_pages.growth import YEARS

BALANCE = "**A trade deficit is not a loss.** The country gets more goods than it gives, and it pays for them later. Whether this is good depends on what it does with them."

PAGES = {
    "exports_and_imports": Page(
        "Exports and imports",
        "How much do countries sell to each other?",
        "**Exports** are what a country sells to others, and **imports** are what it buys from them. The numbers are in percent of output. Small countries usually trade a larger part of their output, because they cannot make everything alone.",
        [
            ("Six countries over the years", "Each country gets its own small graph. **Predict:** in which of them did trade grow the most?", 'exports_and_imports(["Viet Nam", "Germany", "Kenya", "Bolivia", "Japan", "United States"], since=1980).plot()'),
            ("One region", "`measure=` chooses one of the two.", 'exports_and_imports("Latin America and Caribbean", measure="exports", country="Bolivia", year=2023).plot()'),
            ("The regions of the world", "**Predict:** which region trades the most?", 'exports_and_imports("all", measure="exports", by="region", since=1990).plot()'),
        ],
        ("**Exports can be above 100 percent of output.** A country can buy parts, put them together, and sell the whole thing. The whole price counts as an export, and only the work in the country counts as output.", "**Services count too,** such as tourism and software."),
        "Compare your country with a neighbor that is much larger or much smaller. Does the idea about small countries fit?",
        {"year": YEARS, "exports": [27, 25, 20, 27, 32, 26], "imports": [32, 31, 25, 29, 34, 31]},
        "Both numbers are in percent of output.",
        model="trade",
    ),
    "trade_balance": Page(
        "The trade balance",
        "Who sells more to the world than it buys?",
        "The **trade balance** is exports minus imports. Above zero, a country sells more than it buys: it has a trade surplus. Below zero, it has a trade deficit. All surpluses and deficits of the world together are zero, because every export is the import of somebody.",
        [
            ("Two neighbors over the years", "**Predict:** in which years did Bolivia have a surplus?", 'trade_balance(["Bolivia", "Chile"], since=1980).plot()'),
            ("A group of countries", "**Predict:** do rich countries usually have a surplus?", 'trade_balance("OECD", country="Japan", year=2023).plot()'),
            ("The average of five years", "Years in round brackets give an average, so one unusual year matters less.", 'trade_balance("Latin America and Caribbean", country="Bolivia", year=(2019, 2023)).plot()'),
        ],
        (BALANCE, "**The number is in percent of the output of the country itself.** A small deficit of the United States is more dollars than a large one of Nepal."),
        "Does your country have a surplus or a deficit? Who lends to whom, then?",
        {"year": YEARS, "balance": [-5, -6, -5, -2, -2, -5]},
        "The number is exports minus imports, in percent of output.",
        model="balance",
    ),
    "saving_and_investment": Page(
        "Saving and investment",
        "Where do the savings of a country go?",
        "A country can use its savings for new machines at home, or lend them to other countries. So saving minus investment is what it lends, and this is the same number as the trade balance. Norway found oil around 1970. First it borrowed to build, and later it saved much more than it needed at home.",
        [
            ("Two large economies", "**Predict:** which of the two saves more than it invests?", 'saving_and_investment(["China", "United States"], since=1990).plot()'),
            ("One year, seven countries", "**Predict:** in how many of these countries is saving above investment?", 'saving_and_investment("G7", year=2023).plot()'),
            ("Only saving", "`measure=` chooses one of the two.", 'saving_and_investment(["Norway", "Bolivia", "Japan"], measure="saving", since=1980).plot()'),
        ],
        ("**Saving is calculated here,** as investment plus exports minus imports. It includes the savings of families, of firms, and of the government.", BALANCE),
        "Imagine that your country finds oil tomorrow. Draw the two lines for the next thirty years.",
        {"year": YEARS, "saving": [15, 13, 10, 15, 16, 13], "investment": [20, 19, 15, 17, 18, 18]},
        "Both numbers are in percent of output.",
        model="balance",
    ),
}
