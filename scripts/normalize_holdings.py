"""Turn broker holdings exports (CSV or XLSX) into one clean holdings_import.csv.

Works offline. Nothing is uploaded anywhere. Personal ID columns (PAN, client ID,
demat / BO ID, account number, email, phone) are dropped automatically.

Usage:
  python3 scripts/normalize_holdings.py --broker Zerodha --market India  zerodha_holdings.xlsx
  python3 scripts/normalize_holdings.py --broker Vested  --market US --currency USD  positions.csv
  python3 scripts/normalize_holdings.py --append out.csv ...   (add to an existing output file)

Then paste the rows of holdings_import.csv into the 📥 Holdings tab (columns B to P),
or give holdings_import.csv to your AI with the prompt in AI_INSTRUCTIONS.md.

The script finds the header row by itself and matches column names it knows
(see SYNONYMS). If your broker uses a name it does not know, it stops and tells
you which column to rename. It never guesses a number.
"""
import argparse
import csv
import os
import re
import sys

OUT_COLS = ["broker", "market", "asset_type", "ticker", "exchange", "name", "quantity", "avg_cost",
            "currency", "sector", "theme", "manual_price", "first_buy_date", "isin", "notes"]

# Lower-case, punctuation-free header names seen in broker exports.
# Add new ones here (and send a pull request) when a broker changes its format.
SYNONYMS = {
    "ticker": ["symbol", "trading symbol", "tradingsymbol", "instrument", "scrip", "scrip code", "scrip name",
               "stock symbol", "ticker", "nse symbol", "bse code", "security id", "stock"],
    "name": ["company name", "company", "stock name", "security name", "security", "name", "description",
             "scheme name", "scheme", "instrument name", "fund name"],
    "quantity": ["quantity", "qty", "quantity available", "available qty", "net qty", "total quantity",
                 "units", "balance units", "shares", "no of shares", "holding qty", "current qty",
                 "free quantity", "total qty", "quantity long", "position"],
    "avg_cost": ["average price", "avg price", "avg cost", "average cost", "avg buy price", "buy avg",
                 "average buy price", "buy average", "avg cost price", "cost price", "avg trade price",
                 "average cost basis", "cost basis per share", "avg nav", "purchase nav", "average nav",
                 "avg rate", "buy price"],
    "invested": ["invested value", "invested", "buy value", "total cost", "cost basis", "cost value",
                 "invested amount", "amount invested", "purchase value", "investment value"],
    "isin": ["isin", "isin code"],
    "exchange": ["exchange", "exch", "listing exchange"],
    "sector": ["sector", "industry"],
    "currency": ["currency", "ccy"],
    "first_buy_date": ["first buy date", "buy date", "purchase date", "date acquired", "acquisition date"],
}
# Columns that must never leave the user's computer.
PRIVATE = re.compile(r"\b(pan|client\s*id|client\s*code|ucc|demat|bo\s*id|dp\s*id|account\s*(no|number)|"
                     r"e-?mail|phone|mobile|address|dob|date of birth)\b", re.I)
SKIP_ROW = re.compile(r"^(total|grand total|sub ?total|summary|disclaimer|note)\b", re.I)


def clean(h):
    return re.sub(r"[^a-z0-9 ]", " ", str(h or "").lower()).strip().replace("  ", " ")


def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(",", "").replace("₹", "").replace("$", "").replace("£", "")
    if s in ("", "-", "--", "NA", "N/A"):
        return None
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    try:
        return float(s)
    except ValueError:
        return None


def read_rows(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xlsm"):
        from openpyxl import load_workbook
        wb = load_workbook(path, data_only=True, read_only=True)
        rows = []
        for ws in wb.worksheets:   # use the sheet with the most rows
            r = [list(x) for x in ws.iter_rows(values_only=True)]
            if len(r) > len(rows):
                rows = r
        return rows
    if ext == ".xls":
        sys.exit(f"{path}: old .xls format. Open it and 'Save as' .xlsx or .csv first.")
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(4096)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        return [row for row in csv.reader(fh, dialect)]


def find_header(rows):
    best, best_i = 0, None
    for i, row in enumerate(rows[:60]):
        cells = [clean(c) for c in row]
        score = sum(1 for key in ("ticker", "name", "quantity", "avg_cost", "invested", "isin")
                    if any(c in SYNONYMS[key] for c in cells))
        if score > best:
            best, best_i = score, i
    if best_i is None or best < 2:
        sys.exit("Could not find a header row with at least a symbol/name and a quantity column. "
                 "Open the file and check it is the HOLDINGS report, not a P&L or ledger.")
    return best_i


def map_columns(header):
    cells = [clean(c) for c in header]
    found = {}
    for key, names in SYNONYMS.items():
        for name in names:            # synonym order = priority
            if name in cells:
                found[key] = cells.index(name)
                break
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--broker", required=True, help="Broker name to write in the Broker column")
    ap.add_argument("--market", required=True, choices=["India", "US", "UK", "Other"])
    ap.add_argument("--currency", help="Currency if the file has none (default INR for India, USD for US)")
    ap.add_argument("--exchange", help="Default exchange if the file has none (default NSE for India)")
    ap.add_argument("--asset-type", default="Stock", help="Stock, ETF, Mutual fund... (default Stock)")
    ap.add_argument("--out", default="holdings_import.csv")
    ap.add_argument("--append", action="store_true", help="Add to --out instead of replacing it")
    a = ap.parse_args()

    cur = a.currency or {"India": "INR", "US": "USD", "UK": "GBP"}.get(a.market, "")
    exch = a.exchange or ("NSE" if a.market == "India" else "")
    out_rows, dropped_private = [], set()
    for path in a.files:
        rows = read_rows(path)
        hi = find_header(rows)
        header = rows[hi]
        cols = map_columns(header)
        for c in header:
            if c and PRIVATE.search(str(c)):
                dropped_private.add(str(c).strip())
        if "quantity" not in cols:
            sys.exit(f"{path}: no quantity column found. Headers seen: {header}. "
                     f"Rename the quantity column to 'Quantity' and run again.")
        if "ticker" not in cols and "name" not in cols and "isin" not in cols:
            sys.exit(f"{path}: no symbol, name or ISIN column found. Headers seen: {header}")
        if "avg_cost" not in cols and "invested" not in cols:
            sys.exit(f"{path}: no average price or invested value column. Headers seen: {header}")
        n = 0
        for row in rows[hi + 1:]:
            get = lambda k: row[cols[k]] if k in cols and cols[k] < len(row) else None
            first = str(row[0] if row else "").strip()
            if not any(str(x or "").strip() for x in row) or SKIP_ROW.match(first):
                continue
            qty = num(get("quantity"))
            if not qty or qty <= 0:
                continue
            avg = num(get("avg_cost"))
            if avg is None and num(get("invested")) is not None:
                avg = num(get("invested")) / qty
            ticker = str(get("ticker") or "").strip().upper()
            ticker = re.sub(r"-(EQ|BE|BZ|SM|ST)$", "", ticker)      # NSE series suffixes
            name = str(get("name") or "").strip()
            ex = str(get("exchange") or exch).strip().upper()
            if ex in ("NYSE ARCA", "ARCA"):
                ex = "NYSEARCA"
            out_rows.append({
                "broker": a.broker, "market": a.market, "asset_type": a.asset_type,
                "ticker": ticker or name.upper(), "exchange": ex, "name": name or ticker,
                "quantity": f"{qty:g}", "avg_cost": "" if avg is None else f"{avg:.6g}",
                "currency": str(get("currency") or cur).strip().upper(),
                "sector": str(get("sector") or "").strip(), "theme": "", "manual_price": "",
                "first_buy_date": str(get("first_buy_date") or "").strip()[:10],
                "isin": str(get("isin") or "").strip().upper(),
                "notes": f"from {os.path.basename(path)}" + ("" if ticker else "; ⚠️ set the real ticker"),
            })
            n += 1
        print(f"{path}: {n} holdings read (header on row {hi + 1}, columns: "
              f"{', '.join(k + '=' + str(header[v]) for k, v in cols.items())})")

    mode = "a" if a.append and os.path.exists(a.out) else "w"
    with open(a.out, mode, newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, OUT_COLS)
        if mode == "w":
            w.writeheader()
        w.writerows(out_rows)
    print(f"Wrote {len(out_rows)} rows to {a.out}")
    if dropped_private:
        print("Dropped private columns (never copied): " + ", ".join(sorted(dropped_private)))
    no_tk = [r["name"] for r in out_rows if "set the real ticker" in r["notes"]]
    if no_tk:
        print("⚠️  File has no symbol column. Replace the Ticker for these with the NSE symbol or US ticker "
              "(an AI can do this from the ISIN): " + ", ".join(no_tk))
    missing = [r["ticker"] for r in out_rows if not r["avg_cost"]]
    if missing:
        print("⚠️  No average cost for: " + ", ".join(missing) + ". Fill these in by hand.")
    print("Next: fill Sector and Theme, check tickers (NSE symbol or US ticker), then paste into 📥 Holdings.")


if __name__ == "__main__":
    main()
