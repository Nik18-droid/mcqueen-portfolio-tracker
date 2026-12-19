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

**Excel shows #NAME? errors.**
GOOGLEFINANCE only works in Google Sheets. Upload the file to Google Drive and open it with Google Sheets.

**How often should I update?**
After every buy or sell, or at least once a month. Prices update by themselves; only quantities and costs need a sync. Log each sync in 🧾 Sync Log.

**Can an AI update it for me automatically?**
Yes, if your AI has a Google Sheets connector. Give it AI_INSTRUCTIONS.md and your latest reports. It must use read-only access to brokers and must never trade.

**Is my data safe?**
The sheet lives in your own Google Drive. Nothing in this kit sends data anywhere. Read docs/PRIVACY.md before sharing any report with an AI.
