"""Schedule a one-shot WhatsApp message via OpenClaw cron.

Usage:
  python3 schedule_once.py --when <expr> --to <e164> --message <text> [--name <n>]

Example:
  python3 schedule_once.py --when 6pm --to +573102580830 \
    --message "🌇 Hola Juan, saludo programado"
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.parse_when import parse_when
from lib.openclaw_bin import openclaw_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Schedule one-shot WhatsApp message.")
    parser.add_argument("--when", required=True, help="30m | 2h | 18:00 | 6pm | ISO")
    parser.add_argument("--to", required=True, help="Destination in E.164, e.g. +573102580830")
    parser.add_argument("--message", required=True, help="Literal text to deliver")
    parser.add_argument("--name", default=None, help="Optional job name")
    args = parser.parse_args()

    try:
        at_value = parse_when(args.when)
    except ValueError as e:
        print(f"ERROR parsing --when: {e}", file=sys.stderr)
        return 2

    agent_message = (
        "Envía EXACTAMENTE este mensaje, sin agregar nada antes ni después. "
        f"Texto a enviar entre triples comillas: \"\"\"{args.message}\"\"\""
    )

    cmd = [
        openclaw_path(), "cron", "add",
        "--at", at_value,
        "--message", agent_message,
        "--announce",
        "--to", args.to,
        "--channel", "whatsapp",
        "--delete-after-run",
        "--json",
    ]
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
        "scheduled_at_utc": job.get("schedule", {}).get("at"),
        "to": args.to,
        "channel": "whatsapp",
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
