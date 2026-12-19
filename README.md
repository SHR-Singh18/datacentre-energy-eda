# Electricity demand in Ireland’s data centres

How much of the change in national electricity demand came from data centres between 2015 and 2025?

![Annual consumption](trend.svg)

**Result.** Their annual use rose by 6,423 GWh, about 76.6% of the national net increase of 8,386 GWh. In 2019, data centre demand rose by 308 GWh while national demand fell by 225 GWh. That divergence is why the report distinguishes the net increase from the share of total use.

## Reproduce

Open `report.html` locally, or run these commands in this folder with Python 3.10+ and SQLite 3.25+. No external packages or network access are needed.

```sh
python analysis.py
python -m unittest -v
```

- [Input](ireland.csv) contains annual data centre, other and total electricity volumes plus four data centre quarters per year, all in GWh.
- [Python](analysis.py) validates the time series and loads it into an in-memory SQLite database.
- [SQL](trends.sql) uses LAG to calculate annual changes. [Output](trends.csv) records year-over-year growth, shares and two reconciliation gaps.
- Shares use the official annual totals. Rounding can introduce gaps of 1 GWh. Larger gaps stop the build. The first growth rate is blank because 2014 is outside the dataset.

## Source and limits

© Central Statistics Office, Ireland. [Data Centres Metered Electricity Consumption 2025](https://www.cso.ie/en/releasesandpublications/ep/p-dcmec/datacentresmeteredelectricityconsumption2025/keyfindings/), released 7 July 2026, Tables 1 and 2. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tables were joined by year, headers shortened and thousands separators removed. Calculations and chart are original transformations.

This series cannot establish the share of demand due to AI, individual facility efficiency or carbon emissions. The snapshot represents one country. Prior releases may contain earlier estimates.
