"""Build the Portfolio Tracker template (template/Portfolio-Tracker-Template.xlsx).

Open the result in Google Sheets (File > Import, or upload to Drive and
"Open with Google Sheets"). Live prices use GOOGLEFINANCE, so they work in
Google Sheets only. Excel opens the file but shows errors in live-price cells.

Run:  python3 scripts/build_template.py            (empty template)
      python3 scripts/build_template.py --sample   (with fake demo data)
"""
import csv
import datetime
import os
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST, LAST = 6, 205          # holdings data rows (200 rows)
CFIRST, CLAST = 6, 35         # cash rows
WFIRST, WLAST = 6, 105        # watchlist rows
JFIRST, JLAST = 17, 216       # journal rows
LFIRST, LLAST = 6, 105        # fund look-through rows
AMFI = "https://www.amfiindia.com/spages/NAVAll.txt"   # free daily NAV file for every Indian mutual fund

PURPLE = "4B2683"
INK = "1F1F24"
GREY = "F2F2F5"
LIGHT = "EDE6F7"
WHITE = "FFFFFF"

def fill(hex_):
    return PatternFill("solid", start_color=hex_, end_color=hex_)

thin = Side(style="thin", color="DDDDDD")
BOX = Border(bottom=thin)

def title(ws, text, sub, width_cols):
    ws["B1"] = text
    ws["B1"].font = Font(bold=True, size=18, color=WHITE)
    ws["B2"] = sub
    ws["B2"].font = Font(italic=True, size=10, color=PURPLE)
    ws["B2"].alignment = Alignment(wrap_text=True, vertical="center")
    for c in range(2, width_cols + 2):
        ws.cell(row=1, column=c).fill = fill(PURPLE)
    ws.merge_cells(start_row=1, start_column=2, end_row=1, end_column=width_cols + 1)
    ws.merge_cells(start_row=2, start_column=2, end_row=2, end_column=width_cols + 1)
    ws.row_dimensions[1].height = 34
    ws.row_dimensions[2].height = 34
    ws.column_dimensions["A"].width = 2
    ws.sheet_view.showGridLines = False

def header_row(ws, row, headers, start_col=2, input_cols=None, calc_fill=GREY):
    for i, h in enumerate(headers):
        c = ws.cell(row=row, column=start_col + i, value=h)
        c.font = Font(bold=True, color=WHITE, size=10)
        c.fill = fill(INK)
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 42

def section(ws, cell, text, span=6):
    ws[cell] = text
    ws[cell].font = Font(bold=True, size=11, color=PURPLE)
    r = ws[cell].row
    c0 = ws[cell].column
    for c in range(c0, c0 + span):
        ws.cell(row=r, column=c).fill = fill(LIGHT)

def widths(ws, mapping):
    for col, w in mapping.items():
        ws.column_dimensions[col].width = w

# ---------------------------------------------------------------- workbook
wb = Workbook()

# ================================================================ READ ME
rm = wb.active
rm.title = "📜 Read Me First"
title(rm, "📜 READ ME FIRST: McQueen Portfolio Tracker",
      "Every person and every AI reads this tab before touching anything else. Full guide: README.md and AI_INSTRUCTIONS.md in the GitHub repo.", 3)
widths(rm, {"B": 6, "C": 34, "D": 110})
lines = [
    ("A.", "WHAT THIS IS", ""),
    ("A1", "Purpose", "One live tracker for all your Indian investments, plus US stocks bought through Indian sub-brokers (INDmoney, Vested and others), in one currency."),
    ("A2", "You type", "Only the WHITE columns: the 📥 Holdings tab, the 💵 Cash tab and the ⚙️ Settings tab. Grey columns are formulas. Never type in them."),
    ("A3", "Live data", "Prices, 52-week range, day change and currency rates come from Google Finance and refresh by themselves. This is a Google Sheets tool: live prices do not work in Excel. Prices can lag by up to 20 minutes."),
    ("A4", "Mutual funds (India)", "Live too: put the fund's ISIN in the ISIN column and the NAV comes from AMFI's free daily file (updates once a day, after the market). No ISIN = type the NAV in 'Manual price'."),
    ("A5", "Not covered by live prices", "Unlisted shares, bonds, FDs, some SME stocks and some crypto. Type the price in the 'Manual price' column."),
    ("P.", "🔒 PRIVACY: WHO CAN SEE THIS SHEET?", ""),
    ("P1", "Only you", "This copy lives in YOUR Google Drive, under your Google login. It is private unless you press Share."),
    ("P2", "Not the template owner", "Your copy is a new file owned by you, with no link back to the original. The repository owner cannot see it."),
    ("P3", "Nothing is sent out", "No scripts, no macros, no add-ins. GOOGLEFINANCE and IMPORTFEED only FETCH public prices, currency rates and headlines. Your quantities and amounts never leave this sheet."),
    ("P4", "Keep it safe", "Turn on 2-step verification for your Google account. Never share this sheet as Editor. Never share broker passwords or OTPs with anyone, including an AI."),
    ("0.", "TRY IT IN 2 MINUTES (no broker reports needed)", ""),
    ("01", "Try first", "Type 3 holdings in 📥 Holdings (Broker, Market, Asset type, Ticker, Exchange, Quantity, Avg cost, Currency), or paste rows from examples/sample_holdings.csv in the repo. The 📊 Dashboard fills in by itself."),
    ("02", "Then go real", "Happy with it? Clear the rows and load your real holdings with the steps below."),
    ("B.", "HOW TO FILL IT WITH YOUR REAL HOLDINGS (10 MINUTES)", ""),
    ("B1", "Step 1", "Download the holdings report from each broker. Exact clicks per broker: docs/brokers in the GitHub repo."),
    ("B2", "Step 2", "Give this sheet (or the import CSV) plus your reports to any AI, with the prompt in AI_INSTRUCTIONS.md. Or run scripts/normalize_holdings.py yourself, fully offline."),
    ("B3", "Step 3", "Paste or let the AI write rows into 📥 Holdings. One row per stock per broker. Same stock in two brokers = two rows."),
    ("B4", "Step 4", "Type each broker's cash in 💵 Cash. Check the ✅ Checks panel on the 📊 Dashboard: every line must be green."),
    ("B5", "Step 5", "Log the sync in 🧾 Sync Log (date, source file, rows, checks passed)."),
    ("C.", "SAFETY RULES (FOR EVERY AI)", ""),
    ("C1", "Zero execution", "An AI using this sheet NEVER places, changes or cancels a trade, and never asks for broker passwords, OTPs or PINs. The human trades manually."),
    ("C2", "Privacy", "Delete PAN, client ID, demat/BO ID, account numbers, phone, email and address from reports BEFORE sharing them with any AI. This sheet never needs them."),
    ("C3", "Write scope", "AI may write only to: 📥 Holdings, 💵 Cash, 🔍 Look-Through, 👀 Watchlist, 📰 News, 📓 Decision Journal, 🧾 Sync Log. ⚙️ Settings and this tab change only with the owner's approval."),
    ("C4", "Honesty", "Every number dated and sourced. Fact, estimate and opinion labelled. No single price target. No guessing missing data: leave it blank and say so."),
    ("D.", "INVESTING GUARDRAILS (edit the numbers in ⚙️ Settings)", ""),
    ("D1", "One stock", "Max 5% of total wealth (2 to 3% for IPOs, small caps and binary events)."),
    ("D2", "One theme", "Max 30% of holdings value. A theme = holdings one headline moves together (for example AI chips). Theme Radar counts the Theme labels you type, plus fund look-through rows (🔍 Look-Through tab). 'Core' (broad index or flexi cap funds) is left out of the cap."),
    ("D3", "One sector", "Max 35% of invested money."),
    ("D4", "Gold + silver", "Under 10%. Cash buffer 10 to 15% in volatile markets, deployed in stages."),
    ("D5", "Loss limit", "Total return -10% = AMBER (no new single-stock buys). -15% = RED (full review)."),
    ("D6", "Benchmark", "Behind the blended index by more than 5 points over 12 months: move new money to index funds until the gap closes."),
    ("D7", "Trim rules", "Consider trimming at +20% and +50% gains. Every holding has a written thesis-break line in the 📓 Journal."),
    ("E.", "THE 11 SAFE GATES (for any buy idea)", ""),
    ("E1", "Hard gates", "G2 Earnings quality, G4 Balance sheet and valuation, G5 Leadership and governance. Any FAIL = AVOID new money."),
    ("E2", "Soft gates", "G1 Business, G3 Growth, G6 Value chain, G7 Macro, G8 Event risk, G9 Sentiment. Scored out of 10."),
    ("E3", "Timing gate", "G10 Momentum: buy only when the trend turns (close above 20 then 50 DMA, RSI above 50)."),
    ("E4", "Risk box", "G11: size, staged entry, stop, targets, tax, thesis-break. Full method: skills/portfolio-gates/SKILL.md."),
    ("F.", "DISCLAIMER", ""),
    ("F1", "Not advice", "Educational tool. Not investment, tax or legal advice. Not SEBI or SEC registered. Data can be wrong or late. You make every decision."),
]
r = 4
for code, a, b in lines:
    if b == "":
        rm.cell(row=r, column=2, value=f"{code} {a}")
        rm.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        rm.cell(row=r, column=2).font = Font(bold=True, color=WHITE)
        for c in range(2, 5):
            rm.cell(row=r, column=c).fill = fill(PURPLE)
    else:
        rm.cell(row=r, column=2, value=code).font = Font(bold=True, color=PURPLE)
        rm.cell(row=r, column=3, value=a).font = Font(bold=True)
        rm.cell(row=r, column=4, value=b).alignment = Alignment(wrap_text=True, vertical="top")
        for c in range(2, 5):
            rm.cell(row=r, column=c).border = BOX
    r += 1

# ================================================================ SETTINGS
st = wb.create_sheet("⚙️ Settings")
title(st, "⚙️ SETTINGS", "Change the white cells only. Everything else in the workbook reads from here.", 3)
widths(st, {"B": 40, "C": 26, "D": 70})
header_row(st, 4, ["Setting", "Value", "What it does"])
settings = [
    ("Base currency", "INR", "Everything is totalled in this currency. INR, USD, GBP, EUR, AED, SGD..."),
    ("Max one stock (% of total wealth)", 0.05, "Guardrail D1"),
    ("Max one theme (% of holdings value)", 0.30, "Guardrail D2 (Theme Radar)"),
    ("Max one sector (% of invested)", 0.35, "Guardrail D3"),
    ("Max gold + silver (% of total)", 0.10, "Guardrail D4"),
    ("Cash buffer minimum (% of total)", 0.10, "Guardrail D4"),
    ("Cash buffer maximum (% of total)", 0.15, "Above this, cash is idle: deploy in stages"),
    ("Loss limit AMBER (total return)", -0.10, "Guardrail D5"),
    ("Loss limit RED (total return)", -0.15, "Guardrail D5"),
    ("Benchmark 1 symbol", "INDEXNSE:NIFTY_50", "GOOGLEFINANCE symbol"),
    ("Benchmark 1 weight", 0.5, "Share of the blended benchmark"),
    ("Benchmark 2 symbol", "INDEXSP:.INX", "S&P 500"),
    ("Benchmark 2 currency", "USD", "Benchmark 2 is converted to base currency"),
    ("Baseline date (start of tracking)", "", "Type the date you start, e.g. 2026-12-19"),
    ("Baseline benchmark 1 level", "", "Value of benchmark 1 on the baseline date"),
    ("Baseline benchmark 2 level", "", "Value of benchmark 2 on the baseline date"),
    ("Baseline USD/base FX", "", "Rate on the baseline date"),
    ("Baseline portfolio return", "", "Dashboard total return on the baseline date"),
    ("Owner (optional, first name only)", "", "Never put PAN, account numbers or email here"),
]
for i, (k, v, d) in enumerate(settings):
    rr = 5 + i
    st.cell(row=rr, column=2, value=k).font = Font(bold=True)
    c = st.cell(row=rr, column=3, value=v)
    if isinstance(v, float):
        c.number_format = "0%"
    st.cell(row=rr, column=4, value=d).font = Font(color="666666", size=9)
    for cc in range(2, 5):
        st.cell(row=rr, column=cc).border = BOX
# named cells (as plain refs used below)
S = {
    "base": "'⚙️ Settings'!$C$5", "stock": "'⚙️ Settings'!$C$6", "theme": "'⚙️ Settings'!$C$7",
    "sector": "'⚙️ Settings'!$C$8", "gold": "'⚙️ Settings'!$C$9", "cmin": "'⚙️ Settings'!$C$10",
    "cmax": "'⚙️ Settings'!$C$11", "amber": "'⚙️ Settings'!$C$12", "red": "'⚙️ Settings'!$C$13",
    "b1": "'⚙️ Settings'!$C$14", "b1w": "'⚙️ Settings'!$C$15", "b2": "'⚙️ Settings'!$C$16",
    "b2cur": "'⚙️ Settings'!$C$17", "b1base": "'⚙️ Settings'!$C$19", "b2base": "'⚙️ Settings'!$C$20",
    "fxbase": "'⚙️ Settings'!$C$21", "retbase": "'⚙️ Settings'!$C$22",
}
st.cell(row=26, column=2, value="Lists used by dropdowns").font = Font(bold=True, color=PURPLE)
lists = {
    "B": ("Markets", ["India", "US", "UK", "Other"]),
    "C": ("Asset types", ["Stock", "ETF", "Mutual fund", "Gold/Silver", "Bond", "REIT/InvIT", "Crypto", "Other"]),
    "D": ("Exchanges", ["NSE", "BSE", "NASDAQ", "NYSE", "NYSEARCA", "NYSEAMERICAN", "LSE", "OTHER"]),
    "E": ("Currencies", ["INR", "USD", "GBP", "EUR", "AED", "SGD"]),
}
for col, (name, vals) in lists.items():
    st[f"{col}27"] = name
    st[f"{col}27"].font = Font(bold=True)
    for j, v in enumerate(vals):
        st[f"{col}{28 + j}"] = v
widths(st, {"E": 14})

# ================================================================ HOLDINGS
h = wb.create_sheet("📥 Holdings")
title(h, "📥 HOLDINGS: one row per stock per broker",
      "Type or paste WHITE columns B to P only (or let your AI do it). GREY columns calculate by themselves. Mutual funds: fill the ISIN column for a live NAV.", 33)
inputs = ["Broker", "Market", "Asset type", "Ticker", "Exchange", "Name", "Quantity", "Avg cost (per unit, local)",
          "Currency", "Sector", "Theme", "Manual price (optional)", "First buy date (optional)", "ISIN (optional)", "Notes"]
calcs = ["Google symbol", "Price used", "Price source", "Value (local)", "Invested (local)", "P&L (local)", "Return %",
         "FX to base", "Value (base)", "Invested (base)", "P&L (base)", "Weight % of total", "Day change %",
         "52W low", "52W high", "% above 52W low", "Cap check", "Tax status", "News"]
header_row(h, 5, inputs + calcs)
h["B4"] = "✍️ YOU TYPE (white)"
h["B4"].font = Font(bold=True, color=PURPLE)
h[f"{get_column_letter(2 + len(inputs))}4"] = "🧮 FORMULAS (grey, do not type)"
h[f"{get_column_letter(2 + len(inputs))}4"].font = Font(bold=True, color="666666")
col = {name: get_column_letter(2 + i) for i, name in enumerate(inputs + calcs)}
B, MK, AT, TK, EX, NM, QT, AC, CU, SE, TH, MP, BD, IS, NT = [col[n] for n in inputs]
GS, PU, PS, VL, IV, PL, RT, FX, VB, IB, PB, WT, DC, LO, HI, AL, CC, TX, NW = [col[n] for n in calcs]
TOTAL = "'📊 Dashboard'!$D$6"
for rr in range(FIRST, LAST + 1):
    g = lambda c: f"{c}{rr}"
    blank = f'{g(TK)}=""'
    isfund = f'AND({g(AT)}="Mutual fund",{g(IS)}<>"")'
    nav = (f'LET(d,IMPORTDATA("{AMFI}",";"),r,IFERROR(MATCH({g(IS)},INDEX(d,0,2),0),MATCH({g(IS)},INDEX(d,0,3),0)),'
           f'w,INDEX(d,r,0),INDEX(w,1,COUNTA(w)-1))')
    f = {
        GS: f'=IF({blank},"",IF({g(EX)}="NSE","NSE:"&{g(TK)},IF({g(EX)}="BSE","BOM:"&{g(TK)},IF({g(EX)}="LSE","LON:"&{g(TK)},IF(OR({g(EX)}="",{g(EX)}="OTHER"),{g(TK)},{g(EX)}&":"&{g(TK)})))))',
        PU: f'=IF({blank},"",IF({g(MP)}<>"",{g(MP)},IF({isfund},IFERROR({nav},{g(AC)}),IFERROR(GOOGLEFINANCE({g(GS)},"price"),{g(AC)}))))',
        PS: (f'=IF({blank},"",IF({g(MP)}<>"","✍️ Manual",IF({isfund},IF(ISNUMBER(IFERROR({nav},"")),"🟢 Live NAV (AMFI, daily)","⏳ NAV loading from AMFI (or ISIN not found: check it, or add manual price)"),'
             f'IF(ISNUMBER(IFERROR(GOOGLEFINANCE({g(GS)},"price"),"")),"🟢 Live",IF({g(AT)}="Mutual fund","⚠️ Fund: add its ISIN for a live NAV","⚠️ Not found: using cost, add manual price")))))'),
        VL: f'=IF({blank},"",{g(QT)}*{g(PU)})',
        IV: f'=IF({blank},"",{g(QT)}*{g(AC)})',
        PL: f'=IF({blank},"",{g(VL)}-{g(IV)})',
        RT: f'=IF(OR({blank},N({g(IV)})=0),"",{g(PL)}/{g(IV)})',
        FX: f'=IF({blank},"",IF({g(CU)}={S["base"]},1,IFERROR(GOOGLEFINANCE("CURRENCY:"&{g(CU)}&{S["base"]}),"")))',
        VB: f'=IF(OR({blank},{g(FX)}=""),"",{g(VL)}*{g(FX)})',
        IB: f'=IF(OR({blank},{g(FX)}=""),"",{g(IV)}*{g(FX)})',
        PB: f'=IF(OR({blank},{g(FX)}=""),"",{g(VB)}-{g(IB)})',
        WT: f'=IF(OR({blank},N({TOTAL})=0,{g(VB)}=""),"",{g(VB)}/{TOTAL})',
        DC: f'=IF(OR({blank},{g(MP)}<>""),"",IFERROR(GOOGLEFINANCE({g(GS)},"changepct")/100,""))',
        LO: f'=IF(OR({blank},{g(MP)}<>""),"",IFERROR(GOOGLEFINANCE({g(GS)},"low52"),""))',
        HI: f'=IF(OR({blank},{g(MP)}<>""),"",IFERROR(GOOGLEFINANCE({g(GS)},"high52"),""))',
        AL: f'=IF(OR({blank},N({g(LO)})=0),"",{g(PU)}/{g(LO)}-1)',
        CC: f'=IF(OR({blank},{g(WT)}=""),"",IF({g(AT)}<>"Stock","⚪ Fund: cap n/a",IF(SUMIF(${TK}${FIRST}:${TK}${LAST},{g(TK)},${WT}${FIRST}:${WT}${LAST})>{S["stock"]},"🔴 Over stock cap","🟢 OK")))',
        TX: f'=IF(OR({blank},{g(BD)}=""),"",IF({g(MK)}="India",IF(TODAY()-{g(BD)}>365,"🟢 Long term","🟠 Short term, LT in "&(366-(TODAY()-{g(BD)}))&" days"),IF(TODAY()-{g(BD)}>730,"🟢 Long term (India resident: 24m rule)","🟠 Short term, LT in "&(731-(TODAY()-{g(BD)}))&" days")))',
        NW: f'=IF({blank},"",HYPERLINK("https://news.google.com/search?q="&ENCODEURL({g(NM)}&" "&{g(TK)}&" stock")&"&hl=en-IN","📰 News"))',
    }
    for c, formula in f.items():
        h[f"{c}{rr}"] = formula
    for c in [GS, PU, PS, VL, IV, PL, RT, FX, VB, IB, PB, WT, DC, LO, HI, AL, CC, TX, NW]:
        h[f"{c}{rr}"].fill = fill(GREY)
        h[f"{c}{rr}"].font = Font(size=10, color="333333")
    for c in [QT]:
        h[f"{c}{rr}"].number_format = "#,##0.#####"
    for c in [AC, MP, PU, VL, IV, PL, LO, HI]:
        h[f"{c}{rr}"].number_format = "#,##0.00"
    for c in [VB, IB, PB]:
        h[f"{c}{rr}"].number_format = "#,##0"
    for c in [RT, WT, DC, AL]:
        h[f"{c}{rr}"].number_format = "+0.0%;-0.0%;0.0%"
    h[f"{FX}{rr}"].number_format = "0.0000"
    h[f"{BD}{rr}"].number_format = "yyyy-mm-dd"
h.freeze_panes = f"{NM}{FIRST}"
widths(h, {B: 12, MK: 9, AT: 11, TK: 13, EX: 10, NM: 26, QT: 11, AC: 13, CU: 9, SE: 16, TH: 16, MP: 12, BD: 12,
           IS: 14, NT: 18, GS: 15, PU: 11, PS: 22, VL: 12, IV: 12, PL: 12, RT: 9, FX: 9, VB: 13, IB: 13, PB: 12,
           WT: 9, DC: 9, LO: 10, HI: 10, AL: 10, CC: 16, TX: 26, NW: 10})
rng = f"{FIRST}:{LAST}"
for colL, src in [(MK, "$B$28:$B$31"), (AT, "$C$28:$C$35"), (EX, "$D$28:$D$35"), (CU, "$E$28:$E$33")]:
    dv = DataValidation(type="list", formula1=f"='⚙️ Settings'!{src}", allow_blank=True, showErrorMessage=False)
    h.add_data_validation(dv)
    dv.add(f"{colL}{FIRST}:{colL}{LAST}")
green_f, red_f = Font(color="0B7A33", bold=True), Font(color="B3261E", bold=True)
for colL in [PL, RT, PB, DC]:
    ref = f"{colL}{FIRST}:{colL}{LAST}"
    h.conditional_formatting.add(ref, CellIsRule(operator="greaterThan", formula=["0"], font=green_f))
    h.conditional_formatting.add(ref, CellIsRule(operator="lessThan", formula=["0"], font=red_f))
h.conditional_formatting.add(f"{PS}{FIRST}:{PS}{LAST}",
                             FormulaRule(formula=[f'LEFT({PS}{FIRST},1)="⚠"'], fill=fill("FFE3B3")))

# ================================================================ CASH
c_ = wb.create_sheet("💵 Cash")
title(c_, "💵 CASH: uninvested money in each account", "One row per account. Type the amount the broker shows as available or withdrawable.", 6)
header_row(c_, 5, ["Broker / account", "Currency", "Amount (local)", "As of date", "FX to base", "Amount (base)"])
for rr in range(CFIRST, CLAST + 1):
    c_[f"F{rr}"] = f'=IF(C{rr}="","",IF(C{rr}={S["base"]},1,IFERROR(GOOGLEFINANCE("CURRENCY:"&C{rr}&{S["base"]}),"")))'
    c_[f"G{rr}"] = f'=IF(OR(D{rr}="",F{rr}=""),"",D{rr}*F{rr})'
    for cc in "FG":
        c_[f"{cc}{rr}"].fill = fill(GREY)
    c_[f"D{rr}"].number_format = "#,##0.00"
    c_[f"G{rr}"].number_format = "#,##0"
    c_[f"F{rr}"].number_format = "0.0000"
    c_[f"E{rr}"].number_format = "yyyy-mm-dd"
dvc = DataValidation(type="list", formula1="='⚙️ Settings'!$E$28:$E$33", allow_blank=True)
c_.add_data_validation(dvc)
dvc.add(f"C{CFIRST}:C{CLAST}")
widths(c_, {"B": 24, "C": 10, "D": 14, "E": 12, "F": 10, "G": 14})

# ================================================================ DASHBOARD
d = wb.create_sheet("📊 Dashboard", 1)
title(d, "📊 DASHBOARD: total wealth, risk and guardrails",
      "Everything here is calculated. Base currency is set in ⚙️ Settings. Prices via GOOGLEFINANCE (can lag up to 20 min).", 10)
H = "'📥 Holdings'!"
CS = "'💵 Cash'!"
LT = "'🔍 Look-Through'!"
rngc = lambda c: f"{H}${c}${FIRST}:${c}${LAST}"
widths(d, {"B": 30, "C": 4, "D": 18, "E": 14, "F": 30, "G": 4, "H": 18, "I": 14, "J": 14, "K": 14})
section(d, "B4", "💰 TOTAL WEALTH", 4)
kpis = [
    ("Total wealth (holdings + cash)", f"=SUM({rngc(VB)})+SUM({CS}$G${CFIRST}:$G${CLAST})", "#,##0"),
    ("Holdings value", f"=SUM({rngc(VB)})", "#,##0"),
    ("Money invested (cost)", f"=SUM({rngc(IB)})", "#,##0"),
    ("Profit / loss", "=D7-D8", "#,##0;-#,##0"),
    ("Return on money invested", "=IF(D8=0,\"\",D9/D8)", "+0.00%;-0.00%"),
    ("Cash", f"=SUM({CS}$G${CFIRST}:$G${CLAST})", "#,##0"),
    ("Cash % of total wealth", "=IF(D6=0,\"\",D11/D6)", "0.0%"),
    ("Today's move (holdings, approx.)", f"=SUM(ARRAYFORMULA(IFERROR({rngc(VB)}*{rngc(DC)},0)))", "#,##0;-#,##0"),
    ("Number of holdings", f"=COUNTIF({rngc(TK)},\"?*\")", "0"),
    ("Base currency", f"={S['base']}", "@"),
]
for i, (k, fml, nf) in enumerate(kpis):
    rr = 6 + i
    d[f"B{rr}"] = k
    d[f"B{rr}"].font = Font(bold=True)
    d[f"D{rr}"] = fml
    d[f"D{rr}"].number_format = nf
    d[f"D{rr}"].font = Font(bold=True, size=12)
    for cc in "BCDE":
        d[f"{cc}{rr}"].border = BOX
d["D6"].font = Font(bold=True, size=16, color=PURPLE)

section(d, "F4", "🛡️ GUARDRAILS", 5)
guards = [
    ("Biggest single stock (% of total, incl. fund look-through)",
     f"=MAX(IFERROR(MAX(ARRAYFORMULA(IF({rngc(AT)}=\"Stock\",SUMIF({rngc(TK)},{rngc(TK)},{rngc(WT)}),0))),0),IFERROR(MAX({LT}$K${LFIRST}:$K${LLAST}),0))",
     f'=IF(H6>{S["stock"]},"🔴 Over "&TEXT({S["stock"]},"0%")&" cap","🟢 OK")'),
    ("🧭 Theme Radar: biggest theme (% of holdings, Core excluded)",
     "=IFERROR(MAX(FILTER(I33:I44,F33:F44<>\"Core\",F33:F44<>\"\",F33:F44<>\"(add holdings)\")),0)",
     f'=IF(H7>{S["theme"]},"🔴 Over "&TEXT({S["theme"]},"0%")&" cap","🟢 OK")'),
    ("Biggest sector (% of invested, \"Diversified\" excluded)",
     f"=IFERROR(MAX(ARRAYFORMULA(SUMIF({rngc(SE)},FILTER({rngc(SE)},{rngc(SE)}<>\"\",{rngc(SE)}<>\"Diversified\"),{rngc(IB)})))/D8,0)",
     f'=IF(H8>{S["sector"]},"🔴 Over "&TEXT({S["sector"]},"0%")&" cap","🟢 OK")'),
    ("Gold + silver (% of total)",
     f"=IF(D6=0,0,SUMIF({rngc(AT)},\"Gold/Silver\",{rngc(VB)})/D6)",
     f'=IF(H9>{S["gold"]},"🔴 Over "&TEXT({S["gold"]},"0%"),"🟢 OK")'),
    ("Cash buffer (% of total)", "=N(D12)",
     f'=IF(H10<{S["cmin"]},"🟠 Below "&TEXT({S["cmin"]},"0%")&" buffer",IF(H10>{S["cmax"]},"🟡 Idle cash: deploy in stages","🟢 OK"))'),
    ("Loss limit (total return)", "=N(D10)",
     f'=IF(H11<={S["red"]},"🔴 RED: full review",IF(H11<={S["amber"]},"🟠 AMBER: no new single stocks","🟢 Within limit"))'),
    ("Benchmark gap (points since baseline)",
     f'=IF(OR({S["b1base"]}="",{S["b2base"]}="",{S["fxbase"]}="",{S["retbase"]}=""),"",(D10-{S["retbase"]})-({S["b1w"]}*(IFERROR(GOOGLEFINANCE({S["b1"]}),0)/{S["b1base"]}-1)+(1-{S["b1w"]})*((IFERROR(GOOGLEFINANCE({S["b2"]}),0)/{S["b2base"]})*(IFERROR(GOOGLEFINANCE("CURRENCY:"&{S["b2cur"]}&{S["base"]}),1)/{S["fxbase"]})-1)))',
     '=IF(H12="","⚪ Set baseline in ⚙️ Settings",IF(H12<-0.05,"🔴 Behind by over 5 points",IF(H12<0,"🟡 Slightly behind","🟢 Ahead")))'),
    ("Holdings with no live price", f'=COUNTIF({rngc(PS)},"⚠️*")',
     '=IF(H13>0,"🟠 Add manual prices","🟢 All priced")'),
]
for i, (k, val, status) in enumerate(guards):
    rr = 6 + i
    d[f"F{rr}"] = k
    d[f"F{rr}"].font = Font(bold=True)
    d[f"H{rr}"] = val
    d[f"H{rr}"].number_format = "+0.0%;-0.0%;0.0%" if i in (5, 6) else "0.0%"
    d[f"I{rr}"] = status
    d.merge_cells(f"I{rr}:K{rr}")
    for cc in "FGHIJK":
        d[f"{cc}{rr}"].border = BOX
d["H13"].number_format = "0"

def breakdown(top_row, label_col, label, key_col, extra=None):
    section(d, f"{label_col}{top_row}", label, 4)
    L = label_col
    V = get_column_letter(d[f"{L}1"].column + 2)
    P = get_column_letter(d[f"{L}1"].column + 3)
    d[f"{L}{top_row + 1}"] = "Group"
    d[f"{V}{top_row + 1}"] = "Value (base)"
    d[f"{P}{top_row + 1}"] = "% of holdings"
    for cc in (L, V, P):
        d[f"{cc}{top_row + 1}"].font = Font(bold=True, color=WHITE)
        d[f"{cc}{top_row + 1}"].fill = fill(INK)
    start = top_row + 2
    if extra:
        lk, lv = extra
        d[f"{L}{start}"] = (f'=IFERROR(SORT(UNIQUE(FILTER({{{rngc(key_col)};{LT}${lk}${LFIRST}:${lk}${LLAST}}},'
                            f'{{{rngc(key_col)};{LT}${lk}${LFIRST}:${lk}${LLAST}}}<>""))),"(add holdings)")')
    else:
        d[f"{L}{start}"] = f'=IFERROR(SORT(UNIQUE(FILTER({rngc(key_col)},{rngc(key_col)}<>""))),"(add holdings)")'
    for k in range(12):
        rr = start + k
        add = f'+SUMIF({LT}${extra[0]}${LFIRST}:${extra[0]}${LLAST},{L}{rr},{LT}${extra[1]}${LFIRST}:${extra[1]}${LLAST})' if extra else ''
        d[f"{V}{rr}"] = f'=IF(OR({L}{rr}="",{L}{rr}="(add holdings)"),"",SUMIF({rngc(key_col)},{L}{rr},{rngc(VB)}){add})'
        d[f"{P}{rr}"] = f'=IF(OR({L}{rr}="",$D$7=0),"",{V}{rr}/$D$7)'
        d[f"{V}{rr}"].number_format = "#,##0"
        d[f"{P}{rr}"].number_format = "0.0%"

breakdown(16, "B", "🌍 BY MARKET", MK)
breakdown(16, "F", "🏦 BY BROKER", B)
breakdown(31, "B", "🏭 BY SECTOR", SE)
breakdown(31, "F", "🧭 THEME RADAR (one headline moves these together)", TH, extra=("L", "H"))
d["F45"] = ("How themes are counted: the Theme you type on each holding, plus the share of each fund you list in 🔍 Look-Through "
            "(so a bank held directly and inside a flexi cap fund adds up). Core is left out of the cap. Look-through slices also stay "
            "inside the fund's own row, so this column can add up to more than 100%.")
d["F45"].font = Font(italic=True, size=8, color="666666")
d["F45"].alignment = Alignment(wrap_text=True, vertical="top")
d.merge_cells("F45:I45")
d.row_dimensions[45].height = 48
breakdown(46, "B", "🧱 BY ASSET TYPE", AT)

section(d, "F46", "🏆 TOP 10 HOLDINGS BY VALUE", 5)
d["F48"] = (f'=IFERROR(ARRAY_CONSTRAIN(SORT(FILTER({{{rngc(NM)},{rngc(TK)},{rngc(VB)},{rngc(WT)}}},'
            f'{rngc(VB)}<>""),3,FALSE),10,4),"(add holdings)")')
# note: F48 spills 4 columns F:I; shift headers to match
for cc, t in zip("FGHI", ["Name", "Ticker", "Value (base)", "Weight"]):
    d[f"{cc}47"] = t
    d[f"{cc}47"].font = Font(bold=True, color=WHITE)
    d[f"{cc}47"].fill = fill(INK)
for rr in range(48, 58):
    d[f"H{rr}"].number_format = "#,##0"
    d[f"I{rr}"].number_format = "0.0%"

section(d, "B61", "✅ DATA CHECKS (all should be green after every sync)", 10)
checks = [
    ("Rows with a ticker but no quantity", f'=COUNTIFS({rngc(TK)},"?*",{rngc(QT)},"")'),
    ("Rows with a ticker but no average cost", f'=COUNTIFS({rngc(TK)},"?*",{rngc(AC)},"")'),
    ("Rows with no currency", f'=COUNTIFS({rngc(TK)},"?*",{rngc(CU)},"")'),
    ("Rows with no market", f'=COUNTIFS({rngc(TK)},"?*",{rngc(MK)},"")'),
    ("Rows with a currency rate missing", f'=COUNTIFS({rngc(TK)},"?*",{rngc(FX)},"")'),
    ("Negative or zero quantities", f'=COUNTIFS({rngc(TK)},"?*",{rngc(QT)},"<=0")'),
    ("Same ticker + broker typed twice", f'=SUM(ARRAYFORMULA(({rngc(TK)}<>"")*(COUNTIFS({rngc(TK)},{rngc(TK)},{rngc(B)},{rngc(B)})>1)))'),
]
for i, (k, fml) in enumerate(checks):
    rr = 62 + i
    d[f"B{rr}"] = k
    d[f"D{rr}"] = fml
    d[f"E{rr}"] = f'=IF(D{rr}=0,"🟢","🔴 fix")'
d.conditional_formatting.add("H6:H13", CellIsRule(operator="lessThan", formula=["0"], font=red_f))

# ================================================================ WATCHLIST
w = wb.create_sheet("👀 Watchlist")
title(w, "👀 WATCHLIST: ideas waiting for their trigger",
      "A name moves from WATCH to BUY only after all 11 Safe Gates pass and the price closes above the trigger. The sheet never buys anything.", 15)
header_row(w, 5, ["Ticker", "Exchange", "Name", "Why it is here (one line)", "Gate verdict", "Trigger (close above)",
                  "Stop (close below)", "Google symbol", "Live price", "% to trigger", "52W low", "52W high",
                  "% above 52W low", "Status", "News"])
for rr in range(WFIRST, WLAST + 1):
    w[f"I{rr}"] = f'=IF(B{rr}="","",IF(C{rr}="NSE","NSE:"&B{rr},IF(C{rr}="BSE","BOM:"&B{rr},IF(OR(C{rr}="",C{rr}="OTHER"),B{rr},C{rr}&":"&B{rr}))))'
    w[f"J{rr}"] = f'=IF(B{rr}="","",IFERROR(GOOGLEFINANCE(I{rr},"price"),""))'
    w[f"K{rr}"] = f'=IF(OR(J{rr}="",G{rr}=""),"",G{rr}/J{rr}-1)'
    w[f"L{rr}"] = f'=IF(B{rr}="","",IFERROR(GOOGLEFINANCE(I{rr},"low52"),""))'
    w[f"M{rr}"] = f'=IF(B{rr}="","",IFERROR(GOOGLEFINANCE(I{rr},"high52"),""))'
    w[f"N{rr}"] = f'=IF(OR(J{rr}="",N(L{rr})=0),"",J{rr}/L{rr}-1)'
    w[f"O{rr}"] = (f'=IF(J{rr}="","",IF(AND(H{rr}<>"",J{rr}<H{rr}),"🔴 Below stop: drop idea",'
                   f'IF(AND(G{rr}<>"",J{rr}>=G{rr}),"🟢 Trigger hit: re-run gates","🟡 Waiting")))')
    w[f"P{rr}"] = f'=IF(B{rr}="","",HYPERLINK("https://news.google.com/search?q="&ENCODEURL(D{rr}&" "&B{rr}&" stock"),"📰 News"))'
    for cc in "IJKLMNOP":
        w[f"{cc}{rr}"].fill = fill(GREY)
    for cc in "KN":
        w[f"{cc}{rr}"].number_format = "+0.0%;-0.0%"
widths(w, {"B": 11, "C": 10, "D": 24, "E": 40, "F": 16, "G": 12, "H": 12, "I": 15, "J": 11, "K": 10, "L": 10,
           "M": 10, "N": 10, "O": 26, "P": 10})
dvw = DataValidation(type="list", formula1="='⚙️ Settings'!$D$28:$D$35", allow_blank=True)
w.add_data_validation(dvw)
dvw.add(f"C{WFIRST}:C{WLAST}")
w.freeze_panes = "E6"

# ================================================================ NEWS
n = wb.create_sheet("📰 News")
title(n, "📰 NEWS: what is moving our money",
      "Top: live market strip. Middle: the AI writes short news cards linked to holdings. Bottom: live headline feeds (click the link if a feed is slow).", 6)
widths(n, {"B": 16, "C": 70, "D": 18, "E": 14, "F": 40, "G": 22})
n["B4"] = ('="Nifty 50 "&TEXT(IFERROR(GOOGLEFINANCE("INDEXNSE:NIFTY_50"),0),"#,##0")&"   •   S&P 500 "&'
           'TEXT(IFERROR(GOOGLEFINANCE("INDEXSP:.INX"),0),"#,##0")&"   •   Nasdaq "&TEXT(IFERROR(GOOGLEFINANCE("INDEXNASDAQ:.IXIC"),0),"#,##0")'
           '&"   •   USD/INR "&TEXT(IFERROR(GOOGLEFINANCE("CURRENCY:USDINR"),0),"0.00")&"   •   GBP/INR "&TEXT(IFERROR(GOOGLEFINANCE("CURRENCY:GBPINR"),0),"0.00")&"   •   Updated "&TEXT(NOW(),"dd mmm hh:mm")')
n["B4"].font = Font(bold=True, size=12, color=PURPLE)
n.merge_cells("B4:G4")
section(n, "B6", "🗞️ NEWS CARDS (newest on top, one line each)", 6)
header_row(n, 7, ["Date", "Headline (one line, plain words)", "Holdings touched", "Impact", "What it means for us", "Source"])
for rr in range(8, 28):
    n[f"B{rr}"].number_format = "yyyy-mm-dd"
    for cc in "BCDEFG":
        n[f"{cc}{rr}"].alignment = Alignment(wrap_text=True, vertical="top")
        n[f"{cc}{rr}"].border = BOX
dvn = DataValidation(type="list", formula1='"🟢 Good,🟡 Watch,🔴 Bad,⚪ Neutral"', allow_blank=True)
n.add_data_validation(dvn)
dvn.add("E8:E27")
section(n, "B30", "⚡ LIVE FEEDS", 6)
feeds = [
    ("🇮🇳 India markets", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", "https://economictimes.indiatimes.com/markets", "Economic Times"),
    ("🇮🇳 India latest", "https://www.moneycontrol.com/rss/latestnews.xml", "https://www.moneycontrol.com/news/business/markets/", "Moneycontrol"),
    ("🇺🇸 US markets", "https://news.google.com/rss/search?q=stock+market+when:1d&hl=en-US&gl=US&ceid=US:en", "https://www.cnbc.com/markets/", "Google News"),
    ("🌍 Global business", "https://feeds.bbci.co.uk/news/business/rss.xml", "https://www.bbc.co.uk/news/business", "BBC"),
]
for i, (lbl, rss, page, src) in enumerate(feeds):
    rr = 31 + i * 6
    n[f"B{rr}"] = lbl
    n[f"B{rr}"].font = Font(bold=True)
    n[f"C{rr}"] = f'=IFERROR(ARRAY_CONSTRAIN(UNIQUE(IMPORTFEED("{rss}","items title",FALSE,10)),5,1),HYPERLINK("{page}","🔗 Open {src} headlines"))'
    n[f"D{rr}"] = src

# ================================================================ LOOK-THROUGH
lt = wb.create_sheet("🔍 Look-Through")
title(lt, "🔍 LOOK-THROUGH: what is inside your funds",
      "Optional. List a fund's biggest holdings (from its monthly factsheet) so Theme Radar and the stock cap see overlap. Example: HDFC Bank held directly AND inside a flexi cap fund.", 11)
header_row(lt, 5, ["Fund ticker (as in 📥 Holdings)", "Stock inside the fund", "Stock name", "% of the fund",
                   "Theme (blank = use the stock's theme)", "Fund value (base)", "Your money in it via the fund",
                   "Direct holding (base)", "Total exposure (direct + all funds)", "% of total wealth", "Theme used"])
for rr in range(LFIRST, LLAST + 1):
    lt[f"G{rr}"] = f'=IF(B{rr}="","",SUMIF({H}${TK}${FIRST}:${TK}${LAST},B{rr},{H}${VB}${FIRST}:${VB}${LAST}))'
    lt[f"H{rr}"] = f'=IF(OR(B{rr}="",N(E{rr})=0),"",G{rr}*E{rr})'
    lt[f"I{rr}"] = f'=IF(C{rr}="","",SUMIF({H}${TK}${FIRST}:${TK}${LAST},C{rr},{H}${VB}${FIRST}:${VB}${LAST}))'
    lt[f"J{rr}"] = f'=IF(C{rr}="","",I{rr}+SUMIF($C${LFIRST}:$C${LLAST},C{rr},$H${LFIRST}:$H${LLAST}))'
    lt[f"K{rr}"] = f'=IF(OR(C{rr}="",N({TOTAL})=0),"",J{rr}/{TOTAL})'
    lt[f"L{rr}"] = f'=IF(C{rr}="","",IF(F{rr}<>"",F{rr},IFERROR(INDEX({H}${TH}${FIRST}:${TH}${LAST},MATCH(C{rr},{H}${TK}${FIRST}:${TK}${LAST},0)),"")))'
    for cc in "GHIJKL":
        lt[f"{cc}{rr}"].fill = fill(GREY)
    for cc in "GHIJ":
        lt[f"{cc}{rr}"].number_format = "#,##0"
    lt[f"E{rr}"].number_format = "0.0%"
    lt[f"K{rr}"].number_format = "0.0%"
widths(lt, {"B": 16, "C": 14, "D": 24, "E": 10, "F": 20, "G": 13, "H": 14, "I": 13, "J": 16, "K": 11, "L": 18})
lt.freeze_panes = "D6"

# ================================================================ JOURNAL
j = wb.create_sheet("📓 Decision Journal")
title(j, "📓 DECISION JOURNAL: every call, checked at 30 and 90 days",
      "One row per decision. Live price, move since call and review dates fill themselves. Orange = review due.", 18)
section(j, "B4", "📊 SCORECARD", 6)
score = [
    ("Calls logged", f'=COUNTA(C{JFIRST}:C{JLAST})'),
    ("30-day reviews done", f'=COUNTA(Q{JFIRST}:Q{JLAST})'),
    ("Reviews due now", f'=SUMPRODUCT((P{JFIRST}:P{JLAST}<>"")*(P{JFIRST}:P{JLAST}<=TODAY())*(Q{JFIRST}:Q{JLAST}=""))+SUMPRODUCT((R{JFIRST}:R{JLAST}<>"")*(R{JFIRST}:R{JLAST}<=TODAY())*(S{JFIRST}:S{JLAST}=""))'),
    ("Right-call rate (30-day outcomes marked ✅)", f'=IF(COUNTA(Q{JFIRST}:Q{JLAST})=0,"",COUNTIF(Q{JFIRST}:Q{JLAST},"✅*")/COUNTA(Q{JFIRST}:Q{JLAST}))'),
    ("Portfolio return now", "='📊 Dashboard'!D10"),
    ("Guardrail: loss limit", "='📊 Dashboard'!I11"),
]
for i, (k, fml) in enumerate(score):
    rr = 5 + i
    j[f"B{rr}"] = k
    j[f"B{rr}"].font = Font(bold=True)
    j.merge_cells(f"B{rr}:D{rr}")
    j[f"E{rr}"] = fml
j["E8"].number_format = "0%"
j["E9"].number_format = "+0.00%;-0.00%"
header_row(j, JFIRST - 1, ["Date", "Ticker", "Market", "Mode", "Verdict", "Price at call", "Entry / action trigger",
                           "Stop", "Target", "Thesis (one line)", "Pre-mortem: if it fails, why?",
                           "Thesis-break: we sell if", "Live price", "Move since call", "30-day review",
                           "30-day outcome", "90-day review", "90-day outcome"])
for rr in range(JFIRST, JLAST + 1):
    j[f"N{rr}"] = f'=IF(C{rr}="","",IFERROR(GOOGLEFINANCE(IF(D{rr}="India","NSE:"&C{rr},C{rr}),"price"),""))'
    j[f"O{rr}"] = f'=IF(OR(N{rr}="",G{rr}=""),"",N{rr}/G{rr}-1)'
    j[f"P{rr}"] = f'=IF(B{rr}="","",B{rr}+30)'
    j[f"R{rr}"] = f'=IF(B{rr}="","",B{rr}+90)'
    for cc in "NOPR":
        j[f"{cc}{rr}"].fill = fill(GREY)
    for cc in "BPR":
        j[f"{cc}{rr}"].number_format = "dd mmm yyyy"
    j[f"O{rr}"].number_format = "▲ 0.0%;▼ 0.0%;0.0%"
j.conditional_formatting.add(f"P{JFIRST}:P{JLAST}", FormulaRule(formula=[f'AND(P{JFIRST}<>"",TODAY()>=P{JFIRST},Q{JFIRST}="")'], fill=fill("FFD699")))
j.conditional_formatting.add(f"R{JFIRST}:R{JLAST}", FormulaRule(formula=[f'AND(R{JFIRST}<>"",TODAY()>=R{JFIRST},S{JFIRST}="")'], fill=fill("FFD699")))
widths(j, {"B": 12, "C": 10, "D": 9, "E": 14, "F": 22, "G": 11, "H": 26, "I": 18, "J": 18, "K": 34, "L": 30,
           "M": 30, "N": 11, "O": 11, "P": 12, "Q": 22, "R": 12, "S": 22})
j.freeze_panes = f"D{JFIRST}"

# ================================================================ SYNC LOG
sl = wb.create_sheet("🧾 Sync Log")
title(sl, "🧾 SYNC LOG: every data update, who did it and how it was checked",
      "One row per sync. If an AI updated the sheet, it writes this row itself.", 7)
header_row(sl, 5, ["Date", "Done by (person / AI name)", "Source files (no personal IDs)", "Rows added / changed",
                   "Checks panel all green?", "Value matches broker app (± 1%)?", "Notes"])
widths(sl, {"B": 12, "C": 22, "D": 40, "E": 16, "F": 16, "G": 20, "H": 40})

# ================================================================ sample data
if "--sample" in sys.argv:
    with open(os.path.join(ROOT, "examples", "sample_holdings.csv"), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    keys = ["broker", "market", "asset_type", "ticker", "exchange", "name", "quantity", "avg_cost", "currency",
            "sector", "theme", "manual_price", "first_buy_date", "isin", "notes"]
    for i, row in enumerate(rows):
        for k_i, key in enumerate(keys):
            v = row.get(key, "")
            if v == "":
                continue
            if key in ("quantity", "avg_cost", "manual_price"):
                v = float(v)
            if key == "first_buy_date":
                v = datetime.date.fromisoformat(v)
            h.cell(row=FIRST + i, column=2 + k_i, value=v)
    c_["B6"], c_["C6"], c_["D6"], c_["E6"] = "Demo India broker", "INR", 25000, "2026-12-19"
    c_["B7"], c_["C7"], c_["D7"], c_["E7"] = "Demo US broker", "USD", 150, "2026-12-19"
    # fund look-through (illustrative % only: check the fund's latest factsheet)
    for i, row in enumerate([("PPFAS-FLEXI", "HDFCBANK", "HDFC Bank", 0.08, ""),
                             ("PPFAS-FLEXI", "ITC", "ITC", 0.05, "FMCG")]):
        for k_i, v in enumerate(row):
            if v != "":
                lt.cell(row=LFIRST + i, column=2 + k_i, value=v)
    # three sample journal rows: a buy with a reason, a pre-mortem, and reviews that are due (orange)
    D = datetime.date
    journal = [
        (D(2026, 11, 5), "TCS", "India", "Buy", "✅ BUY in 2 stages", 3420, "Close above 3,400 on volume",
         "Close below 3,150", "+20% (about 4,100)", "IT spend recovering; quality name near 52-week low",
         "US clients cut budgets again, rupee strengthens", "Two quarters of falling deal wins", None, None),
        (D(2026, 12, 10), "MSFT", "US", "Hold review", "🟡 HOLD, no add", 415, "Add only on a close above 450",
         "Close below 380", "Trim at +20%", "Cloud and AI demand still growing",
         "AI capex fails to pay back, cloud growth slows under 25%", "Azure growth under 20% for 2 quarters", None, None),
        (D(2026, 9, 1), "KO", "US", "Buy", "✅ BUY (defensive)", 61.5, "Buy under 62", "Close below 56",
         "Hold for dividends", "Steady cash flow balances the riskier names",
         "Sugar taxes and weight-loss drugs cut volumes", "Volume falls 3 quarters running",
         "✅ Right: held up while tech fell", None),
    ]
    for i, row in enumerate(journal):
        rr = JFIRST + i
        for k_i, v in enumerate(row[:12]):
            j.cell(row=rr, column=2 + k_i, value=v)
        if row[12]:
            j[f"Q{rr}"] = row[12]
    out = os.path.join(ROOT, "examples", "Portfolio-Tracker-DEMO.xlsx")
else:
    out = os.path.join(ROOT, "template", "Portfolio-Tracker-Template.xlsx")

os.makedirs(os.path.dirname(out), exist_ok=True)
wb.save(out)
print("saved", out)
