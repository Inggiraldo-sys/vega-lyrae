"""Resolve the absolute path to the openclaw executable.

On Windows, npm global bins are exposed as .cmd shims; subprocess with a list
does not find them unless the full filename is given. Never use shell=True —
scheduled messages contain user-controlled text (command injection vector).
"""
from __future__ import annotations

import shutil
import sys


def openclaw_path() -> str:
    for name in ("openclaw.cmd", "openclaw.exe", "openclaw"):
        found = shutil.which(name)
        if found:
            return found
    print(
        "ERROR: no se encontró 'openclaw' en PATH. "
        "Asegúrate de tener OpenClaw instalado globalmente (`npm i -g openclaw`).",
        file=sys.stderr,
    )
    sys.exit(127)
