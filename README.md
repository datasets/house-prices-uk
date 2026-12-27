<a className="gh-badge" href="https://datahub.io/core/house-prices-uk"><img src="https://badgen.net/badge/icon/View%20on%20datahub.io/orange?icon=https://datahub.io/datahub-cube-badge-icon.svg&label&scale=1.25" alt="badge" /></a>

The average UK house cost £276,000 in the third quarter of 2026 by Nationwide's index, 146 times the £1,891 of late 1952 and 50% above the 2007 peak of £184,000; prices are not adjusted for inflation. UK house prices since 1952 as a quarterly time-series from the Nationwide House Price Index, plus HM Land Registry's monthly UK House Price Index (UKHPI) for the UK, England, Scotland, Wales and Northern Ireland since 1968, both refreshed quarterly. In October 2026 the UKHPI put the average home at £292,000 in England, £217,000 in Wales, £207,000 in Northern Ireland (its latest quarter, July to September) and £199,000 in Scotland.

## Data

Data can be found in the `data/data.csv` file. See datapackage.json for
source info. Each row is a quarter, dated by its middle month: `2026-08-01` is the third quarter of 2026, July to September.

Source: Nationwide, "UK house price since 1952" ([direct download](https://www.nationwide.co.uk/media/hpi/download/uk-house-price-since-1952), from the [HPI resources page](https://www.nationwide.co.uk/media/hpi/resources)).

The Modern and Older price series were discontinued after Q2 2015. Their later values are empty, including the source’s “Series discontinued” cells in Q3 2015. Empty cells indicate missing values, not zero prices.

### Notes

From the source XLS file (notes tab):

> "The Nationwide house price methodology has developed over time and this
  needs to be considered when interpreting the long run series of house
  prices.  Maintenance in terms of updating weights for the mix-adjustment
  process is carried out at regular intervals.  Significant developments
  include:"
> * 1952 - 1959 Q4 Simple average of purchase price.
> * 1960 Q1 - 1973 Q4  - weighted average using floor area (thus allowing
>   for the influence of house size).
> * 1974 Q1 - 1982 Q4 - weighted averages using floor area, region and
>   property type.
> * 1983 Q1 -  Development of new house price methodology.  A statistical
>   'regression' technique was introduced under guidance of ‘Fleming and
>   Nellis’ (Loughborough University and Cranfield Institute of Technology).
>   This was introduced in 1989 but data was revised back to 1983 Q1.
> * 1993 - Information about neighbourhood classification (ACORN) used in
>   the model were significantly updated following Census 1991 publication -
>   regular updates since but typically for new postcodes.

### data/ukhpi.csv

HM Land Registry's UK House Price Index (with the ONS, Registers of Scotland and Land & Property Services Northern Ireland): one row per month and nation (3,515 rows, April 1968 to October 2026), with average price, monthly and annual change, and the seasonally adjusted average price (from 1995 for England and Wales, 2004 for Scotland, 2005 for the UK; none for Northern Ireland).

- **Monthly from 1995 or 2002.** England and Wales have monthly figures from January 1995, the UK and Scotland from January 2002. Northern Ireland has monthly figures only from January 2002 to December 2004. All other figures are quarterly, so the same value repeats for the three months of each quarter. Figures before the UKHPI's start (1995 for England and Wales, 2004 for Scotland, 2005 for Northern Ireland) are a back series HM Land Registry derived from the older ONS house price index, back to 1968.
- **Recent months are revised.** The latest months are based on the sales registered so far and are revised in later releases.
- **Different from Nationwide.** The UKHPI covers residential sales at market value, including cash purchases; Nationwide's index uses its own mortgage approvals. The two averages differ: £274,000 by the UKHPI (average of July to September) against £276,000 by Nationwide for the UK in the third quarter of 2026.

Source: HM Land Registry, UK House Price Index data downloads ("Average prices" file), found each month via GOV.UK; `archive/ukhpi-source.json` records the file used and its checksum. Contains HM Land Registry data © Crown copyright and database right 2026, licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## Preparation

Process is recorded and automated in a Python script:

```bash
pip install -r scripts/requirements.txt
python scripts/process.py download
python scripts/process.py process   # also runs scripts/ukhpi.py
```

## License

This Data Package is licensed by its maintainers under the [Public Domain Dedication and License (PDDL)](http://opendatacommons.org/licenses/pddl/1.0/). `data/ukhpi.csv` is under the Open Government Licence v3.0 (see above).
