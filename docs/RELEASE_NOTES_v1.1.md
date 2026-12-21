# McQueen v1.1: see it in 2 minutes

Thanks to community feedback from Reddit, v1.1 makes McQueen easier to try and more honest about what it counts.

## New
- **Live demo in Google Sheets:** open it in one click, view only, no download (link at the top of the README).
- **Make a copy in one click:** the template now has a Google Sheets copy link.
- **Try it in 2 minutes:** a new first step with sample rows, before any broker reports or AI.
- **Live mutual fund NAVs:** add the fund's ISIN and the NAV comes from AMFI's free daily file.
- **🔍 Fund X-Ray (Look-Through tab):** list a fund's top holdings and McQueen adds direct and fund exposure together for the stock cap and Theme Radar.
- **Sample Decision Journal:** the demo now has 3 calls, with reviews due shown in orange.

## Changed
- The Dashboard theme block is now called **🧭 Theme Radar**, with a note on exactly how themes are counted.
- The theme cap now uses % of holdings value (it used % of money invested).
- The US headline feed now uses Google News (the CNBC feed stopped loading), and repeated headlines are removed.
- `verify_file_safety.py` allows IMPORTDATA only for the fixed AMFI address and still fails any other import.

## Honest notes
- Google asks you to click **Allow access** once per new copy before headlines and fund NAVs load.
- Fund look-through is manual: you list the holdings from the factsheet.
