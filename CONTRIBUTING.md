# Contributing

The most useful help: **broker guides** and **column mappings**.

## Add or fix a broker guide
1. Copy a file in `docs/brokers/india/` or `docs/brokers/us/`.
2. Write the exact clicks (web and app), the file format, the columns you see, and the gotchas.
3. Mark confidence: ✅ only with a link to the broker's own help page, 🟡 for tested steps without an official page.
4. Add the "checked" month. Never include screenshots or files that show real personal data.
5. Add a row to `docs/brokers/README.md`.

## Add a column name the normalizer does not know
Add it (lower case, no punctuation) to `SYNONYMS` in `scripts/normalize_holdings.py`, add a fake sample file in `tests/fixtures/`, and run `bash tests/run_tests.sh`.

## Change the template
Edit `scripts/build_template.py`, run `python3 scripts/build_template.py` and `python3 scripts/build_template.py --sample`, and test the result in Google Sheets.

## Style
Plain English, short sentences, no em or en dashes. No investment tips in the docs.
