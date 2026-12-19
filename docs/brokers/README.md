# Which report to download, per broker

**Rule of thumb:** download the **Holdings report** (XLSX or CSV) from each broker. It has quantity and average buy price, which is all the tracker needs. Tax and P&L reports are only for filling gaps.

Confidence key: ✅ steps from the broker's own help pages | 🟡 from reliable guides, menus may differ in your app version | 🔍 not documented: use the screenshot method.
Last checked: December 2026. Apps change menus often: if a step is wrong, open an issue or a pull request.

## India

| Broker | Report | Format | Has avg price? | Confidence | Guide |
|---|---|---|---|---|---|
| **All brokers at once** | CAS from NSDL / CDSL | PDF | Usually no | ✅ | [cas-all-brokers.md](india/cas-all-brokers.md) |
| Groww | Stocks holdings statement | XLSX (download or email) | Yes | 🟡 | [groww.md](india/groww.md) |
| Zerodha | Console holdings report | XLSX | Yes | ✅ | [zerodha.md](india/zerodha.md) |
| Angel One | Portfolio holdings download | XLSX | Yes | 🟡 | [angel-one.md](india/angel-one.md) |
| Upstox | Holdings report | XLSX or PDF | Yes | ✅ | [upstox.md](india/upstox.md) |
| ICICI Direct | Portfolio > Stocks download | XLSX or CSV | Yes | 🟡 | [icici-direct.md](india/icici-direct.md) |
| Dhan | Holding summary | CSV or XLSX | Yes | ✅ | [dhan.md](india/dhan.md) |
| Mutual funds (any platform) | CAS from CAMS / KFintech / MFCentral | PDF | Cost value, yes | ✅ | [mutual-funds.md](india/mutual-funds.md) |

## US stocks through Indian sub-brokers (the main use case)

| Platform | Report | Format | Has cost? | Confidence | Guide |
|---|---|---|---|---|---|
| INDmoney (US stocks) | Reports in Tax / Other reports | PDF / XLSX | Yes | 🟡 | [indmoney.md](us/indmoney.md) |
| Vested | Account statement + transactions | PDF | Yes | ✅ | [vested.md](us/vested.md) |
| *Also works: direct global brokers* | | | | | |
| Interactive Brokers | Activity statement or Flex Query (Open Positions) | CSV | Yes | ✅ | [interactive-brokers.md](us/interactive-brokers.md) |
| Charles Schwab | Positions export | CSV | Yes | ✅ | [schwab.md](us/schwab.md) |
| Fidelity | Positions download | CSV | Yes | 🟡 | [fidelity.md](us/fidelity.md) |
| Robinhood, Tickertape US, Revolut, Groww US, others | Screenshot method or statement | PDF / image | Varies | 🔍 | [other-platforms.md](us/other-platforms.md) |

## Universal fallback: the screenshot method

Works for every app, including ones not listed:
1. Open the holdings screen. Expand each holding if needed so quantity and average price show.
2. Take screenshots (scroll so nothing is cut off). Crop out your name and account number.
3. Give the screenshots to an AI that reads images, with the prompt in `AI_INSTRUCTIONS.md`.
4. Check every number the AI reads against the app. Screenshots are the least reliable source.
