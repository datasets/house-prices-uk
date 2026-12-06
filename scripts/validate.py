#!/usr/bin/env python3
"""Fail closed: check data/data.csv before the workflow commits it.

Checks every resource in datapackage.json:
  - the file exists, has no BOM and no HTML / error-page text
  - it parses as CSV and its header equals the schema's field names
  - every row has the right number of fields
  - Date is YYYY-MM-01 and Price (All) is a positive number
  - the row count is at least MIN_ROWS and at least FLOOR of the row
    count in the baseline git ref (default HEAD, the last committed data)
  - Date values are unique and no more than MAX_REMOVED of the baseline's
    dates have disappeared, and the latest baseline date is still present
  - each column keeps at least FLOOR of its baseline's non-empty, non-zero
    values (catches a series blanked or zeroed by a layout change)

Exits non-zero on any failure, so the workflow step goes red and nothing
is committed.

Modelled on github.com/datasets/language-codes scripts/validate.py.

usage: python3 scripts/validate.py [--root DIR] [--baseline-ref REF]
"""
import argparse
import csv
import io
import json
import re
import subprocess
import sys
from pathlib import Path

FLOOR = 0.9  # new row count must be >= 90% of the baseline's
MAX_REMOVED = 0.05  # at most 5% of the baseline's keys may disappear

# Absolute minimums, in case the baseline itself is bad (295 rows in 2026).
MIN_ROWS = {"data": 280}

# Text that means a server error page was saved as data.
BAD_CONTENT = re.compile(
    r"error code|<html|<!doctype|<body|cloudflare|access denied|too many requests|rate limit|page not found",
    re.IGNORECASE,
)

# Value must match when non-empty.
PATTERNS = {
    "Date": r"\d{4}-\d{2}-01",
}

# Fields that must be non-empty.
REQUIRED = {"data": ["Date", "Price (All)"]}

# Fields that must be a number > 0.
POSITIVE = {"data": ["Price (All)"]}

# Key field per resource: unique, and compared with the baseline.
KEYS = {"data": "Date"}


def baseline_text(ref, path, root):
    try:
        return subprocess.run(
            ["git", "show", f"{ref}:{path}"],
            capture_output=True, text=True, check=True, cwd=root,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


def data_rows(text):
    rows = list(csv.reader(io.StringIO(text)))
    return [r for r in rows[1:] if r]


def check_resource(res, root, ref):
    name, path = res["name"], res["path"]
    fields = [f["name"] for f in res["schema"]["fields"]]
    errors = []
    file = root / path
    if not file.is_file():
        return [f"{path}: missing"]
    text = file.read_text(encoding="utf-8")

    if "﻿" in text:
        errors.append(f"{path}: contains a byte order mark")
    m = BAD_CONTENT.search(text)
    if m:
        errors.append(f"{path}: looks like an error page (found {m.group(0)!r})")

    rows = list(csv.reader(io.StringIO(text)))
    if not rows or rows[0] != fields:
        errors.append(f"{path}: header {rows[0] if rows else None} != schema {fields}")
        return errors
    body = [r for r in rows[1:] if r]

    for i, row in enumerate(body, start=2):
        if len(row) != len(fields):
            errors.append(f"{path}:{i}: {len(row)} fields, expected {len(fields)}")
            continue
        rec = dict(zip(fields, row))
        for f in REQUIRED.get(name, []):
            if not rec[f].strip():
                errors.append(f"{path}:{i}: empty {f}")
        for f, pat in PATTERNS.items():
            if f in rec and rec[f] and not re.fullmatch(pat, rec[f]):
                errors.append(f"{path}:{i}: {f}={rec[f]!r} does not match {pat}")
        for f in POSITIVE.get(name, []):
            try:
                ok = float(rec[f]) > 0
            except ValueError:
                ok = False
            if not ok:
                errors.append(f"{path}:{i}: {f}={rec[f]!r} is not a positive number")
        if len(errors) > 20:
            errors.append(f"{path}: too many errors, stopping")
            return errors

    key = KEYS.get(name)
    keys = [dict(zip(fields, r)).get(key) for r in body] if key else []
    dups = sorted({k for k in keys if keys.count(k) > 1})
    if dups:
        errors.append(f"{path}: duplicate {key}: {dups[:10]}")

    n = len(body)
    minimum = MIN_ROWS.get(name, 1)
    if n < minimum:
        errors.append(f"{path}: {n} rows, minimum is {minimum}")
    base = baseline_text(ref, path, root) if ref else None
    if ref and base is None:
        errors.append(f"{path}: cannot read baseline {ref}:{path} (use --baseline-ref '' to skip)")
    if base is not None:
        b = len(data_rows(base))
        if n < FLOOR * b:
            errors.append(f"{path}: {n} rows, below {FLOOR:.0%} of {b} in {ref}")
        if key:
            bh = next(csv.reader(io.StringIO(base)), [])
            if key in bh:
                old = {r[bh.index(key)] for r in data_rows(base) if len(r) == len(bh)}
                removed = sorted(old - set(keys))
                if removed:
                    print(f"     {path}: {len(removed)} {key} removed since {ref}: {removed[:10]}")
                if old and len(removed) > MAX_REMOVED * len(old):
                    errors.append(f"{path}: {len(removed)} of {len(old)} {key} values removed since {ref}")
        # The series only grows: the latest committed quarter must still be there.
        old_dates = [r[0] for r in data_rows(base)]
        if old_dates and max(old_dates) not in keys:
            errors.append(f"{path}: latest baseline Date {max(old_dates)} is missing")
        # Each column must keep at least FLOOR of its non-zero values, so a
        # layout change that blanks or zeroes a series cannot slip through.
        brows = data_rows(base)
        for j, f in enumerate(fields):
            def filled(rs):
                return sum(1 for r in rs if len(r) > j and r[j].strip() not in ("", "0", "0.0"))
            was, now = filled(brows), filled(body)
            if was and now < FLOOR * was:
                errors.append(f"{path}: {f} has {now} non-empty values, below {FLOOR:.0%} of {was} in {ref}")
    else:
        b = "n/a"

    print(f"{'FAIL' if errors else 'ok  '} {path}: {n} rows (baseline {b})")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="directory holding datapackage.json and data/")
    ap.add_argument("--baseline-ref", default="HEAD", help="git ref to compare row counts against ('' to skip)")
    args = ap.parse_args()
    root = Path(args.root)
    pkg = json.loads((root / "datapackage.json").read_text(encoding="utf-8"))

    errors = []
    for res in pkg["resources"]:
        errors += check_resource(res, root, args.baseline_ref)
    if errors:
        print("\nValidation FAILED, not committing:", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        return 1
    print("Validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
