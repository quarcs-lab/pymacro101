from facts_pages.shape import Page

from facts_pages.growth import FIVE, TOGETHER, YEARS

PAGES = {
    "government_debt_ratio": Page(
        "Government debt",
        "How much do governments owe?",
        "When a government spends more than it takes in, it borrows. All its loans together are the **public debt**. A large country can carry more debt than a small one, so we divide it by the output of one year. A number of 100 percent means: the debt is as large as everything that the country makes in a year.",
        [
            ("Rich and poor countries", 'With `by="income"`, each line is the country in the middle of its group. In the years around 2005, many poor countries did not have to pay all their loans back. **Predict:** which line falls the most?', 'government_debt_ratio(by="income").plot()'),
            ("One country in a group", "**Predict:** how many countries of the OECD owe more than Japan?", 'government_debt_ratio("OECD", country="Japan", year=2024).plot()'),
            ("The change in one year", '`form="change"` is in percentage points. **Predict:** in which years did debt jump up?', 'government_debt_ratio(["United States", "Japan"], form="change", since=2000).plot()'),
        ],
        ("**This is gross debt.** Nothing is taken away for what the government owns, such as land, gold, and its own savings.", "**No number is the limit.** Some governments got into trouble with 50 percent, and others borrow easily with 200 percent.", "**The ratio can rise although nobody borrows more,** because output falls."),
        "A government owes 60 percent of output. What else do you want to know before you lend it money?",
        {"year": YEARS, "debt": [53, 59, 78, 81, 80, 84]},
        "The number is in percent of the output of one year.",
        model="debt",
    ),
    "debt_and_interest_payments": Page(
        "Debt and interest",
        "Who pays the most for the public debt?",
        "Two governments can owe the same and pay very different interest. Lenders ask for more when they are afraid that they will not get their money back. The graph compares the debt with the interest. The interest is in percent of what the government takes in, so it shows how much is gone before the first teacher gets her wage.",
        [
            ("Find a country", "**Predict:** how much of its money did the government of Ghana pay as interest?", 'debt_and_interest_payments(country="Ghana").plot()'),
            ("One region", "**Predict:** do countries of this region pay more than the average?", 'debt_and_interest_payments("Sub-Saharan Africa").plot()'),
            ("Rich countries", "**Predict:** is the line flatter here?", 'debt_and_interest_payments("OECD", country="Greece").plot()'),
        ],
        (TOGETHER, "**The two numbers do not count the same government.** The interest is the one of the central government. The debt often includes regions and towns.", "**The graph is about 2022.** Interest rates rose after that, and old loans become more expensive only when they are renewed."),
        "Find two countries with the same debt and very different interest. Whom do lenders trust more?",
        {"country": FIVE, "year": [2022] * 5, "debt": [35, 48, 62, 88, 120], "interest": [4.0, 19.5, 9.0, 23.0, 7.5]},
        "Debt is in percent of output, and interest in percent of what the government takes in.",
        model="debt",
    ),
}
