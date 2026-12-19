# 🛡️ Security Policy

McQueen handles nothing but public market data and the numbers you type into **your own** Google Sheet. It has no servers, no accounts, no logins and no scripts. Still, we take any risk to users seriously.

## What counts as a security issue

- A file in this repo (the template, the demo, a fixture) that contains a macro, script, external link, hidden data connection or anything beyond `GOOGLEFINANCE` and `IMPORTFEED`.
- A formula that could send a user's holdings anywhere.
- Docs or AI instructions that could lead an AI or a user to share private data, trade, or reveal a password, OTP, PAN or account number.
- Personal data of any real person committed to the repo.

## How to report

Please **do not open a public issue**. Use GitHub's private channel instead:
**Security tab > Report a vulnerability** on this repository.

Include what you found, the file and line, and how it could hurt a user. You will get a reply as soon as possible, and credit in the fix if you want it.

## Check any file yourself

Before opening a McQueen file from anywhere (including a fork), run:

```bash
python3 scripts/verify_file_safety.py path/to/file.xlsx
```

It must print `✅ SAFE`. If it does not, do not open the file in Google Sheets.

## Supported version

Only the latest version on the `main` branch is supported.
