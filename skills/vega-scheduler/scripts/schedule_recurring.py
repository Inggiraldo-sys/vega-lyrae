"""Schedule a recurring agent task via OpenClaw cron.

Usage:
  # Cron expression (5-field)
  python3 schedule_recurring.py --cron "0 7 * * *" --to <e164> --task "<instruction>"
  # Or interval
  python3 schedule_recurring.py --every 2h --to <e164> --task "<instruction>"

Example:
  python3 schedule_recurring.py --cron "0 7 * * *" --to +573102580830 \
    --task "Prepara resumen matutino: eventos del calendario, correos importantes, un tip del día"
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.openclaw_bin import openclaw_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Schedule recurring agent task.")
    schedule_group = parser.add_mutually_exclusive_group(required=True)
    schedule_group.add_argument("--cron", help="5-field cron expression, e.g. '0 7 * * *'")
    schedule_group.add_argument("--every", help="Interval duration, e.g. '30m', '2h'")
    parser.add_argument("--to", required=True, help="Destination in E.164")
    parser.add_argument("--task", required=True, help="Instruction for Vega to execute each run")
    parser.add_argument("--name", default=None, help="Optional job name")
    parser.add_argument("--tz", default="America/Bogota", help="IANA timezone (default America/Bogota)")
    args = parser.parse_args()

    cmd = [
        openclaw_path(), "cron", "add",
        "--message", args.task,
        "--announce",
        "--to", args.to,
        "--channel", "whatsapp",
        "--json",
    ]
    if args.cron:
        cmd.extend(["--cron", args.cron, "--tz", args.tz])
    else:
        cmd.extend(["--every", args.every])
    if args.name:
        cmd.extend(["--name", args.name])

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: openclaw cron add failed\nstderr: {result.stderr}", file=sys.stderr)
        return 1

    try:
        job = json.loads(result.stdout)
    except json.JSONDecodeError:
        print(result.stdout)
        return 0

    print(json.dumps({
        "ok": True,
        "id": job.get("id"),
        "name": job.get("name"),
        "schedule": job.get("schedule"),
        "to": args.to,
        "channel": "whatsapp",
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
