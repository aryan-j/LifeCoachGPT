#!/usr/bin/env python3
"""
health-codex/update_log.py

A fixed, repeatable updater for your health coaching codex repo.
Goals:
- Append-only weekly and monthly logs (no accidental overwrites)
- Consistent schema every time (reduces "context rot")
- Generates Markdown files in a predictable format

No external dependencies (standard library only).

USAGE EXAMPLES
--------------
# 1) Initialize folders + starter files (safe to re-run)
python update_log.py init

# 2) Add a weekly check-in (interactive prompts)
python update_log.py add-week --week 1 --start 2026-01-12 --end 2026-01-18 --interactive

# 3) Add a weekly check-in (non-interactive)
python update_log.py add-week --week 2 --start 2026-01-19 --end 2026-01-25 \
  --weight 98.6 --adherence 85 --training 3 --steps 8200 --stress M --sleep ok \
  --notes "Weekend social meal; recovered next day."

# 4) Add a monthly check-in (interactive)
python update_log.py add-month --month 2026-02 --interactive

# 5) Print the latest weekly log path
python update_log.py latest-week

DEFAULT SAFETY
--------------
- If the target file already exists, the script refuses to overwrite it unless --force is provided.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
import textwrap
from pathlib import Path

def repo_root() -> Path:
    return Path(__file__).resolve().parent

def ensure_dirs() -> None:
    root = repo_root()
    for rel in [
        "plans",
        "meals/weekly-meal-plans",
        "meals/recipes",
        "protocols",
        "logs/weekly",
        "logs/monthly",
        "metrics",
    ]:
        (root / rel).mkdir(parents=True, exist_ok=True)

def iso_date(s: str) -> dt.date:
    try:
        return dt.date.fromisoformat(s)
    except Exception:
        raise argparse.ArgumentTypeError(f"Invalid date '{s}'. Use YYYY-MM-DD.")

def month_id(s: str) -> str:
    if not re.fullmatch(r"\\d{4}-\\d{2}", s):
        raise argparse.ArgumentTypeError("Invalid month. Use YYYY-MM (e.g., 2026-02).")
    y, m = s.split("-")
    if not (1 <= int(m) <= 12):
        raise argparse.ArgumentTypeError("Invalid month number.")
    return s

def stress_level(s: str) -> str:
    s = s.strip().upper()
    if s not in {"L","M","H"}:
        raise argparse.ArgumentTypeError("Stress must be one of L/M/H.")
    return s

def sleep_quality(s: str) -> str:
    s = s.strip().lower()
    if s not in {"good","ok","poor"}:
        raise argparse.ArgumentTypeError("Sleep must be one of good/ok/poor.")
    return s

def prompt_float(label: str) -> float:
    while True:
        raw = input(f"{label}: ").strip()
        try:
            return float(raw)
        except Exception:
            print("Please enter a number.")

def prompt_int(label: str) -> int:
    while True:
        raw = input(f"{label}: ").strip()
        try:
            return int(raw)
        except Exception:
            print("Please enter an integer.")

def prompt_choice(label: str, choices: list[str]) -> str:
    choices_str = "/".join(choices)
    lower = {c.lower(): c for c in choices}
    while True:
        raw = input(f"{label} ({choices_str}): ").strip().lower()
        if raw in lower:
            return lower[raw]
        print(f"Please enter one of: {choices_str}")

def safe_write(path: Path, content: str, force: bool=False) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"Refusing to overwrite existing file: {path.name} (use --force to override).")
    path.write_text(content, encoding="utf-8")

def week_filename(year: int, week: int) -> str:
    return f"{year}-week-{week:02d}.md"

def month_filename(month: str) -> str:
    return f"{month}.md"

def render_week(*, year: int, week: int, start: dt.date, end: dt.date,
                weight: float, adherence: int, training: int, steps: int,
                stress: str, sleep: str, notes: str) -> str:
    return textwrap.dedent(f"""\
    # Weekly Check-in — {year} Week {week:02d}
    Date range: {start.isoformat()} → {end.isoformat()}

    ## Metrics
    - Weight (kg): {weight}
    - Adherence (%): {adherence}
    - Training sessions: {training}
    - Avg steps/day: {steps}
    - Stress (L/M/H): {stress}
    - Sleep (good/ok/poor): {sleep}

    ## Notes (user)
    {notes.strip() if notes.strip() else "-"}

    ## Coach Notes (to be filled after review)
    -
    """)

def render_month(*, month: str, waist_cm: float|None, energy: int|None, sleep_1_5: int|None,
                 strength_trend: str, fragile_points: str, notes: str) -> str:
    return textwrap.dedent(f"""\
    # Monthly Check-in — {month}

    ## Body / Health
    - Waist (cm): {waist_cm if waist_cm is not None else "-"}
    - Energy (1–5): {energy if energy is not None else "-"}
    - Sleep (1–5): {sleep_1_5 if sleep_1_5 is not None else "-"}
    - Strength trend: {strength_trend.strip() if strength_trend.strip() else "-"}

    ## What’s becoming fragile?
    {fragile_points.strip() if fragile_points.strip() else "-"}

    ## Notes (user)
    {notes.strip() if notes.strip() else "-"}

    ## Coach Notes (to be filled after review)
    -
    """)

def cmd_init(_: argparse.Namespace) -> None:
    ensure_dirs()
    root = repo_root()
    codex = root / "CODEX.md"
    if not codex.exists():
        codex.write_text("# Health Codex\\n\\n(Initialize your constitution here.)\\n", encoding="utf-8")
    changelog = root / "CHANGELOG.md"
    if not changelog.exists():
        changelog.write_text("# Changelog\\n\\n- (start)\\n", encoding="utf-8")
    print("Initialized folder structure.")

def cmd_add_week(args: argparse.Namespace) -> None:
    ensure_dirs()
    start = args.start
    end = args.end
    if end < start:
        raise ValueError("end date must be on/after start date.")
    year = start.year
    week = args.week

    if args.interactive:
        weight = prompt_float("Weight (kg)")
        adherence = prompt_int("Adherence (%)")
        training = prompt_int("Training sessions")
        steps = prompt_int("Avg steps/day")
        stress = prompt_choice("Stress", ["L","M","H"])
        sleep = prompt_choice("Sleep", ["good","ok","poor"])
        notes = input("Notes (1–3 sentences): ").strip()
    else:
        missing = [k for k,v in {
            "weight": args.weight,
            "adherence": args.adherence,
            "training": args.training,
            "steps": args.steps,
            "stress": args.stress,
            "sleep": args.sleep,
        }.items() if v is None]
        if missing:
            raise ValueError(f"Missing required fields (non-interactive): {', '.join(missing)}")
        weight = float(args.weight)
        adherence = int(args.adherence)
        training = int(args.training)
        steps = int(args.steps)
        stress = args.stress
        sleep = args.sleep
        notes = args.notes or ""

    if not (0 <= adherence <= 100):
        raise ValueError("adherence must be 0..100")
    if training < 0 or steps < 0:
        raise ValueError("training and steps must be non-negative")

    content = render_week(
        year=year, week=week, start=start, end=end,
        weight=weight, adherence=adherence, training=training, steps=steps,
        stress=stress, sleep=sleep, notes=notes
    )
    out = repo_root() / "logs" / "weekly" / week_filename(year, week)
    safe_write(out, content, force=args.force)
    print(f"Wrote: {out}")

def cmd_add_month(args: argparse.Namespace) -> None:
    ensure_dirs()
    month = args.month

    if args.interactive:
        waist_raw = input("Waist (cm) [blank if unknown]: ").strip()
        waist_cm = float(waist_raw) if waist_raw else None
        energy_raw = input("Energy (1–5) [blank if unknown]: ").strip()
        energy = int(energy_raw) if energy_raw else None
        sleep_raw = input("Sleep (1–5) [blank if unknown]: ").strip()
        sleep_1_5 = int(sleep_raw) if sleep_raw else None
        strength_trend = input("Strength trend (up/flat/down + details): ").strip()
        fragile_points = input("What’s becoming fragile?: ").strip()
        notes = input("Notes: ").strip()
    else:
        waist_cm = args.waist
        energy = args.energy
        sleep_1_5 = args.sleep_1_5
        strength_trend = args.strength_trend or ""
        fragile_points = args.fragile_points or ""
        notes = args.notes or ""

    if energy is not None and not (1 <= int(energy) <= 5):
        raise ValueError("energy must be 1..5")
    if sleep_1_5 is not None and not (1 <= int(sleep_1_5) <= 5):
        raise ValueError("sleep_1_5 must be 1..5")

    content = render_month(
        month=month,
        waist_cm=waist_cm,
        energy=energy,
        sleep_1_5=sleep_1_5,
        strength_trend=strength_trend,
        fragile_points=fragile_points,
        notes=notes
    )
    out = repo_root() / "logs" / "monthly" / month_filename(month)
    safe_write(out, content, force=args.force)
    print(f"Wrote: {out}")

def cmd_latest_week(_: argparse.Namespace) -> None:
    root = repo_root() / "logs" / "weekly"
    files = sorted(root.glob("*.md"))
    if not files:
        print("No weekly logs found.")
        return
    print(files[-1])

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="update_log.py")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("init", help="Initialize folders and minimal files.")
    sp.set_defaults(func=cmd_init)

    sp = sub.add_parser("add-week", help="Create a new weekly check-in Markdown file.")
    sp.add_argument("--week", type=int, required=True, help="Week number (1..53).")
    sp.add_argument("--start", type=iso_date, required=True, help="Start date YYYY-MM-DD.")
    sp.add_argument("--end", type=iso_date, required=True, help="End date YYYY-MM-DD.")
    sp.add_argument("--interactive", action="store_true", help="Prompt for fields interactively.")
    sp.add_argument("--force", action="store_true", help="Allow overwrite if file already exists.")
    sp.add_argument("--weight", type=float)
    sp.add_argument("--adherence", type=int)
    sp.add_argument("--training", type=int)
    sp.add_argument("--steps", type=int)
    sp.add_argument("--stress", type=stress_level)
    sp.add_argument("--sleep", type=sleep_quality)
    sp.add_argument("--notes", type=str, default="")
    sp.set_defaults(func=cmd_add_week)

    sp = sub.add_parser("add-month", help="Create a new monthly check-in Markdown file.")
    sp.add_argument("--month", type=month_id, required=True, help="Month ID YYYY-MM (e.g., 2026-02).")
    sp.add_argument("--interactive", action="store_true", help="Prompt for fields interactively.")
    sp.add_argument("--force", action="store_true", help="Allow overwrite if file already exists.")
    sp.add_argument("--waist", type=float, default=None)
    sp.add_argument("--energy", type=int, default=None)
    sp.add_argument("--sleep_1_5", type=int, default=None)
    sp.add_argument("--strength_trend", type=str, default="")
    sp.add_argument("--fragile_points", type=str, default="")
    sp.add_argument("--notes", type=str, default="")
    sp.set_defaults(func=cmd_add_month)

    sp = sub.add_parser("latest-week", help="Print path to latest weekly log.")
    sp.set_defaults(func=cmd_latest_week)

    return p

def main(argv: list[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
        return 0
    except FileExistsError as e:
        print(str(e), file=sys.stderr)
        return 2
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
