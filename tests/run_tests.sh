#!/usr/bin/env bash
# Runs the normalizer on fake broker files and checks the output.
set -euo pipefail
cd "$(dirname "$0")"
out="$(mktemp)"
python3 ../scripts/normalize_holdings.py --broker Zerodha --market India fixtures/zerodha_style.xlsx --out "$out" >/dev/null
python3 ../scripts/normalize_holdings.py --broker Groww --market India fixtures/groww_style.xlsx --out "$out" --append >/dev/null
python3 ../scripts/normalize_holdings.py --broker DemoUS --market US fixtures/us_style.csv --out "$out" --append >/dev/null
python3 - "$out" <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
assert len(rows) == 5, rows
by = {r["ticker"]: r for r in rows}
assert by["HDFCBANK"]["quantity"] == "10" and by["HDFCBANK"]["avg_cost"] == "1650.5"
assert by["TCS"]["avg_cost"] == "3400", "comma number and -EQ suffix"
assert by["MSFT"]["avg_cost"] == "410", "avg from cost basis / qty"
assert by["MSFT"]["currency"] == "USD"
assert "set the real ticker" in by["INFOSYS LTD"]["notes"]
assert not any("AB1234" in v or "XXXXX0000X" in v for r in rows for v in r.values()), "private data leaked"
print("all normalizer tests passed")
PY
rm -f "$out"
