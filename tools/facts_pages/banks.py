from facts_pages.growth import YEARS
from facts_pages.shape import Page

READ = "**These numbers are not a part of the library.** Their owner, the Bank for International Settlements, has its own terms. So the library reads them from the internet when you run the cell."

PAGES = {
    "central_bank_rate": Page(
        "The rate of the central bank",
        "Which interest rates do central banks choose?",
        "A **central bank** chooses one interest rate, and all other interest rates follow it. It raises the rate when prices rise too fast. It lowers the rate when output is weak. The graph shows its decisions month by month.",
        [
            ("Two countries", "**Predict:** when did the two central banks begin to raise their rates after the pandemic?", 'central_bank_rate(["Mexico", "Peru"], since=2015).plot()'),
            ("One year, all central banks", "**Predict:** is the rate of Japan at the lower end?", 'central_bank_rate("all", country="Japan", year=2024).plot()'),
            ("The change in one year", '`form="change"` is in percentage points. **Predict:** how many points did the rate of the United States rise in 2022?', 'central_bank_rate(["United States", "Euro area"], form="change", since=2015).plot()'),
        ],
        (READ, "**A rate near zero does not always mean that a bank does nothing.** Some banks then buy bonds or give long loans.", "**A high rate can be a low rate** when inflation is even higher. Look at the [rate and inflation](central_bank_rate_and_inflation.qmd) together."),
        "Find a year in which most central banks moved in the same direction. What had happened?",
        {"year": YEARS, "rate": [2.5, 1.5, 0.25, 0.25, 4.25, 5.25]},
        "The rate is in percent a year.",
        model="policy",
    ),
    "central_bank_rate_cuts": Page(
        "Cuts of the central bank rate in a crisis",
        "How much could central banks help when the pandemic began?",
        "In March 2020, shops and factories closed in many countries. Central banks lowered their rates, so that loans became cheaper. The first bar is the rate in the month before the crisis, and the second one is the lowest rate until June 2021. A bank with a rate near zero had almost no room.",
        [
            ("Another crisis", "In 2008, a crisis of banks began. **Predict:** did central banks cut more or less than in 2020?", 'central_bank_rate_cuts(since="2008-08", until="2009-12").plot()'),
            ("Three neighbors", "**Predict:** which of the three had the most room?", 'central_bank_rate_cuts(["Peru", "Chile", "Colombia"]).plot()'),
            ("The numbers", "The table has both rates.", 'central_bank_rate_cuts().table()'),
        ],
        (READ, "**A cut works slowly.** Firms need months before they borrow and build.", "**The graph shows what banks did, and not whether it helped.**"),
        "Why is it good for a central bank to have a rate of 5 percent before a crisis, and not of 1 percent?",
        {"year": [2019, 2020, 2021], "rate": [2.75, 0.5, 0.5]},
        "Choose the years with `since=2019, until=2021`. The first bar is the rate of the first year.",
        model="policy",
    ),
    "central_bank_rate_and_inflation": Page(
        "The rate of the central bank, and inflation",
        "Does the central bank fight against inflation?",
        "When prices rise faster than the rate, a loan costs less than nothing in goods. So people borrow and buy more, and prices rise even faster. A central bank that wants to stop inflation has to raise its rate **above** inflation. Brazil and Türkiye went two different ways after 2020.",
        [
            ("Mexico", "**Predict:** in how many years was the rate below inflation?", 'central_bank_rate_and_inflation("Mexico", since=2005).plot()'),
            ("One year, three countries", "**Predict:** which of the three had a rate below inflation in 2022?", 'central_bank_rate_and_inflation(["Brazil", "Peru", "Japan"], year=2022).plot()'),
            ("The United States", "**Predict:** how long did it take until the rate was above inflation again?", 'central_bank_rate_and_inflation("United States", since=2015).plot()'),
        ],
        (READ, "**The rate is the one of December,** and inflation compares the whole year with the year before. For a loan, the inflation that people expect counts. So the distance between the two lines is only a rough real rate.", "**Other things also bring inflation down,** such as cheaper oil. The graph alone does not prove that the rate did it."),
        "You are the central bank, inflation is 9 percent, and an election is near. The government asks you to lower the rate. What do you say?",
        {"year": YEARS, "rate": [2.5, 1.5, 0.25, 0.25, 4.25, 5.25], "inflation": [2.4, 1.8, 1.2, 4.7, 8.0, 4.1]},
        "Both numbers are in percent.",
        model="policy",
    ),
}
