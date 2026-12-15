## What and why
<!-- What does this change, and why is it needed? -->

## Checks
- [ ] `python -m pytest -m "not e2e"` passes (from `app/`)
- [ ] New or changed statistics are tested against an independent reference
- [ ] `graphify update .` run and `graphify-out/graph.json` + `GRAPH_REPORT.md` committed
- [ ] No secrets, `.env` files or personal data are included
