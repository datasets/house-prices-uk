"""Build data/ukhpi.csv: monthly average house prices for the UK and its four nations from HM Land Registry's
UK House Price Index (UKHPI), with monthly and annual change.
    python3 scripts/ukhpi.py        (standard library only)

Finds the newest "UK House Price Index: data downloads <Month> <Year>" page through the GOV.UK Content API
(trying the last six months), downloads its "Average-prices-YYYY-MM.csv" and keeps the five national series.
Records the file's URL and SHA-256 in archive/ukhpi-source.json (the 7 MB source file is not stored).
Stops if the page or file is missing, a region has fewer than 600 months, or a value is not a number.
"""
import csv, datetime, hashlib, io, json, pathlib, re, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
API = "https://www.gov.uk/api/content/government/statistical-data-sets/uk-house-price-index-data-downloads-{}"
REGIONS = ["United Kingdom", "England", "Scotland", "Wales", "Northern Ireland"]


def fail(msg):
    raise SystemExit(f"ukhpi: {msg}")


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
        return r.read()


def latest_csv_url():
    today = datetime.date.today()
    for back in range(6):
        y, m = divmod(today.year * 12 + today.month - 1 - back, 12)
        month = datetime.date(y, m + 1, 1)
        try:
            page = json.loads(get(API.format(month.strftime("%B-%Y").lower())))
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                continue
            raise
        urls = re.findall(r"https://publicdata\.landregistry\.gov\.uk/[^\"\s<>]*/Average-prices-\d{4}-\d{2}\.csv", page["details"]["body"])
        if urls:
            return urls[0], page.get("public_updated_at", "")
    fail("no UKHPI data downloads page in the last six months")


def num(v, kind):
    if v in ("", None):
        return ""
    try:
        f = float(v)
    except ValueError:
        fail(f"not a number: {v!r}")
    return str(round(f)) if kind == "price" else f"{f:.1f}"


url, published = latest_csv_url()
body = get(url)
rows = [r for r in csv.DictReader(io.StringIO(body.decode("utf-8-sig"))) if r["Region_Name"] in REGIONS]
out = [{"date": r["Date"], "region": r["Region_Name"], "average_price": num(r["Average_Price"], "price"),
        "monthly_change": num(r["Monthly_Change"], "pct"), "annual_change": num(r["Annual_Change"], "pct"),
        "average_price_sa": num(r["Average_Price_SA"], "price")} for r in rows]
for reg in REGIONS:
    n = sum(1 for r in out if r["region"] == reg)
    if n < 600:
        fail(f"{reg}: only {n} months")
if len({(r["date"], r["region"]) for r in out}) != len(out):
    fail("repeated date and region")
out.sort(key=lambda r: (r["date"], REGIONS.index(r["region"])))
with open(ROOT / "data" / "ukhpi.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
(ROOT / "archive" / "ukhpi-source.json").write_text(json.dumps({"url": url, "page_updated": published, "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)}, indent=2) + "\n")
print(f"data/ukhpi.csv: {len(out)} rows, {out[0]['date']} to {out[-1]['date']} from {url}")
