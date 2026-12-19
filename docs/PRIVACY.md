# Privacy: what to delete before you share a report

The tracker needs only: **what you own, how many, what you paid, and in which currency.** It never needs who you are.

## Delete these before giving any file to an AI

| Delete | Where it usually is |
|---|---|
| PAN, Aadhaar | Top rows of holdings, tax and CAS reports |
| Client ID / UCC / client code | Top rows (Zerodha, Upstox, Angel One, Dhan, Groww) |
| Demat account / BO ID / DP ID (16 digits) | CAS, demat statements |
| Bank account and IFSC | Ledger and fund statements |
| Name, email, phone, address, date of birth | Header block of most reports |
| US account number, SSN / ITIN, W-8BEN details | US statements |

How:
1. Open the file in Google Sheets or Excel and delete the top rows above the table, or blank out those cells.
2. For PDFs (CAS, US statements), prefer the broker's XLSX/CSV export. If you must use a PDF, cover personal fields before taking a screenshot, or copy only the holdings table.
3. Name files simply: `zerodha_holdings_2026-12.xlsx`.

## Good habits

- Use the offline script (`scripts/normalize_holdings.py`) if you prefer no AI to see the raw file. It drops personal columns by itself.
- Never share broker passwords, OTPs, PINs or API secrets with anyone, including an AI. No step in this kit needs them.
- If you share your sheet, share it as **Viewer**, and remember the 📥 Holdings tab shows your amounts.
- Turn off "chat history / training" in your AI app if you do not want reports stored.
- CAS PDFs are password protected (usually your PAN in capitals). Removing the password and sending the file anywhere exposes your PAN: avoid it.
