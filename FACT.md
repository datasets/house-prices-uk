# Fact sheet (for the fact check; excluded from DataHub sync)

```sh
python3 - <<'PY'
import csv
r=list(csv.DictReader(open('data/ukhpi.csv')))
for reg in ('United Kingdom','England','Scotland','Wales','Northern Ireland'):
    s=[x for x in r if x['region']==reg]; print(reg, len(s), s[0]['date'], s[-1])
print([x for x in r if x['region']=='United Kingdom' and x['date']=='2026-08-01'])
PY
```

Expected: 3,515 rows, April 1968 to October 2026. October 2026: England 292,415; Wales 217,440; Northern Ireland 207,272; Scotland 199,316; UK 272,566. UK August 2026 274,460 vs Nationwide Q3 2026 (row 2026-08-01) 276,157. Monthly (non-repeating) values from Jan 1995 (England, Wales), Jan 2002 (UK, Scotland); Northern Ireland monthly only from Jan 2002 to Dec 2004, quarterly otherwise. England/Scotland 292,415/199,316 = 1.47 ("half as much again"). Seasonally adjusted from 2005.
