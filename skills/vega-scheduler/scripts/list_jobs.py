"""List all scheduled OpenClaw cron jobs."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.openclaw_bin import openclaw_path


def main() -> int:
    result = subprocess.run(
        [openclaw_path(), "cron", "list"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}", file=sys.stderr)
        return 1
    print(result.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
