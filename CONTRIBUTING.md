# Contributing

SK Stat is a personal project under an all-rights-reserved [license](LICENSE). Bug reports and suggestions are very
welcome; code contributions are accepted by invitation.

## Reporting bugs and requesting features
- Use the **Feedback** button in the app, or open an issue with the *Bug report* or *Feature request* template.
- For a wrong result, include the analysis, the options chosen and a small copy of the data (no confidential data).
- Security problems: follow [SECURITY.md](SECURITY.md) instead of opening an issue.

## Working on the code
1. Python 3.10+. From `app/`: `python -m venv .venv`, then `.venv/Scripts/pip install -r requirements-dev.txt`
   (`.venv/bin/pip` on macOS / Linux).
2. Run locally: `python server.py`, then open http://127.0.0.1:8000.
3. For feedback email, copy `.env.example` to `.env` and fill it in (never commit `.env`).
4. Tests: `python -m pytest -m "not e2e"` (engine and API, cross-checked against statsmodels / SciPy / R outputs).
   Browser tests: `python -m playwright install chromium`, then `python -m pytest tests/e2e`.

## Pull requests
- One topic per pull request, with a short description of what changed and why.
- New or changed statistics need a test that checks the numbers against an independent reference.
- Keep the user-facing wording plain; follow the style of the surrounding code.
- By opening a pull request you agree to the contribution terms in section 4 of the [license](LICENSE).
