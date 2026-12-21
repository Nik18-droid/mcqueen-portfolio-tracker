"""Check a tracker .xlsx file for anything that could send data out.

Usage: python3 scripts/verify_file_safety.py template/Portfolio-Tracker-Template.xlsx

It opens the file as a zip (an .xlsx is a zip of XML files) and looks for:
macros (VBA), external workbook links, data connections, web queries, embedded
objects and add-ins. It also lists every function that reaches the internet,
so you can see they only FETCH public data (prices, FX, public news headlines).
Nothing is uploaded: this script makes no network calls.
"""
import re
import sys
import zipfile

RISKY_PARTS = {
    "vbaProject.bin": "macros (VBA code)",
    "externalLinks/": "links to other workbooks",
    "connections.xml": "data connections",
    "queryTables/": "web or database queries",
    "embeddings/": "embedded files or objects",
    "activeX/": "ActiveX controls",
    "webextensions/": "Office add-ins",
    "customUI/": "custom ribbon code",
}
FETCHERS = ["GOOGLEFINANCE", "IMPORTFEED", "IMPORTXML", "IMPORTHTML", "IMPORTDATA", "IMPORTRANGE", "WEBSERVICE",
            "IMAGE"]
ALLOWED = {"GOOGLEFINANCE", "IMPORTFEED", "IMPORTDATA (fixed AMFI address only)"}
# IMPORTDATA is allowed only with a fixed public address typed in full: nothing from your cells can ride along.
SAFE_IMPORTDATA_URLS = {"https://www.amfiindia.com/spages/NAVAll.txt"}
Q = r'(?:&quot;|")+'


def main(path):
    problems = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        for part, why in RISKY_PARTS.items():
            if any(part in n for n in names):
                problems.append(f"contains {why} ({part})")
        found = {}
        for n in names:
            if n.startswith("xl/worksheets/") and n.endswith(".xml"):
                xml = z.read(n).decode("utf-8", "replace")
                for f in FETCHERS:
                    c = len(re.findall(rf"\b{f}\(", xml))
                    if c:
                        found[f] = found.get(f, 0) + c
                for url in set(re.findall(r'IMPORT\w+\((?:&quot;|")+(https?://[^"&]+)', xml)):
                    print(f"   feed URL: {url}")
                calls = len(re.findall(r"\bIMPORTDATA\(", xml))
                fixed = re.findall(rf"\bIMPORTDATA\({Q}(https?://[^\"&]+){Q}\s*[,)]", xml)
                if calls:
                    bad = calls - sum(1 for u in fixed if u in SAFE_IMPORTDATA_URLS)
                    if bad:
                        problems.append(f"{bad} IMPORTDATA call(s) in {n} use an address that is not the fixed AMFI NAV file")
                    else:
                        k = "IMPORTDATA (fixed AMFI address only)"
                        found[k] = found.get(k, 0) + found.pop("IMPORTDATA", 0)
    for f, c in sorted(found.items()):
        print(f"   {f}: {c} formulas" + ("" if f in ALLOWED else "   ⚠️ not expected"))
        if f not in ALLOWED:
            problems.append(f"uses {f}, which can send cell values to a website")
    if problems:
        print("❌ NOT SAFE: " + "; ".join(problems))
        sys.exit(1)
    print("✅ SAFE: no macros, no external links, no data connections, no add-ins. "
          "Live formulas only fetch public prices, FX rates, fund NAVs and news headlines.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
