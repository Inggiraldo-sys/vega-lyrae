"""Cancel a scheduled OpenClaw cron job by ID."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.openclaw_bin import openclaw_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Cancel cron job by ID.")
    parser.add_argument("--id", required=True, help="Job UUID")
    args = parser.parse_args()

    result = subprocess.run(
        [openclaw_path(), "cron", "rm", args.id],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}", file=sys.stderr)
        return 1
    print(result.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
