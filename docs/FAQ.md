# FAQ and fixes

**Prices show "⚠️ Not found: using cost".**
The Google symbol is wrong or Google Finance does not cover it. Check the Google symbol column. India: use the NSE symbol (TATAMOTORS, not "Tata Motors"); try exchange BSE with the 6-digit BSE code. US ETFs usually need NYSEARCA. Funds, bonds, unlisted: type a Manual price.

**Prices or feeds show "Loading..." for a long time.**
Google throttles GOOGLEFINANCE and IMPORTFEED when a sheet has many calls. Wait a minute or reload. Feeds fall back to a clickable link.

**The time in the News strip is wrong.**
File > Settings > Time zone: set your city.

**My average price differs from the broker app.**
Brokers adjust for splits, bonuses and corporate actions. Use the broker's number. After a split or bonus, update quantity and average cost together.

**The same stock is in two brokers.**
Keep two rows (one per broker). The cap check adds them together by ticker.

**Excel says "Repairs to Portfolio-Tracker-Template.xlsx" or "Removed Records: Formula from /xl/worksheets/sheet2.xml".**
Expected, and harmless. McQueen is built for Google Sheets only. The Dashboard (sheet2) uses Google-only functions such as GOOGLEFINANCE, IMPORTFEED and ARRAY_CONSTRAIN. Excel does not know them, so it deletes those formulas and the Dashboard looks empty. Close Excel without saving, then upload the file to Google Drive and open it with Google Sheets (README, Step 1).

**Excel or LibreOffice shows #NAME? errors or blank totals.**
Same reason: the file only works in Google Sheets in a web browser.

**The demo file looks empty or frozen.**
The demo ships with fake holdings and a saved snapshot of every result, calculated by Google Sheets. Excel and LibreOffice show that frozen snapshot (old prices, nothing updates). Open it in Google Sheets and it comes alive with live prices within a minute. If an older copy looks empty, download it again.

**Prices look a little old, or one stock shows no price.**
Google Finance can lag by up to 20 minutes, and it does not cover every small or SME stock or any Indian mutual fund NAV. Type those prices in the manual_price column.

**How often should I update?**
After every buy or sell, or at least once a month. Prices update by themselves; only quantities and costs need a sync. Log each sync in 🧾 Sync Log.

**How does the AI get my data into the sheet?**
Two ways (README, "Start in 10 minutes"). Path A: attach the template and your reports to any AI chat; it fills the file and gives it back; you upload it to Google Drive and open it with Google Sheets. Path B: connect Google Sheets (a connector or an MCP server) to your AI; it writes straight into your live sheet, and you can keep asking it to sync, check and analyse. Both use the prompts in AI_INSTRUCTIONS.md.

**Which path should I pick?**
Path A if you are new or just want it set up once. Path B if you want an AI co-pilot you talk to every month. You can start with A and move to B any time: your Google Sheet is the same.

**Can an AI update it for me automatically?**
Yes, with Path B. Your AI edits the live sheet through a Google Sheets connector or MCP server. It must use read-only access to any broker, show you changes before writing, and never trade.

**Is Path B safe?**
A Google connector lets your AI see your Google Drive, so use an AI you trust. McQueen's AI rules forbid it from sharing your sheet, exporting it, reading other files you did not name, or placing any order.

**Can the person who made this template see my investments?**
No. Your copy is a new file in your own Google Drive, owned by you, with no link back. Nobody sees it unless you press Share.

**Why Google Sheets and not a local Excel file?**
Live prices. GOOGLEFINANCE updates prices and currency rates by itself, which only works in Google Sheets. A local file would mean typing every price by hand.

**Is my data safe?**
The sheet lives in your own Google Drive, private by default. It has no scripts or add-ins, and its live formulas only fetch public data. Read docs/PRIVACY.md before sharing any report with an AI.


### Google shows a yellow bar: "Warning: some formulas are trying to send and receive data from external parties"

Click **Allow access** once. Google shows this in every new copy of a sheet that reads public web data. McQueen uses it to **fetch** headlines (IMPORTFEED) and mutual fund NAVs from AMFI's public file (IMPORTDATA, fixed address only). Nothing from your sheet is sent: the addresses are typed in full and never include your cells. `scripts/verify_file_safety.py` checks exactly this. Until you click it, headlines show a link instead and funds use your cost price.

### Do mutual funds update live?

Yes, once a day. Put the fund's ISIN (starts with INF, printed on your CAS and on the fund house page) in the ISIN column. The NAV comes from AMFI's free daily file after the market closes. No ISIN? Type the NAV in Manual price.

### I hold HDFC Bank directly and through a flexi cap fund. Does McQueen see the overlap?

Yes, if you list the fund's top holdings in the 🔍 Look-Through tab (copy them from the fund's monthly factsheet, or ask your AI to). McQueen then adds your direct holding and your share through every fund, and both the single-stock cap and Theme Radar use the total. It is not automatic yet: you update the list when the factsheet changes.

### How does Theme Radar count themes?

It adds up the value of every holding by the Theme label you typed, plus the fund slices from 🔍 Look-Through. Holdings tagged `Core` (broad index and flexi cap funds) are shown but left out of the theme cap, because they are diversified on purpose.
