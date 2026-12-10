"""Regression checks: run with python -m unittest discover -s scripts."""
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import process


class ProcessTests(unittest.TestCase):
    def build(self, values):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'source.xlsx'
            output = Path(tmp) / 'data.csv'
            rows = [[None] * 13 for _ in range(6)]
            rows.append(['Q3 2015', None, *values])
            pd.DataFrame(rows).to_excel(source, index=False)
            with patch.object(process, 'nationwide_archive_fp', source), patch.object(process, 'nationwide_data_fp', output):
                process.Parser().process()
            with output.open() as handle:
                return list(csv.DictReader(handle))[0]

    def test_discontinued_and_blank_prices_are_missing(self):
        row = self.build([195732.5487, 0, None, 202250.1696, None, None,
                          'Series discontinued', None, None, None, None])
        self.assertEqual(row['Price (Modern)'], '')
        self.assertEqual(row['Price (Older)'], '')
        self.assertEqual(row['Change (All)'], '0.0')
        self.assertEqual(row['Price (All)'], '195733.0')
        self.assertEqual(row['Price (New)'], '202250.0')

    def test_unexpected_text_fails_closed(self):
        with self.assertRaisesRegex(ValueError, 'Unexpected nonnumeric'):
            self.build(['unexpected source note', 0, None, 202250, None,
                        None, None, None, None, None, None])


if __name__ == '__main__':
    unittest.main()
