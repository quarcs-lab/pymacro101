from facts_pages.shape import Page

from facts_pages.growth import FIVE, TOGETHER, YEARS

RATE = "**Unemployment counts only people who look for a job.** A person who gave up looking is not in the number."

PAGES = {
    "unemployment_rate": Page(
        "Unemployment",
        "How many people look for a job and have none?",
        "The **unemployment rate** is the number of people without a job who look for one, in percent of all people who work or want to. It never falls to zero, because every day some people lose or leave a job, and finding the next one takes time.",
        [
            ("Two neighbors", "**Predict:** in which of the two countries is unemployment higher?", 'unemployment_rate(["Bolivia", "Chile"], since=2000).plot()'),
            ("A deep crisis", "**Predict:** how high did unemployment go in Greece?", 'unemployment_rate("OECD", country="Greece", since=2000).plot()'),
            ("The change in one year", '`form="change"` is in percentage points. **Predict:** does it rise faster than it falls?', 'unemployment_rate(["United States", "Spain"], form="change", since=1991).plot()'),
            ("One year, all countries with data", "**Predict:** which countries stand at the two ends?", 'unemployment_rate("all", country="Japan", year=2023).plot()'),
        ],
        (RATE, "**Low unemployment can mean that nobody can afford to look.** In a poor country without help for people who lost their job, they take any work, or they sell something in the street.", "**Not all numbers come from one source.** Most rich countries have the numbers of the European Commission. All others are estimates of the International Labour Organization."),
        "Find the year with the highest unemployment in your country. How long did it take until the number was normal again?",
        {"year": YEARS, "unemployment": [3.5, 3.7, 7.9, 5.1, 3.6, 3.1]},
        "The number is in percent of the people who work or look for work.",
        model="jobs",
    ),
    "employment_rate": Page(
        "The employment rate",
        "How many people have a job?",
        "The **employment rate** counts the people with a job, in percent of everybody aged 15 or older. It also sees people who do not look for a job: students, parents at home, old people, and people who gave up. So it tells another story than unemployment.",
        [
            ("Two countries", "**Predict:** in Bolivia or in Italy, where do more people work?", 'employment_rate(["Bolivia", "Italy"], since=2000).plot()'),
            ("Rich and poor countries", "Each line is the country in the middle of its group. **Predict:** in which group do most people work?", 'employment_rate("all", by="income").plot()'),
            ("One year, one region", "**Predict:** which country of this region has the highest number?", 'employment_rate("Latin America and Caribbean", country="Bolivia", year=2023).plot()'),
        ],
        ("**High is not always good.** In a poor country, old people and teenagers work because they have to.", "**Every kind of work counts,** also a few hours on the field of the family.", "**The numbers are estimates** of the International Labour Organization, so that countries can be compared."),
        "Find a country with low unemployment and few people at work. What do all the others do?",
        {"year": YEARS, "employment_rate": [68.2, 69.0, 61.5, 67.3, 70.1, 71.0]},
        "The number is in percent of all people aged 15 or older.",
        model="labor",
    ),
    "labor_share": Page(
        "The labor share",
        "Who gets the income: workers, or the owners of machines?",
        "Every coin of output is the income of somebody. One part goes to workers as wages. The rest goes to the owners of machines, buildings, and land. In the model of production, workers get two thirds. This graph shows whether real countries do the same.",
        [
            ("Two countries", "**Predict:** are both countries above or below two thirds?", 'labor_share(["Bolivia", "Mexico"]).plot()'),
            ("One year, a group of countries", "**Predict:** how far are most of these countries from two thirds?", 'labor_share("OECD", country="Japan", year=2010).plot()'),
            ("The regions of the world", "**Predict:** does the share fall everywhere?", 'labor_share("all", by="region", since=1980).plot()'),
        ],
        ("**People who work for themselves are difficult.** A farmer earns with her hands and with her land. Statisticians have to guess which part is work.", "**In countries with much oil, the share is low,** because oil brings income with few workers."),
        "A robot does the work of ten people. What happens to the labor share?",
        {"year": YEARS, "labor_share": [51.0, 50.6, 52.1, 50.2, 49.8, 49.9]},
        "The number is in percent of output.",
        model="production",
    ),
    "unemployment_and_income": Page(
        "Unemployment and income",
        "Do poor countries have more unemployment?",
        "Most people would guess yes. Each point is one country, with its income per person and its unemployment rate in 2023. Say your guess first, and then look at the line.",
        [
            ("Find a country", "**Predict:** is unemployment in Bolivia high or low for its income?", 'unemployment_and_income(country="Bolivia").plot()'),
            ("One region", "**Predict:** which country of the region has the highest number?", 'unemployment_and_income("Latin America and Caribbean").plot()'),
            ("The numbers", "Each row is one country.", 'unemployment_and_income("Latin America and Caribbean").table(every=1)'),
        ],
        (RATE, "**In a poor country, few people can live without work.** So they work for themselves, and the unemployment rate stays low. Look at [work for oneself](self_employment_and_income.qmd) next.", TOGETHER),
        "Two countries have an unemployment rate of 3 percent. One is rich, and one is poor. Do their people have the same life?",
        {"country": FIVE, "year": [2023] * 5, "income": [4, 12, 30, 65, 95], "unemployment": [2.8, 5.9, 8.1, 5.2, 3.9]},
        "Income is in percent of the United States.",
        model="jobs",
    ),
    "self_employment_and_income": Page(
        "Work for oneself and income",
        "In which countries do most people have no boss?",
        "A person who works for herself has no boss and no contract: a farmer with a small field, a woman who sells food in the street, or a taxi driver with his own car. In poor countries, most workers live like this. In rich countries, most of them have an employer.",
        [
            ("Find a country", "**Predict:** how many of 100 workers in Bolivia work for themselves?", 'self_employment_and_income(country="Bolivia").plot()'),
            ("One region", "**Predict:** is there a country in this region in which most people have an employer?", 'self_employment_and_income("Sub-Saharan Africa").plot()'),
            ("A few countries with their names", "**Predict:** put these countries in order before you look.", 'self_employment_and_income(["Japan", "Bolivia", "India", "Norway", "Brazil", "Kenya", "United States", "Greece"]).plot()'),
        ],
        (TOGETHER, "**Working for oneself is not always bad.** A doctor with her own office counts here too.", "**The numbers are estimates** of the International Labour Organization."),
        "Ask two people in your family for whom their grandparents worked. Did your country move along this line?",
        {"country": FIVE, "year": [2023] * 5, "income": [4, 12, 30, 65, 95], "self_employed": [81, 58, 34, 17, 9]},
        "Income is in percent of the United States, and the other number in percent of all workers.",
        model="labor",
    ),
}
