# Data

The files of the Penn World Table and of the Maddison Project were made with `tools/build_data.py` from the public data files of https://github.com/quarcs-lab/macro102-site, which come from the two databases. All files of the World Development Indicators hold the update of December 16, 2026.

**How the numbers of the World Bank were read:** page by page from the site of the World Bank, in the update of December 16, 2026, and not from one original file. So some percentages can differ from the original by up to 0.02, and incomes by one dollar. For work that needs every digit, take the file from the World Bank.

The MIT license of pymacro101 covers the code. The data keep their own licenses.

## penn_110.csv

- **Source:** Feenstra, Robert C., Robert Inklaar and Marcel P. Timmer (2015), "The Next Generation of the Penn World Table", American Economic Review, 105(10), 3150-3182. Penn World Table 11.0, https://doi.org/10.34894/FABVLR
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/
- **What it holds:** 185 countries, 1970 to 2023
- `gdp_millions` (`cgdpo`): output in millions of 2021 US dollars, at the same prices in all countries. Use it to compare countries within one year.
- `capital_millions` (`cn`): capital, in the same unit
- `output_millions` (`rgdpna`): output in millions of 2021 US dollars, at the constant prices of each country. Use it to follow one country over the years.
- `pop_millions` (`pop`): population
- `dollar_price` (`xr`): units of the national currency for one US dollar, as an average of the year. This is the official rate, and people may have paid another one.
- `price_level` (`pl_gdpo`, divided by the value of the United States in the same year): the prices of all output of a country in US dollars, compared with those of the United States. It is not the cost of living
- **Changes:** this file keeps six of the variables, rounds them to five digits, adds regions, and uses short names for some countries.

`pm.data("production")` uses the countries with at least one million people and complete data in 2023. It leaves out Venezuela, because very high inflation broke its price data.

## world_bank.csv

- **Source:** World Bank, World Development Indicators, https://databank.worldbank.org/source/world-development-indicators. All seven series come from one update, the one of December 16, 2026, read on December 27, 2026.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/
- **What it holds:** 208 countries, 1980 to 2024. An empty cell is a missing value.
- `consumption` (NE.CON.PRVT.ZS), `investment` (NE.GDI.TOTL.ZS), `government` (NE.CON.GOVT.ZS), `exports` (NE.EXP.GNFS.ZS), and `imports` (NE.IMP.GNFS.ZS): percent of GDP, at the prices of each country. Government investment is a part of investment.
- `inflation` (FP.CPI.TOTL.ZG): change of consumer prices, percent a year
- `money_growth` (FM.LBL.BMNY.ZG): change of broad money, percent a year. The World Bank takes it, and inflation, from the International Monetary Fund.
- **Changes:** this file keeps seven series, gives them two decimals (three for some numbers of 2023 and 2024), and uses short names for some countries. Numbers that changed in this update are cut after the second decimal, so they can be up to 0.01 too low. An older number stays when the new one is less than 0.02 away. A zero for a whole part of spending or for all trade is a missing value here. The three parts of spending are kept only in years with all three, and exports and imports only together. Money growth begins in 1990.
- **Countries with short series:** the spending and trade of Tanzania now begin in 2016, and the inflation of Nepal ends in 2016. Venezuela has inflation from 2008 to 2024. Some graphs need every year, so they leave these countries out.

`pm.data("prices")` is the inflation of this file. `pm.inflation(country="Egypt")` turns it into the price of a basket: it costs 100 at the average prices of the first year, and then it rises by the inflation of each year. The baskets of two countries do not hold the same goods, because statistical offices follow what the people of each country buy.

## maddison_2023.csv

- **Source:** Maddison Project Database, version 2023, by Jutta Bolt and Jan Luiten van Zanden, https://doi.org/10.34894/INZBF2. It is described in Bolt, Jutta and Jan Luiten van Zanden (2025), "Maddison-style estimates of the evolution of the world economy: A new 2023 update", Journal of Economic Surveys, 39(2), 631-671.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/
- **Please cite the original papers too.** The authors ask everybody who shows these data in a graph, or who uses fewer than twelve countries, to cite the papers behind each country. The source sheet of the database lists them.
- **What it holds:** 166 countries, 1870 to 2022. Many countries begin in 1950, and some years before 1950 are missing.
- `income` (`gdppc`): income (GDP) per person in US dollars of 2022. It can compare countries within one year, and it can follow one country over the years.
- **Changes:** the original numbers are in dollars of 2011. This file multiplies them by 1.2902, the rise of the prices of US output from 2011 to 2022. It leaves out the population, the years before 1870, and three former states (the Soviet Union, Yugoslavia, and Czechoslovakia), and it uses short names for some countries.

## researchers.csv

- **Source:** World Bank, World Development Indicators, series SP.POP.SCIE.RD.P6, "Researchers in R&D (per million people)", https://data.worldbank.org/indicator/SP.POP.SCIE.RD.P6. The World Bank takes it from the UNESCO Institute for Statistics. Update of December 16, 2026, read on December 27, 2026.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of the series says so.
- **What it holds:** 84 countries with a number for 2021. Many poor countries have none, so these countries are not a picture of the whole world.
- `per_million`: researchers for each million people. A person who does research for half of the time counts as half a researcher.
- `pop_millions`: population in 2022, from the Maddison Project Database 2023 (see above)
- **Changes:** this file rounds the numbers to one decimal and uses short names for some countries.

`pm.data("researchers")` joins this file with the income of the Maddison Project Database. It keeps the 80 countries with at least one million people, and it counts researchers for each 1,000 people.

## jobs_2023.csv and unemployment.csv

- **Source:** World Bank, World Development Indicators, series SL.UEM.TOTL.ZS, "Unemployment, total (% of total labor force) (modeled ILO estimate)", https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS, SL.EMP.SELF.ZS, "Self-employed, total (% of total employment) (modeled ILO estimate)", https://data.worldbank.org/indicator/SL.EMP.SELF.ZS, and SL.UEM.1524.ZS, "Unemployment, youth total (% of total labor force ages 15-24) (modeled ILO estimate)", https://data.worldbank.org/indicator/SL.UEM.1524.ZS. The World Bank takes them from the modelled estimates of the International Labour Organization. Update of December 16, 2026, read on December 26, 2026.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of each series says so.
- **What they hold:** `jobs_2023.csv` has 184 countries in 2023. `unemployment.csv` has Brazil, Japan, South Africa, Spain, and the United States from 1991 to 2025.
- `unemployment`: people without a job who look for one, in percent of the labor force
- `youth_unemployment`: the same for people aged 15 to 24
- `self_employed`: people who work for themselves, in percent of all workers. This includes family members who help in a business of the family.
- **Many values are estimates.** Where a country has few surveys, a statistical model fills the gaps. Large differences are safer than small ones.
- **Changes:** these files round the numbers to three decimals and use short names for some countries.

`pm.data("jobs")` joins the first file with `pm.data("production")`. It keeps the 144 countries with at least one million people and complete data, and it gives income per person as a share of the United States.

## deposit_rates.csv and money_bolivia.csv

- **Source:** World Bank, World Development Indicators, series FR.INR.DPST, "Deposit interest rate (%)", https://data.worldbank.org/indicator/FR.INR.DPST, and FM.LBL.BMNY.CN, "Broad money (current LCU)", https://data.worldbank.org/indicator/FM.LBL.BMNY.CN. The World Bank takes them from the International Financial Statistics of the International Monetary Fund. Update of December 16, 2026, read on December 26, 2026.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of each series says so.
- **What they hold:** `deposit_rates.csv` has twelve countries from 1995 to 2024. Japan ends in 2017, South Africa begins in 2001, and South Korea in 1996. `money_bolivia.csv` has Bolivia from 1977 to 1995.
- `deposit_rate`: what banks usually pay on deposits, in percent a year. Other interest rates of the same country can be very different.
- `broad_money`: cash and most deposits in banks at the end of the year, in bolivianos of today
- **Changes:** these files use short names for some countries.

`pm.data("interest")` joins the first file with inflation. `pm.data("money")` uses the second one for the growth of money in Bolivia from 1980 to 1989, because the series of growth rates begins in 1990.

## growth_prices.csv

- **Source:** World Bank, World Development Indicators, series NY.GDP.MKTP.KD.ZG, "GDP growth (annual %)", https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG, and NY.GDP.DEFL.KD.ZG, "Inflation, GDP deflator (annual %)", https://data.worldbank.org/indicator/NY.GDP.DEFL.KD.ZG. Update of December 16, 2026, read on December 26, 2026.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The World Bank says so on the page of the first series, and in the description of the second one.
- **What it holds:** 19 countries, 2014 to 2024. Bolivia begins in 2018, because its prices have a break in 2017.
- `output_growth`: growth of real GDP, in percent a year
- `price_growth`: growth of the prices of all goods that the country makes, in percent a year
- **Changes:** this file keeps 19 countries of all continents and uses short names for some of them. Nigeria is not in the file, because its prices have a break in 2019.

The growth of GDP in money, in the graph of `pm.accounts(country="Germany").plot("prices")`, follows from both columns: 100 × ((1 + output growth/100) × (1 + price growth/100) − 1).

## income_prices.csv

- **Source:** World Bank, World Development Indicators, series NY.GDP.PCAP.CD, "GDP per capita (current US$)", https://data.worldbank.org/indicator/NY.GDP.PCAP.CD, and NY.GDP.PCAP.PP.CD, "GDP per capita, PPP (current international $)", https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.CD, update of December 16, 2026, read on December 27, 2026.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of each series says so.
- **What it holds:** 203 countries, 2000 to 2024
- `at_exchange_rate`: GDP per person in US dollars of the same year, with the exchange rate of that year
- `at_common_prices`: GDP per person in the same year, with the prices of the United States for all goods
- **Common prices are careful estimates.** They come from surveys of many goods, and most countries take part only every few years.
- **Do not use this file for growth over the years.** Each year has its own prices.
- **Changes:** this file keeps the years with both numbers, rounds to whole dollars, leaves out the euro area as a group, and uses short names for some countries.

## norway_1970s.csv

- **Source:** World Bank, World Development Indicators, series NE.GDI.TOTL.ZS, "Gross capital formation (% of GDP)", https://data.worldbank.org/indicator/NE.GDI.TOTL.ZS, NE.EXP.GNFS.ZS, "Exports of goods and services (% of GDP)", https://data.worldbank.org/indicator/NE.EXP.GNFS.ZS, and NE.IMP.GNFS.ZS, "Imports of goods and services (% of GDP)", https://data.worldbank.org/indicator/NE.IMP.GNFS.ZS. Update of December 16, 2026, read on December 26, 2026.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of the first series says so, and it is the usual license of this database.
- **What it holds:** Norway, 1970 to 1979, the ten years before `world_bank.csv` begins. The years 1980 and 1981 of the source are the same as in that file.
- **Changes:** this file rounds to two decimals.
- **Saving** in `pm.data("trade")` is investment plus exports minus imports. For some countries, output minus consumption and government gives another number, because the statistics come from different sources.

## public_debt.csv

- **Source:** World Bank, A Cross-Country Database of Fiscal Space, version of Fall 2026, series `ggdy`, "General government gross debt, % of GDP". Read on December 26, 2026 from the public API of World Bank Data360 (`DATABASE_ID=WB_CCDFS`, `INDICATOR=WB_CCDFS_GGDY`). The database is described in Kose, M. Ayhan, Sergio Kurlat, Franziska Ohnsorge, and Naotaka Sugawara (2022), "A Cross-Country Database of Fiscal Space", Journal of International Money and Finance, 128, 102682.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of the database in the Data Catalog of the World Bank says so: https://datacatalog.worldbank.org/search/dataset/0065313/a-cross-country-database-of-fiscal-space
- **Where the World Bank takes it from:** its list of indicators names the World Economic Outlook of the International Monetary Fund, the Quarterly Public Sector Debt Statistics, and the Economic Outlook of the OECD. This file is the series of the World Bank, and it holds no data that were read from the International Monetary Fund.
- **What it holds:** 191 countries, 2000 to 2025. Some countries begin later, and a few end earlier. The numbers of 2025 are first estimates.
- `debt`: gross debt of all levels of government, in percent of GDP. "Gross" means that nothing is taken away for the things that a government owns.
- **Changes:** this file begins in 2000, rounds to one decimal, and uses short names for some countries.

## interest_2022.csv

- **Source:** World Bank, World Development Indicators, series GC.XPN.INTP.RV.ZS, "Interest payments (% of revenue)", https://data.worldbank.org/indicator/GC.XPN.INTP.RV.ZS, update of December 16, 2026, and the income groups of the World Bank in December 2026
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of the series says so.
- **What it holds:** 213 countries with their income group. 116 of them have a number for interest in 2022.
- `group`: low, lower middle, upper middle, or high, as the World Bank sorts countries today. A country can have been in another group in earlier years.
- `interest`: interest that the central government pays, in percent of its revenue. The debt in `public_debt.csv` also counts regions and towns.
- **Changes:** this file rounds to two decimals and uses short names for some countries.

## bank_crises.csv

- **Source:** World Bank, Global Financial Development Database, version of September 2022, series GFDD.OI.19, "Banking crisis dummy (1=banking crisis, 0=none)", read on December 27, 2026. The World Bank takes the dates from the list of Laeven, Luc, and Fabian Valencia (2018), "Systemic Banking Crises Revisited", IMF Working Paper 18/206.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The page of the database in the Data Catalog of the World Bank says so: https://datacatalog.worldbank.org/search/dataset/0038648/global-financial-development
- **What it holds:** one row for each crisis, with its first and its last year: 137 crises in 107 countries, 1970 to 2017. There is no later year in the series.
- **What to know:** the series has no crisis for Romania and the Democratic Republic of the Congo, although its source names some. So the graph `pm.economy().plot("world")` leaves both countries out, also among the countries without a crisis.
- **Changes:** years that follow each other are one crisis here, and the countries have the names of the Penn World Table. This file holds no data that were read from the International Monetary Fund.

## unemployment_countries.csv

This file and the next two are for the functions of `pm.facts`. `tools/build_facts_data.py` makes them from the public data files of https://github.com/quarcs-lab/macro102-site and of pymacro102.

- **Sources:** European Commission, Annual macro-economic database (AMECO), unemployment rate, https://economy-finance.ec.europa.eu/economic-research-and-databases/economic-databases/ameco-database_en. World Bank, World Development Indicators, series SL.UEM.TOTL.ZS, from the modelled estimates of the International Labour Organization, https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS. The column `source` says which one stands behind a row.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. The legal notice of the European Commission gives this license to its content, unless something else is written there: https://commission.europa.eu/legal-notice_en
- **What it holds:** 51 countries, 1960 to 2025. With the five countries of `unemployment.csv`, `pm.facts.unemployment_rate()` has 56 countries.
- `unemployment`: people without a job who look for one, in percent of the labor force
- **The two sources do not count in the same way.** So a small difference between a country of the one and a country of the other means little.
- **Changes:** rows with other terms of use are left out, such as the ones of the International Monetary Fund. Short names for some countries.

## work.csv

- **Sources:** `employment_rate`: World Bank, World Development Indicators, series SL.EMP.TOTL.SP.ZS, "Employment to population ratio, 15+, total (%) (modeled ILO estimate)", https://data.worldbank.org/indicator/SL.EMP.TOTL.SP.ZS. `labor_share`: Penn World Table 11.0 (see above), variable `labsh`.
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/.
- **What it holds:** the employment rate since 1991, and the labor share from 1970 to 2023
- `employment_rate`: people with a job, in percent of all people aged 15 or older
- `labor_share`: the income of workers, also of those who work for themselves, in percent of output
- **Changes:** the source of the labor share repeats its first estimate for all earlier years, and its last one for all later years. This file keeps only the years with an estimate. It is in percent and has two decimals.

## big_mac.csv

- **Source:** The Economist, the Big Mac index, https://github.com/TheEconomist/big-mac-data
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/.
- **What it holds:** the price of a Big Mac since 2000, once or twice a year
- `local_price` and `dollar_price`: the price in the money of the country, and in US dollars at the exchange rate of the day
- `index`: how much more it costs than in the United States, in percent
- `adjusted`: the same, but compared with what a Big Mac should cost in a country with this income
- **Changes:** two decimals, and percent in the place of shares

## groups.csv

- **Sources:** World Bank, country and lending groups, https://datahelpdesk.worldbank.org/knowledgebase/articles/906519, and the lists of members of the OECD, the G7, the G20, and the euro area
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/. This is the license of the World Bank for its groups. A list of members is a fact.
- **What it holds:** the region and the income level of 217 countries, and True for the members of each club. The groups are the ones of 2026, also when the data are about earlier years.

## Notes

In some countries the five parts of GDP come from different sources and miss 100 percent. `pm.accounts(country=...)` uses only years in which the parts add up to 100, give or take half a percent.

The graphs of the world use only countries with data for every year, so that the same countries stay in the picture. Countries of the euro area have no money of their own, so they are not in the graph of money.

## Not in this folder: the interest rates of central banks

`pm.data("central banks")` reads `data/ch12/policy_rates_monthly.csv` from https://github.com/quarcs-lab/macro102-site at one fixed version.

- **Source:** Bank for International Settlements, central bank policy rates (WS_CBPOL), the rate at the end of each month. For the United States, the Board of Governors of the Federal Reserve System, effective federal funds rate, the average of each month.
- **Why there is no copy here:** the terms of the Bank for International Settlements (https://www.bis.org/terms_statistics.htm, read on 26 December 2026) allow the use of its statistics when it is named as the source, and when nobody pays more because of them. This is not an open license, and a package with the MIT license cannot pass such conditions on.
- **What to know:** the euro area has its rate for loans until 17 September 2024 and its rate for deposits after that. Japan has no rate from March 2001 to March 2006 and from April 2013 to September 2016.
