# Health Codex (Single Source of Truth)

## North Star
- **1-Month Target:** 95 kg (confidence reset)
- **12-Month Range:** 88–92 kg
- **Primary Objective:** sustainable recomposition + relapse resilience
- **Core Principle:** **Recovery > Perfection**

## Working Contract (non-negotiable)
- If it is **not written in this repo**, it does **not exist**.
- This repo is the **sole source of truth**; do not rely on memory.
- **Daily logs** are the only manual inputs.
- **Weekly and monthly summaries are derived artifacts** generated from daily logs.
- Logs are **append-only**: do not edit past days/weeks/months (add clarifications in a future entry).
- Protocols define responses; execute them **without guilt**.
- Scale is **data**, not judgment. Behavior is the success metric.

## Annual Structure (locked)
- **Phase 1 (Month 1): Reset** — aggressive cut + routine
- **Phase 2 (Months 2–3): Stabilise** — hold weight, prevent rebound
- **Phase 3 (Months 4–6): Recomposition** — strength ↑, waist ↓
- **Phase 4 (Months 7–12): Sustain** — flexible structure + fast recovery

## Diet guardrails (Phase 1 default)
- Net carbs: **≤ 20 g/day**
- Calories: **~1,350–1,500 kcal/day**
- Protein: **110–130 g/day**
- Meals: **2 meals/day** (optional whey isolate)
- Beverages: no juice, no coconut water; water/electrolytes OK

## Fail & Reset Rules
- Allowed: **1–2 cheat meals/week** (meal, not day)
- Allowed: **1–2 off days** in a row
- Trigger: **3 bad days** → run 48-hour reset (protocols/fail-reset.md)
- Trigger: **7+ days off** → emergency review (protocols/fail-reset.md)

## Logging model (authoritative)

### Daily logs (manual; source data)
- Location: `logs/daily/YYYY-MM-DD.md`
- Created via: `update_log.py add-day ...`
- Daily logs must include the fixed schema below.

**Daily schema**
- date (YYYY-MM-DD)
- phase
- weight_kg (optional)
- meal_1, meal_2
- snacks, beverages
- net_carbs (grams or low/med/high)
- protein (grams or low/med/high)
- training (type + minutes or none)
- steps
- stress (L/M/H)
- sleep (good/ok/poor)
- deviation (none / cheat_meal / off_plan_day)
- notes (1–3 sentences)

### Weekly summaries (derived; no manual inputs)
- Location: `logs/weekly/YYYY-week-XX.md`
- Generated via: `update_log.py summarize-week --week N --start YYYY-MM-DD --end YYYY-MM-DD`
- Weekly summary fields are computed from daily logs:
  - days_logged and coverage
  - adherence_pct
  - deviation counts
  - avg_steps/day
  - training_sessions
  - stress distribution
  - sleep distribution
  - weight trend (if sufficient daily weights)
  - notes digest
  - coach_notes (added after review)

### Monthly summaries (derived; no manual inputs)
- Location: `logs/monthly/YYYY-MM.md`
- Generated via: `update_log.py summarize-month --month YYYY-MM`
- Monthly summary fields are computed from daily logs (same rollup concept as weekly).

## Deterministic adherence scoring
To avoid ambiguity, adherence is computed from daily deviations:
- none = 100
- cheat_meal = 70
- off_plan_day = 0

Weekly/Monthly adherence % = average of daily scores across days logged.
