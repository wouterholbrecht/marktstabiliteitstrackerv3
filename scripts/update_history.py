"""Haalt de recentste weken op en voegt ze toe aan data/history.csv (zonder bestaande rijen te wissen).

Gebruik lokaal:   python scripts/update_history.py [--weeks 4] [--backfill]
Gebruik in CI:    zie .github/workflows/weekly_update.yml
"""
from __future__ import annotations

import argparse
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracker.config import history_path, load_config  # noqa: E402
from tracker.datasources import build_weekly_frame  # noqa: E402
from tracker.history import load_history, merge_rows, save_history  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--weeks", type=int, default=4, help="aantal recente weken dat herberekend wordt")
    ap.add_argument("--backfill", action="store_true", help="volledige historiek (history_years) opnieuw opbouwen")
    args = ap.parse_args()

    cfg = load_config()
    path = history_path(cfg)
    if args.backfill:
        start = dt.date.today() - dt.timedelta(days=int(365 * float(cfg.get("history_years", 1))) + 7)
    else:
        start = dt.date.today() - dt.timedelta(days=7 * args.weeks)
    new_rows = build_weekly_frame(cfg, start=start)
    merged = merge_rows(load_history(path), new_rows)
    save_history(merged, path)
    print(f"{len(new_rows)} week(en) verwerkt, totaal {len(merged)} weken -> {path}")


if __name__ == "__main__":
    main()
