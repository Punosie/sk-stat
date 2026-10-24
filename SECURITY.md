# Security policy

## Supported versions
Only the version currently deployed at https://sk-stat.vercel.app (the `main` branch) receives security fixes.

## Reporting a vulnerability
Please **do not open a public issue** for security problems. Email **shubhankar.kaushik2003@gmail.com** with:

- a description of the problem and its impact,
- the steps or a proof of concept to reproduce it,
- the affected URL, endpoint or file, and your browser / environment if relevant.

You will get an acknowledgement within 7 days. Confirmed issues are fixed as soon as practical, and you will be
told when the fix is live. Please give us reasonable time to fix a problem before disclosing it.

## Scope
In scope: the web application and its API (`/api/*`), file upload and parsing, the feedback form and the Excel export.
Out of scope: denial of service by volume, reports from automated scanners without a demonstrated impact, and issues
in third-party services (Vercel, Resend, GitHub) — report those to the provider.

## How the app protects data
- No accounts, cookies or analytics; analysis data is processed in memory and not stored.
- Uploads are limited to 5 MB and to CSV, TSV, TXT and XLSX; old `.xls` files are rejected.
- The feedback form has a honeypot field and a per-address rate limit.
- Secrets (the email API key) are kept only in environment variables — `.env` locally (git-ignored) and encrypted
  "Sensitive" variables on Vercel — never in the repository.
