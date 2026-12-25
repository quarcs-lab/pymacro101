# Data

Both files were made with `tools/build_data.py` from the public data files of https://github.com/quarcs-lab/macro102-site, which come from the two databases below. The MIT license of pymacro101 covers the code. The data keep their own licenses.

## penn_110.csv

- **Source:** Feenstra, Robert C., Robert Inklaar and Marcel P. Timmer (2015), "The Next Generation of the Penn World Table", American Economic Review, 105(10), 3150-3182. Penn World Table 11.0, https://doi.org/10.34894/FABVLR
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/
- **What it holds:** 185 countries, 1970 to 2023
- `gdp_millions` (`cgdpo`): output in millions of 2021 US dollars, at the same prices in all countries. Use it to compare countries within one year.
- `capital_millions` (`cn`): capital, in the same unit
- `output_millions` (`rgdpna`): output in millions of 2021 US dollars, at the constant prices of each country. Use it to follow one country over the years.
- `pop_millions` (`pop`): population
- `dollar_price` (`xr`): units of the national currency for one US dollar, as an average of the year
- **Changes:** this file keeps five of the variables, rounds them to five digits, adds regions, and uses short names for some countries.

`pm.data("production")` uses the countries with at least one million people and complete data in 2023. It leaves out Venezuela, because very high inflation broke its price data.

## world_bank.csv

- **Source:** World Bank, World Development Indicators, https://databank.worldbank.org/source/world-development-indicators
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/
- **What it holds:** 208 countries, 1980 to 2024. An empty cell is a missing value.
- `consumption` (NE.CON.PRVT.ZS), `investment` (NE.GDI.TOTL.ZS), `government` (NE.CON.GOVT.ZS), `exports` (NE.EXP.GNFS.ZS), and `imports` (NE.IMP.GNFS.ZS): percent of GDP, at the prices of each country. Government investment is a part of investment.
- `inflation` (FP.CPI.TOTL.ZG): change of consumer prices, percent a year
- `money_growth` (FM.LBL.BMNY.ZG): change of broad money, percent a year. The World Bank takes it, and inflation, from the International Monetary Fund.
- **Changes:** this file keeps seven series, rounds them to two decimals, and uses short names for some countries.

In some countries the five parts of GDP come from different sources and miss 100 percent. `pm.accounts(country=...)` uses only years in which the parts add up to 100, give or take half a percent.

The graphs of the world use only countries with data for every year, so that the same countries stay in the picture. Countries of the euro area have no money of their own, so they are not in the graph of money.
