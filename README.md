About 350 million people used no toilet in 2024. In 2000 it was 1.3 billion. This dataset gives the share of people with safely managed and at least basic drinking water, the same for toilets, and the share with no toilet at all. It covers 214 countries and territories, the world and seven regions, in town and countryside, for each year from 2000 to 2024 that has an estimate.

The figures are estimates by the World Health Organization (WHO) and UNICEF, as published by the World Bank. Updated quarterly if the source has changed; new estimates come about every two years, and the next are likely in 2027.

## What stands out

- **India accounts for about seven-tenths of the fall.** About 770 million people there used no toilet in 2000, and about 98 million in 2024.
- **In Africa south of the Sahara, the number has hardly moved.** It was about 217 million in 2000 and about 199 million in 2024. The share halved, from 32% to 15%, but the population almost doubled.
- **One person in four lacks safely managed drinking water.** That is about 2.1 billion people.
- **Three countries are far below the rest.** In DR Congo, the Central African Republic and South Sudan, six in ten people or more lack even basic drinking water.
- **Having no toilet is mostly a rural problem.** It is about 9% of rural people, against less than 1% in towns and cities.

## Data

`data/drinking-water-and-sanitation.csv` has one row per country, year and area (total, urban or rural). `data/regions.csv` has the same for the world and seven regions. Two small files feed the charts.

- **At least basic drinking water:** an improved source, such as a pipe, borehole or protected well, no more than 30 minutes away there and back.
- **Safely managed drinking water:** an improved source on the premises, available when needed and free from contamination.
- **At least basic sanitation:** an improved toilet that isn't shared with other households.
- **Safely managed sanitation:** the same, with the waste safely disposed of on the spot or taken away and treated.
- **Open defecation:** using no toilet, and going in fields, bushes, open water or other open places.

"At least basic" includes "safely managed", so don't add the two together. The lower levels aren't here: "limited" (an improved source more than 30 minutes away, or a shared toilet), "unimproved" (such as an unprotected well, or a pit with no slab) and, for water, drinking straight from a river, lake or pond. They are on the WHO and UNICEF programme's [own site](https://washdata.org/data/downloads).

## Caveats

- **Basic doesn't mean safe.** Only "safely managed" takes contamination into account.
- **These are estimates, not yearly counts.** WHO and UNICEF draw trend lines through surveys, censuses and official records, and [carry them](https://washdata.org/reports/jmp-2017-methodology) a few years past the last one. So many 2024 figures are projections. New editions can change past years.
- **Many countries have no "safely managed" figure.** For water in 2024 there is one for 148 places, home to 72% of the world's people. China isn't among them.
- **Use the regions for the world's number of people.** The World Bank's world share for 2000, 22%, is a little high: it averages only countries with a figure, and Russia has none that year. We add up the seven regions instead. Each region's share is also an average of the countries with a figure, so the 33 places without one in 2024, home to 343 million people, in effect count at their region's average. Adding up only the countries with a figure gives 338 million, not 351 million. Our total agrees with WHO and UNICEF's [own report](https://washdata.org/reports/jmp-2025-wash-households).
- **India's figure is debated.** The surveys ask what toilet a household uses. A [2018 study](https://docs.iza.org/dp12065.pdf) of rural areas in four northern states found that about 23% of people who owned a latrine still went outdoors.
- **Some places start late, stop early or are missing.** About 200 places have figures for all 25 years. South Sudan's start in 2011, and Eritrea's and Argentina's end in 2016. There are none for Nicaragua, Kosovo or Taiwan. Names and regions are the World Bank's and imply no view on a territory's status.

## Source and licence

Source: World Bank, World Development Indicators, from the WHO/UNICEF Joint Monitoring Programme for Water Supply, Sanitation and Hygiene. The World Bank's database was updated on 16 December 2026; the estimates themselves date from August 2025. Retrieved 23 December 2026. Indicators: safely managed water ([SH.H2O.SMDW.ZS](https://data.worldbank.org/indicator/SH.H2O.SMDW.ZS)), basic water ([SH.H2O.BASW.ZS](https://data.worldbank.org/indicator/SH.H2O.BASW.ZS)), safely managed sanitation ([SH.STA.SMSS.ZS](https://data.worldbank.org/indicator/SH.STA.SMSS.ZS)), basic sanitation ([SH.STA.BASS.ZS](https://data.worldbank.org/indicator/SH.STA.BASS.ZS)) and open defecation ([SH.STA.ODFC.ZS](https://data.worldbank.org/indicator/SH.STA.ODFC.ZS)).

Licence: CC BY 4.0, as the World Bank states for each indicator. [Its licence page](https://datacatalog.worldbank.org/public-licenses#cc-by) says users may "copy, modify and distribute data in any format for any purpose, including commercial use". Credit the World Bank and the WHO/UNICEF Joint Monitoring Programme. We rounded the shares to two decimals and worked out the numbers of people. None of these bodies has checked this version.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/drinking-water-and-sanitation/blob/main/.github/workflows/update.yml) downloads the figures on the 14th of January, April, July and October. By hand: `scripts/fetch.py`, then `scripts/build.py` (Python 3, no key).
