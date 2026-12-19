# McQueen Portfolio Tracker

**Track all your Indian investments, plus your US portfolio if you invest through Indian sub-brokers (INDmoney, Vested and others), in one live Google Sheet that any AI can fill from your own broker reports.**

Free. Open source. No logins shared, no app to install, no data leaves your hands unless you choose.

```
Your broker reports ──► AI (or the offline script) ──► 📥 Holdings tab ──► 📊 live Dashboard
 Groww, Zerodha, Angel One,        ChatGPT, Claude,          one row per stock        total wealth in ₹,
 Upstox, ICICI Direct, Dhan,       Gemini, Copilot...        per broker               risk guardrails, news,
 INDmoney, Vested (US stocks)                                                         decision journal
```

---

## What you get

| Tab | What it does |
|---|---|
| 📜 Read Me First | The rules every person and every AI reads before touching anything |
| 📊 Dashboard | Total wealth, P&L, return, cash %, today's move, split by market, broker, sector, theme and asset type, top 10, and 8 risk guardrails with 🟢🟠🔴 status |
| ⚙️ Settings | Base currency (INR, USD, GBP...), your own risk limits, benchmarks |
| 📥 Holdings | The only big input. Live price, value, P&L, currency conversion, weight, 52-week range, cap check, tax status (short or long term) and a news link per row, all automatic |
| 💵 Cash | Uninvested cash in each account, any currency |
| 👀 Watchlist | Ideas with a trigger and a stop. Status turns 🟢 when the trigger is hit |
| 📰 News | Live market strip, AI-written news cards tied to your holdings, live headline feeds |
| 📓 Decision Journal | Every buy, sell or hold call with its thesis, pre-mortem and sell rule. Reviews at 30 and 90 days light up orange when due |
| 🧾 Sync Log | Who updated the data, from which report, and whether the checks passed |

Live prices, 52-week ranges and currency rates come from Google Finance, so the tracker updates itself every time you open it.

---

## Start in 10 minutes

**1. Get your copy of the sheet**
- Option A: open [`template/Portfolio-Tracker-Template.xlsx`](template/Portfolio-Tracker-Template.xlsx), click Download, then in Google Drive: New > File upload, right-click the file > Open with > Google Sheets.
- Option B: if the owner has shared a Google Sheets "Make a copy" link at the top of this page, use it.
- Want to see it full first? Use [`examples/Portfolio-Tracker-DEMO.xlsx`](examples/Portfolio-Tracker-DEMO.xlsx) (fake data).
- In Google Sheets, set File > Settings > Time zone to your own city.

**2. Download your holdings report from each broker.** Exact clicks: [`docs/brokers/`](docs/brokers/README.md).
India tip: one **CAS** (Consolidated Account Statement) from NSDL or CDSL lists every demat account and mutual fund you own across all brokers. See [CAS guide](docs/brokers/india/cas-all-brokers.md).

**3. Remove personal details** (PAN, client ID, demat or BO ID, account numbers, phone, email, address). See [`docs/PRIVACY.md`](docs/PRIVACY.md).

**4. Fill the sheet, pick one way:**
- **With any AI:** upload your reports and paste the prompt from [`AI_INSTRUCTIONS.md`](AI_INSTRUCTIONS.md). The AI returns rows in the exact column order, or writes them straight into the sheet if it has a Google Sheets connector.
- **Offline, no AI:** `python3 scripts/normalize_holdings.py --broker Zerodha --market India holdings.xlsx` makes `holdings_import.csv`. Paste it into 📥 Holdings.
- **By hand:** type one row per stock per broker into the white columns.

**5. Check the ✅ Data Checks panel** on the Dashboard. Every line should be 🟢, and the total value should match your broker apps within about 1%.

---

## For AI models

AI models should read, in this order:
1. The 📜 Read Me First tab in the sheet.
2. [`AI_INSTRUCTIONS.md`](AI_INSTRUCTIONS.md): how to turn broker reports into rows, with checks.
3. [`docs/DATA_SCHEMA.md`](docs/DATA_SCHEMA.md): every column, its meaning and allowed values.
4. [`skills/portfolio-gates/SKILL.md`](skills/portfolio-gates/SKILL.md): the analysis method (portfolio health check, 11 Safe Gates for any stock, holding review, market radar).

The skill file works as a Claude Skill (upload the folder as a zip in Claude settings), as a ChatGPT custom GPT or Project instruction, as a Gemini Gem, or pasted at the top of any chat.

---

## The rules built into the tracker

- **Zero execution.** No AI using this kit ever places, changes or cancels a trade, or asks for a password, OTP or PIN. You trade by hand.
- **Guardrails (editable in ⚙️ Settings):** max 5% of wealth in one stock, 30% in one theme, 35% in one sector, gold and silver under 10%, cash buffer 10 to 15%, loss limit amber at -10% and red at -15%, benchmark check against a blended index.
- **The 11 Safe Gates** for any buy idea, with three hard gates (earnings quality, balance sheet, governance) that stop a buy on their own.
- **Accountability:** every call goes in the journal with the reason you would sell, and gets checked at 30 and 90 days.

---

## Repo map

```
README.md                  you are here
AI_INSTRUCTIONS.md         the prompt and procedure for any AI
template/                  the empty tracker (xlsx, opens in Google Sheets)
examples/                  demo tracker and sample CSV (fake data)
docs/brokers/              how to download the right report, per broker (India and US)
docs/DATA_SCHEMA.md        every column explained
docs/PRIVACY.md            what to delete before sharing a report
docs/FAQ.md                fixes for common problems (prices not loading, symbols, funds)
skills/portfolio-gates/    the analysis skill for AI models
scripts/                   build_template.py, normalize_holdings.py (offline, no upload)
tests/                     fake broker files to test the normalizer
```

## Limits, said plainly

- Google Finance prices can lag up to 20 minutes and do not cover Indian mutual funds, most bonds or unlisted shares. Type those prices in the "Manual price" column (the AI can fill them from AMFI NAVs).
- Some broker menus change often. Each broker guide says when it was checked and links the official help page. If a step is out of date, please open an issue.
- Excel can open the file, but live prices only work in Google Sheets.

## Contributing

New broker guide, a better column mapping, a fix? See [`CONTRIBUTING.md`](CONTRIBUTING.md). Broker guides are the most useful contribution.

## Disclaimer

Educational tool only. Not investment, tax or legal advice. Not registered with SEBI, the SEC or any regulator. Market data can be wrong or delayed. Check every number with your broker. You make, and own, every decision.

License: [MIT](LICENSE).
