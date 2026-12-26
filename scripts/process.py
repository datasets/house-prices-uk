import http.client
import logging
import os
import time
import urllib.error
import urllib.request
import pandas as pd
import argparse

logger = logging.getLogger(__name__)

nationwide_archive_fp = 'archive/nationwide.xls'
nationwide_data_fp = 'data/data.csv'

# Nationwide "UK house price since 1952" (quarterly, xlsx), listed at
# https://www.nationwide.co.uk/media/hpi/resources
SOURCE_URL = 'https://www.nationwide.co.uk/media/hpi/download/uk-house-price-since-1952'
USER_AGENT = 'datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)'
ATTEMPTS = 5
RETRY_CODES = {429, 500, 502, 503, 504}

class Parser:

    def download(self):
        """Download the data to the archive (cache).

        Fails closed: raises on HTTP errors (after retries with backoff) and
        if the response is not an Excel file, so an error page is never saved.
        """
        body = None
        for attempt in range(1, ATTEMPTS + 1):
            try:
                req = urllib.request.Request(SOURCE_URL, headers={'User-Agent': USER_AGENT})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    ctype = resp.headers.get('Content-Type', '')
                    body = resp.read()
                break
            except urllib.error.HTTPError as e:
                if e.code not in RETRY_CODES or attempt == ATTEMPTS:
                    raise
                err = e
            except (urllib.error.URLError, TimeoutError, http.client.IncompleteRead, ConnectionError) as e:
                if attempt == ATTEMPTS:
                    raise
                err = e
            wait = 30 * 2 ** (attempt - 1)
            logger.warning('Download failed (%s), retrying in %ss', err, wait)
            time.sleep(wait)

        # xlsx is a zip file; anything else (HTML error page, empty body) is bad.
        if 'html' in ctype.lower() or not body.startswith(b'PK') or len(body) < 10_000:
            raise SystemExit(f'Download from {SOURCE_URL} is not an xlsx file '
                             f'(content-type {ctype!r}, {len(body)} bytes)')
        tmp = nationwide_archive_fp + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(body)
        os.replace(tmp, nationwide_archive_fp)
        logger.info('Data downloaded to: %s (%s bytes)', nationwide_archive_fp, len(body))

    def process(self):
        """Extract data from archive to output data file"""
        logger.info('Extracting data from XLS')

        df = pd.read_excel(nationwide_archive_fp, sheet_name=0, header=None)
        # Data rows start with a quarter such as 'Q4 1952'; a fixed row offset once cut off the first one.
        df = df[df[0].astype(str).str.strip().str.match(r'Q[1-4] \d{4}$')]
        if df.empty:
            raise ValueError('No quarterly rows found: the workbook layout has changed')

        def fix_date(indate):
            """Convert quarter-year format to a date."""
            q, year = indate.split()
            return f"{int(year)}-{(int(q[1]) - 1) * 3 + 2:02d}-01"

        def fixup(series, decplaces=0):
            """Convert values to desired decimal places or integers."""
            values = []
            for x in series:
                if pd.isna(x) or (isinstance(x, str) and x.strip() in ('', 'Series discontinued')):
                    values.append(None)
                elif isinstance(x, (int, float)):
                    values.append(round(float(x), decplaces))
                else:
                    raise ValueError(f'Unexpected nonnumeric source cell: {x!r}')
            return values

        # Data extraction - assuming specific columns exist; adjust indices if necessary
        data = {
            'Date': [fix_date(x) for x in df.iloc[:, 0]],
            'Price (All)': fixup(df.iloc[:, 2]),
            'Change (All)': fixup(df.iloc[:, 3], 1),
            'Price (New)': fixup(df.iloc[:, 5]),
            'Change (New)': fixup(df.iloc[:, 6], 1),
            'Price (Modern)': fixup(df.iloc[:, 8]),
            'Change (Modern)': fixup(df.iloc[:, 9], 1),
            'Price (Older)': fixup(df.iloc[:, 11]),
            'Change (Older)': fixup(df.iloc[:, 12], 1)
        }

        # Create DataFrame and write to CSV
        output_df = pd.DataFrame(data)
        output_df.to_csv(nationwide_data_fp, index=False)
        logger.info('Data successfully extracted to: %s', nationwide_data_fp)

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description="Process UK House Price data")
    parser.add_argument("action", choices=['download', 'process'], help="Action to perform")
    args = parser.parse_args()

    p = Parser()
    action = args.action
    if hasattr(p, action):
        getattr(p, action)()
    else:
        parser.print_help()
    if action == 'process':
        # HM Land Registry's UK House Price Index (data/ukhpi.csv) is built by its own script.
        import subprocess, sys
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'ukhpi.py')], check=True)
