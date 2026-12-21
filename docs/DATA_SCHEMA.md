# Data schema

## 📥 Holdings (input columns B to P, data starts at row 6)

| Col | Field | Required | Allowed values / format | Example |
|---|---|---|---|---|
| B | broker | yes | Any short name | Zerodha |
| C | market | yes | India, US, UK, Other | India |
| D | asset_type | yes | Stock, ETF, Mutual fund, Gold/Silver, Bond, REIT/InvIT, Crypto, Other | Stock |
| E | ticker | yes | NSE symbol, BSE code, US ticker, or your own code for funds | HDFCBANK |
| F | exchange | recommended | NSE, BSE, NASDAQ, NYSE, NYSEARCA, NYSEAMERICAN, LSE, OTHER (blank = look up by ticker) | NSE |
| G | name | yes | Company or fund name | HDFC Bank |
| H | quantity | yes | Number above 0, decimals allowed | 10 |
| I | avg_cost | yes | Average buy price per unit, in the security's currency | 1650.50 |
| J | currency | yes | INR, USD, GBP, EUR, AED, SGD | INR |
| K | sector | recommended | Simple sector; `Diversified` for index and diversified funds | Financials |
| L | theme | recommended | The headline that moves it; `Core` for broad index funds | Indian banks |
| M | manual_price | only when needed | Price to use when there is no live price (unlisted, bonds, FDs, a fund without an ISIN). Leave empty for funds with an ISIN: the NAV comes from AMFI | 92.40 |
| N | first_buy_date | optional | YYYY-MM-DD, for the tax status column | 2025-06-10 |
| O | isin | optional | 12 characters | INE040A01034 |
| P | notes | optional | Source file, anything unusual | from zerodha_holdings.xlsx |

## Calculated columns (grey, Q onward: never type here)

Google symbol, price used, price source (🟢 Live / 🟢 Live NAV (AMFI) / ✍️ Manual / ⏳ or ⚠️ not found), value, invested, P&L, return %, FX to base, value / invested / P&L in base currency, weight % of total wealth, day change %, 52-week low and high, % above 52-week low, cap check, tax status, news link.

## Google Finance symbol rules (used by the sheet)

| exchange | Google symbol built | Example |
|---|---|---|
| NSE | NSE:TICKER | NSE:TCS |
| BSE | BOM:CODE | BOM:500325 |
| NASDAQ / NYSE / NYSEARCA / NYSEAMERICAN | EXCHANGE:TICKER | NYSEARCA:VOO |
| LSE | LON:TICKER | LON:VOD |
| blank or OTHER | TICKER | MSFT |

## 💵 Cash (columns B to E, from row 6)

| Col | Field | Example |
|---|---|---|
| B | Broker / account | Vested |
| C | Currency | USD |
| D | Amount (local) | 245.42 |
| E | As of date | 2026-12-19 |

## 👀 Watchlist (columns B to G)
Ticker, Exchange, Name, Why it is here, Gate verdict, Trigger (close above), Stop (close below).

## 📓 Decision Journal (columns B to M, from row 17, plus Q and S for review outcomes)
Date, Ticker, Market, Mode, Verdict, Price at call, Entry / action trigger, Stop, Target, Thesis, Pre-mortem, Thesis-break, then 30-day outcome (Q) and 90-day outcome (S). Start an outcome with ✅ (right call) or ❌ (wrong call) so the right-call rate works.

## 📰 News cards (columns B to G, rows 8 to 27)
Date, Headline (one line), Holdings touched, Impact (🟢 Good / 🟡 Watch / 🔴 Bad / ⚪ Neutral), What it means for us, Source.
