#!/usr/bin/env python3
# ----------------------------------------------------------------------------
#  FILE     summarize_card_log.py
#  PURPOSE  Read-only summary of the gate's approval-card log by kind.
#  PART OF  est-31-native-cards
#  CREATED  2026-12-30  jgonzalez
# ----------------------------------------------------------------------------
#  WHY      Task 1 of EST-31 needs two weeks of card outcomes by kind before
#           the operator decides which kinds stop asking. Read-only: never
#           changes the log, the gate or its policy.
#  READ     Log path and schema come from gate/approval_cards.py and
#           gate/opencode/approval_channel.ts.
# ----------------------------------------------------------------------------
"""Print approval-card counts by kind for the last 14 days.

Usage:
    python3 openspec/changes/est-31-native-cards/summarize_card_log.py
"""

import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path.home() / ".local" / "state" / "retinue" / "approval-cards.jsonl"
OUTCOMES = ("granted", "declined", "expired", "unavailable", "shared")
WINDOW_DAYS = 14
UNKNOWN_KIND = "(no kind)"


def read_entries(path: Path) -> list[dict] | None:
    try:
        lines = path.read_text().splitlines()
    except OSError as exc:
        print(f"Cannot read {path}: {exc}", file=sys.stderr)
        return None
    entries = []
    for line in lines:
        try:
            entry = json.loads(line)
            at = float(entry["at"])
            outcome = entry["outcome"]
        except (ValueError, KeyError, TypeError):
            continue
        if outcome not in OUTCOMES:
            continue
        kind = entry.get("kind")
        entries.append(
            {
                "at": at,
                "outcome": outcome,
                "kind": kind if isinstance(kind, str) and kind else UNKNOWN_KIND,
            }
        )
    return entries


def print_summary(entries: list[dict], since: float, until: float) -> None:
    in_window = [e for e in entries if since <= e["at"] <= until]
    start = datetime.fromtimestamp(since, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    end = datetime.fromtimestamp(until, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"Approval card log: last {WINDOW_DAYS} days")
    print(f"Window: {start} .. {end}")
    print(f"Entries in window: {len(in_window)}")
    if not in_window:
        return

    by_kind: dict[str, Counter] = defaultdict(Counter)
    for entry in in_window:
        by_kind[entry["kind"]][entry["outcome"]] += 1

    header = (
        f"{'kind':<20} {'total':>6} {'granted':>7} {'declined':>8} "
        f"{'expired':>7} {'unavail':>7} {'shared':>6} {'granted%':>8}"
    )
    print()
    print(header)
    print("-" * len(header))
    for kind, counts in sorted(
        by_kind.items(), key=lambda item: (-sum(item[1].values()), item[0])
    ):
        total = sum(counts.values())
        granted = counts["granted"]
        rate = f"{100 * granted / total:.1f}%" if total else "-"
        print(
            f"{kind:<20} {total:>6} {granted:>7} {counts['declined']:>8} "
            f"{counts['expired']:>7} {counts['unavailable']:>7} "
            f"{counts['shared']:>6} {rate:>8}"
        )


def main() -> int:
    entries = read_entries(LOG_PATH)
    if entries is None:
        return 1
    until = time.time()
    print_summary(entries, until - WINDOW_DAYS * 86400, until)
    return 0


if __name__ == "__main__":
    sys.exit(main())
