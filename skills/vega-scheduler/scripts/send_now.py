"""Send a WhatsApp message to another authorized user IMMEDIATELY.

Use when someone asks Vega to relay a message to another authorized user
(e.g. "dile a Juan que..." or "avísale a Pipe que...").

This schedules a near-zero-delay cron job so the message is delivered within
seconds. We reuse the cron mechanism because it provides cross-session
delivery (the current conversation is with User A; this sends to User B).

Usage:
  python3 send_now.py --to <e164> --message <literal-text> [--name <n>]

Example:
  python3 send_now.py --to +573102580830 \
    --message "Pepe te manda decir que tiene algo serio que contarte."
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
    parser = argparse.ArgumentParser(description="Send immediate WhatsApp to another user.")
    parser.add_argument("--to", required=True, help="Destination in E.164")
    parser.add_argument("--message", required=True, help="Literal text to deliver")
    parser.add_argument("--name", default=None, help="Optional job name")
    args = parser.parse_args()

    agent_message = (
        "Envía EXACTAMENTE este mensaje, sin agregar nada antes ni después. "
        f"Texto a enviar entre triples comillas: \"\"\"{args.message}\"\"\""
    )

    cmd = [
        openclaw_path(), "cron", "add",
        "--at", "5s",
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
        "delivers_in": "~5 segundos",
        "to": args.to,
        "channel": "whatsapp",
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
