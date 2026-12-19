# McQueen Portfolio Tracker

**Track all your Indian investments, plus your US portfolio if you invest through Indian sub-brokers (INDmoney, Vested and others), in one live Google Sheet that only you can see.**

> 🟢 **Live:** a Google Sheet that pulls prices, 52-week ranges and currency rates from Google Finance by itself, every time you open it.
> 🔒 **Private:** your copy lives in **your own Google Drive**. Nobody else can see it, including the owner of this repository.
> 🤖 **AI-ready:** any AI (ChatGPT, Claude, Gemini) can fill it from the reports you download from your own broker.

> **Important: this is a Google Sheets tool.** Live prices use the `GOOGLEFINANCE` function, which works **only in Google Sheets**. Excel or LibreOffice can open the file but cannot update the prices. That is why the tracker lives in Google Sheets.

---

## The problem we solve

**Your money is in five apps. Your risk is in one headline. McQueen shows you both, in one sheet you own.**

A typical Indian investor holds stocks in Groww or Zerodha, maybe an old ICICI Direct or Angel One account, mutual funds in another app, and US stocks through INDmoney or Vested. No single app shows the full picture in rupees, the hidden risk, or whether past decisions worked.

| # | Pain today | What McQueen does |
|---|---|---|
| 1 | **Scattered money.** Each app shows only its own slice. | One total in ₹ across every broker, the US accounts and cash, updated live. |
| 2 | **Hidden concentration.** NVDA, TSM and MU in three apps feel diversified, but one AI-chip headline moves all three. | A Theme column and automatic guardrails flag it. |
| 3 | **Emotion, not rules.** Buying on tips and reels, holding losers too long. | Written guardrails (stock cap, loss limit, cash buffer) and 11 Safe Gates before any buy. |
| 4 | **Wrong numbers.** Averages drift, and dollar gains are not converted to rupees. | The broker report is the source of truth. Live FX and a Data Checks panel catch mistakes. |
| 5 | **No feedback loop.** Nobody checks whether past calls were right. | A Decision Journal reviews every call at 30 and 90 days. |
| 6 | **Unsafe AI help.** Chats guess numbers, and some tools want your broker login. | The AI works from your own downloaded reports, follows written rules, and can never trade or ask for passwords. |

**What it deliberately does not do:** give tips, trade, or connect to your broker account.

---

## 🔒 Privacy: who can see your investments?

**Only you.** Here is exactly why.

| Question | Answer |
|---|---|
| Where does my tracker live? | In **your own Google Drive**, under your Google login, like any private Google file. |
| Can the owner of this repository see my data? | **No.** When you make a copy or upload the template, Google creates a brand new file owned by you. It has no link back to the original, no tracking, and no shared access. The repository owner never receives anything. |
| Does the file send my data anywhere? | **No.** It contains no scripts, no macros, no add-ons and no Apps Script. The only live formulas **fetch** public data: `GOOGLEFINANCE` (prices and FX, requested by ticker symbol) and `IMPORTFEED` (public news headlines). Your quantities and amounts are never sent anywhere. |
| Who else can open it? | Nobody, unless **you** press Share. New Google files are private by default. |
| Can I check this myself? | Yes. In Google Sheets: Extensions > Apps Script shows no code; the Share button shows only you. For the downloaded file, run `python3 scripts/verify_file_safety.py template/Portfolio-Tracker-Template.xlsx`, which checks for macros, external links and data connections. |
| Does Google see it? | Google stores it in your account, like your Gmail and Drive files, protected by your Google login. Turn on 2-step verification to keep it safe. |

**The one step where data can leave your hands is when you give reports to an AI.** You stay in control:
- Delete PAN, client ID, demat ID and account numbers first ([`docs/PRIVACY.md`](docs/PRIVACY.md)).
- Or skip AI entirely: the offline script [`scripts/normalize_holdings.py`](scripts/normalize_holdings.py) converts reports on your own computer.
- Never share broker passwords, OTPs or PINs. Nothing in this kit ever needs them.

---

## What you get (9 tabs)

| Tab | What it does |
|---|---|
| 📜 Read Me First | The rules every person and every AI reads before touching anything |
| 📊 Dashboard | Total wealth, P&L, return, cash %, today's move, splits by market, broker, sector, theme and asset type, top 10, 8 risk guardrails (🟢🟠🔴) and a Data Checks panel |
| ⚙️ Settings | Base currency and your own risk limits |
| 📥 Holdings | The only big input: one row per stock per broker. Live price, value, P&L, rupee value, weight, 52-week range, cap check, tax status (short or long term) and a news link fill themselves |
| 💵 Cash | Uninvested cash in each account, in any currency |
| 👀 Watchlist | Ideas with a trigger and a stop. Status turns 🟢 when the trigger is hit |
| 📰 News | Live market strip, news cards tied to your holdings, live headline feeds |
| 📓 Decision Journal | Every call, with its thesis, pre-mortem and sell rule, reviewed at 30 and 90 days |
| 🧾 Sync Log | Who updated the data, from which report, and whether the checks passed |

**How live is "live"?** Google Finance prices refresh while the sheet is open and can lag the market by up to 20 minutes. Currency rates update through the day. Indian mutual fund NAVs are not covered by Google Finance: type them in the Manual price column (an AI can fill them from AMFI).

---

## Start in 10 minutes

**1. Get your private copy (Google Sheets)**
- Easiest: click **[Make a copy](#)** *(link added by the repository owner)*. Google asks "Make a copy?", then saves it to your Drive, owned by you.
- Or download [`template/Portfolio-Tracker-Template.xlsx`](template/Portfolio-Tracker-Template.xlsx), go to Google Drive > New > File upload, then right-click the file > Open with > Google Sheets, and use File > Save as Google Sheets.
- Want to look first? [`examples/Portfolio-Tracker-DEMO.xlsx`](examples/Portfolio-Tracker-DEMO.xlsx) has fake data.
- In the sheet, set File > Settings > Time zone to your city.

**2. Download your holdings report from each broker.** Exact clicks per broker: [`docs/brokers/`](docs/brokers/README.md).
India tip: one **CAS** (Consolidated Account Statement) from NSDL or CDSL lists every demat account and mutual fund you own. See the [CAS guide](docs/brokers/india/cas-all-brokers.md).

**3. Remove personal details** (PAN, client ID, demat or BO ID, account numbers). See [`docs/PRIVACY.md`](docs/PRIVACY.md).

**4. Fill the sheet, pick one way:**
- **With any AI:** upload your cleaned reports and paste the prompt from [`AI_INSTRUCTIONS.md`](AI_INSTRUCTIONS.md). The AI returns rows in the right order, or writes them into your sheet if it has a Google Sheets connector you approved.
- **Offline:** `python3 scripts/normalize_holdings.py --broker Zerodha --market India holdings.xlsx` creates `holdings_import.csv` on your computer. Paste it into 📥 Holdings.
- **By hand:** one row per stock per broker in the white columns.

**5. Check the ✅ Data Checks panel** on the Dashboard. Every line should be 🟢, and the total should match your broker apps within about 1%.

After that, prices update by themselves. You only re-sync after you buy or sell.

---

## For AI models

Read in this order:
1. The 📜 Read Me First tab in the sheet.
2. [`AI_INSTRUCTIONS.md`](AI_INSTRUCTIONS.md): reports to rows, with checks and safety rules.
3. [`docs/DATA_SCHEMA.md`](docs/DATA_SCHEMA.md): every column and its allowed values.
4. [`skills/portfolio-gates/SKILL.md`](skills/portfolio-gates/SKILL.md): the analysis method (health check, 11 Safe Gates, holding review, market radar). How to load it into each AI: [`skills/README.md`](skills/README.md).

---

## Rules built into the tracker

- **Zero execution:** no AI using this kit ever places, changes or cancels a trade, or asks for a password, OTP or PIN.
- **Guardrails (editable in ⚙️ Settings):** 5% max in one stock, 30% in one theme, 35% in one sector, gold and silver under 10%, a 10 to 15% cash buffer, loss limit amber at -10% and red at -15%, and a benchmark check.
- **11 Safe Gates** for any buy idea. Three hard gates (earnings quality, balance sheet, governance) stop a buy on their own.
- **Accountability:** every call goes in the journal with the reason you would sell, and is checked at 30 and 90 days.

---

## Repo map

```
README.md                  you are here
AI_INSTRUCTIONS.md         the prompt and procedure for any AI
template/                  the empty tracker (open it in Google Sheets)
examples/                  demo tracker and sample CSV (fake data)
docs/brokers/              which report to download, per broker
docs/DATA_SCHEMA.md        every column explained
docs/PRIVACY.md            what to delete before sharing a report
docs/FAQ.md                fixes for common problems
skills/portfolio-gates/    the analysis skill for AI models
scripts/                   build_template.py, normalize_holdings.py, verify_file_safety.py
tests/                     fake broker files for testing the scripts
```

## Limits, said plainly

- Google Sheets only. Live prices do not work in Excel or LibreOffice.
- Google Finance can lag up to 20 minutes and does not price Indian mutual funds, most bonds or unlisted shares (use Manual price).
- Broker menus change. Each guide says when it was checked and links the broker's help page. Please open an issue if a step is out of date.

## Contributing

Broker guides and column mappings help the most. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Disclaimer

Educational tool only. Not investment, tax or legal advice. Not registered with SEBI, the SEC or any regulator. Market data can be wrong or delayed. Check every number with your broker. You make, and own, every decision.

License: [MIT](LICENSE).
