<a className="gh-badge" href="https://datahub.io/core/house-prices-uk"><img src="https://badgen.net/badge/icon/View%20on%20datahub.io/orange?icon=https://datahub.io/datahub-cube-badge-icon.svg&label&scale=1.25" alt="badge" /></a>

The average UK house cost £276,000 in August 2026, 146 times the £1,891 of 1953 and 50% above the 2007 peak of £184,000; prices are not adjusted for inflation. UK house prices since 1953 as a quarterly time-series. Data comes from the Nationwide House Price Index.

## Data

Data can be found in the `data/data.csv` file. See datapackage.json for
source info.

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

## Preparation

Process is recorded and automated in a Python script:

```bash
pip install -r scripts/requirements.txt
python scripts/process.py download
python scripts/process.py process
```

## License

This Data Package is licensed by its maintainers under the [Public Domain Dedication and License (PDDL)](http://opendatacommons.org/licenses/pddl/1.0/).
