#!/usr/bin/env python3
"""Summarize public Stage door JSON from stdin. No network, credentials or mail."""
import datetime as dt
import json
import math
import sys

INDIA = dt.timezone(dt.timedelta(hours=5, minutes=30))


def summarize(data):
    if data["mode"] != "stage" or not isinstance(data["nights"], list) or not 1 <= len(data["nights"]) <= 14:
        raise ValueError
    rows, dates = {}, set()
    totals = dict(deepgram=0, gmail=0, model=0)
    outcomes = dict(finished=0, failed=0, running=0)
    unreported = 0
    for row in data["nights"]:
        number, start = row["id"], row["started_at"]
        instant = dt.datetime.strptime(start, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        if type(number) is not int or number < 1 or number in rows:
            raise ValueError
        ok, running, seconds = row["ok"], row["running"], row["seconds"]
        if type(ok) is not int or ok not in (0, 1) or type(running) is not bool or (running and ok):
            raise ValueError
        if seconds is not None or ok:
            if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0:
                raise ValueError
        outcomes["running" if running else "finished" if ok else "failed"] += 1
        local = instant.astimezone(INDIA)
        if ok and (local.hour, local.minute) == (4, 30):
            dates.add(local.date())
        calls = row["calls"]
        if not ok and calls == {}:  # A row exists before the rehearsal writes its counters.
            unreported += 1
        elif not isinstance(calls, dict) or calls.keys() != totals.keys():
            raise ValueError
        for name, count in calls.items():
            if type(count) is not int or count < 0:
                raise ValueError
            totals[name] += count
        # Never copy people, errors, unknown fields or unvalidated strings into the snapshot.
        rows[number] = dict(id=number, started_at=instant.strftime("%Y-%m-%dT%H:%M:%SZ"),
                            seconds=seconds, ok=ok, running=running, calls=calls)

    previous = None
    longest = streak = 0
    for day in sorted(dates):
        streak = streak + 1 if previous and (day - previous).days == 1 else 1
        longest = max(longest, streak)
        previous = day
    return dict(mode="stage", outcomes=outcomes, calls=totals, runs_without_counters=unreported,
                successful_starts_at_0430_ist=[d.isoformat() for d in sorted(dates)],
                longest_consecutive_days=longest, nights=[rows[k] for k in sorted(rows, reverse=True)])


if __name__ == "__main__":
    try:
        report = summarize(json.load(sys.stdin))
    except (KeyError, TypeError, ValueError, OverflowError, RecursionError):
        sys.exit("Expected a public Carol stage log with 1 to 14 distinct runs and valid counters.")
    print(json.dumps(report, indent=2, sort_keys=True))
