# Data

`penn_110.csv` comes from the Penn World Table 11.0.

- **Source:** Feenstra, Robert C., Robert Inklaar and Marcel P. Timmer (2015), "The Next Generation of the Penn World Table", American Economic Review, 105(10), 3150-3182. https://doi.org/10.34894/FABVLR
- **License:** Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/
- **What it holds:** 185 countries, 1970 to 2023. `gdp_millions` is output (`cgdpo`) and `capital_millions` is capital (`cn`), both in millions of 2021 US dollars at current purchasing power parities. `pop_millions` is population.
- **Changes:** this file keeps three of the variables, rounds output and capital to five digits, adds regions, and uses short names for some countries. It was made from the public data files of https://github.com/quarcs-lab/macro102-site.
- **Use:** compare countries within one year. For the growth of one country over time, the original database has other variables.

`pm.data("production")` uses the countries with at least one million people and complete data in 2023. It leaves out Venezuela, because very high inflation broke its price data.

The MIT license of pymacro101 covers the code. The data keep the license above.
