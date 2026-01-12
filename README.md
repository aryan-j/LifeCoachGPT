# health-codex

A repo-style "codex" for a 12-month body transformation with relapse-proofing.

## Operating model
- **CODEX.md** is the constitution (invariants + schemas).
- **logs/daily/** are the only manual inputs (source data).
- **logs/weekly/** and **logs/monthly/** are derived summaries (generated from daily logs).
- **protocols/** are if–then response actions (no improvisation during stress).
- **meals/** contains weekly meal plans + recipes.
- Governance prompt for GPT: `governance/HEALTH_CODEX_GPT_OPERATING_PROMPT_v1.2.md`

## Updating logs (v2 script)
Initialize:
```bash
python update_log.py init
```

Daily log:
```bash
python update_log.py add-day --date YYYY-MM-DD --interactive
```

Weekly summary (derived):
```bash
python update_log.py summarize-week --week N --start YYYY-MM-DD --end YYYY-MM-DD
```

Monthly summary (derived):
```bash
python update_log.py summarize-month --month YYYY-MM
```
