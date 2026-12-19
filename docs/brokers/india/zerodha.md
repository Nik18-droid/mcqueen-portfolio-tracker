# Zerodha ✅

**Report:** Console > Portfolio > Holdings > click **XLSX** beside Download.
To get holdings as on a past date, choose the date first.
**Columns (typical):** Symbol, ISIN, Sector, Quantity Available, Quantity Discrepant, Quantity Long Term, Quantity Pledged (Margin), Quantity Pledged (Loan), Average Price, Previous Closing Price, Unrealized P&L.

## Fill gaps
- Tradebook (buy dates, exact trades): Console > Reports > Tradebook > choose segment and dates > download XLSX or CSV.
- Mutual funds via Coin appear in Console > Portfolio > Holdings under Mutual Funds.

## Gotchas
- Total quantity = Quantity Available + pledged + discrepant. Do not use "Quantity Long Term" alone.
- The top rows include your client ID: delete them.

Source: Zerodha support, "What is a holding report and how to download it?" (support.zerodha.com) and the Tradebook article.
