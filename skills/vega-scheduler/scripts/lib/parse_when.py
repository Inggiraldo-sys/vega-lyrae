"""Parse human-friendly time expressions into OpenClaw-compatible --at values.

Accepts:
  - Relative durations: "30m", "2h", "1d", "90s"
  - Today/tomorrow times: "18:00", "6pm", "07:30", "6:30pm"
  - Full ISO with offset: "2026-04-22T18:00:00-05:00"

Returns a string ready to pass to `openclaw cron add --at`.
For durations, returns the duration string as-is (OpenClaw accepts "2m", "30m", etc).
For clock times, returns a full ISO timestamp in America/Bogota (UTC-5).
"""
from __future__ import annotations

import re
from datetime import datetime, time, timedelta, timezone

BOGOTA = timezone(timedelta(hours=-5))

DURATION_RE = re.compile(r"^(\d+)\s*(s|m|h|d)$", re.IGNORECASE)
CLOCK_24H_RE = re.compile(r"^(\d{1,2}):(\d{2})$")
CLOCK_12H_RE = re.compile(r"^(\d{1,2})(?::(\d{2}))?\s*(am|pm)$", re.IGNORECASE)
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")


def parse_when(raw: str, now: datetime | None = None) -> str:
    """Convert a user-friendly time expression to an OpenClaw --at value."""
    s = raw.strip()
    if not s:
        raise ValueError("empty --when")

    if ISO_RE.match(s):
        return s

    if DURATION_RE.match(s):
        return s.lower().replace(" ", "")

    now = now or datetime.now(BOGOTA)

    target = _parse_clock(s)
    if target is None:
        raise ValueError(
            f"no entiendo '{raw}'. Usa formatos como '30m', '2h', '18:00', '6pm', o ISO completo."
        )

    scheduled = now.replace(hour=target.hour, minute=target.minute, second=0, microsecond=0)
    if scheduled <= now:
        scheduled += timedelta(days=1)

    return scheduled.isoformat()


def _parse_clock(s: str) -> time | None:
    m = CLOCK_24H_RE.match(s)
    if m:
        h, mm = int(m.group(1)), int(m.group(2))
        if 0 <= h <= 23 and 0 <= mm <= 59:
            return time(h, mm)
        return None

    m = CLOCK_12H_RE.match(s)
    if m:
        h = int(m.group(1))
        mm = int(m.group(2) or 0)
        period = m.group(3).lower()
        if not (1 <= h <= 12 and 0 <= mm <= 59):
            return None
        if period == "am":
            h = 0 if h == 12 else h
        else:
            h = 12 if h == 12 else h + 12
        return time(h, mm)

    return None


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("usage: parse_when.py <expression>", file=sys.stderr)
        sys.exit(2)
    print(parse_when(sys.argv[1]))
