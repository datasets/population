In 1960 Russia had more than twice as many people as Nigeria. By 2025 Nigeria had 94 million more. The world's population was 8.22 billion in 2025, according to the World Bank; the most populous countries were India (1.46 billion) and China (1.41 billion).

Total population of countries and territories covered by the World Bank, World Bank regional and income groups, and the world, each year from 1960, as published by the World Bank (indicator SP.POP.TOTL).

## What stands out

The world's population has grown to 2.7 times its 1960 level of 3.02 billion, passing 7 billion in 2010 and 8 billion in 2022. Growth peaked at 2.1% a year in 1963 and had slowed to 0.9% by 2025.

## Stories from this data

- [Birth rates are now below replacement in most countries](https://datahub.io/blog/birth-rates): In 130 of the world's 237 countries and territories, women were having fewer than 2.1 children each in 2023, roughly what it takes to replace a generation. In 1990 it was 60.

## Data

`data/population.csv`: one row per country or group per year; years with no value are left out.

- `Country Name`: country, region or income group name as the World Bank gives it (text).
- `Country Code`: World Bank three-letter economy or group code, generally matching ISO 3166-1 alpha-3 for countries, with exceptions such as `XKX` (Kosovo) and `CHI` (Channel Islands); `WLD` is the world and `EUU` the European Union.
- `Year`: calendar year (YYYY).
- `Value`: total population, in number of people (midyear estimate).

## Caveats

- The World Bank counts all residents regardless of legal status or citizenship, as midyear estimates. Recent years are estimates and projections, not census counts, and are revised as new censuses and UN estimates arrive, so past values can change from one refresh to the next.
- The file mixes countries with regional and income groups, so do not add up its rows; use `WLD` for the world total.

## Source and licence

World Bank, World Development Indicators, [Population, total (SP.POP.TOTL)][wb], which lists its underlying sources on the indicator page.

Licence: this Data Package is licensed by its maintainers under the [Public Domain Dedication and License (PDDL)](http://opendatacommons.org/licenses/pddl/1.0/). The World Bank publishes the underlying data under CC BY 4.0; please credit World Bank, World Development Indicators.

## Cite as

World Bank, World Development Indicators, Population, total, indicator SP.POP.TOTL. Packaged by DataHub, https://datahub.io/core/population.

## Upkeep

Updated quarterly: a GitHub Actions job runs `scripts/process.py` on the first of January, April, July and October, which downloads the latest World Bank file, rebuilds the CSV, and rewrites the opening sentence, "What stands out" and the chart text from the data. To run it by hand: `pip install -r scripts/requirements.txt && python scripts/process.py`.

[wb]: https://data.worldbank.org/indicator/SP.POP.TOTL
