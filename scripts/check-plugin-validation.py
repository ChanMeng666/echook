#!/usr/bin/env python3
"""Accept only the known claude.ai directory warning from strict validation.

echook is distributed through its own marketplace, not the claude.ai directory.
The current validator warns that directory submissions cannot contain bin/.
All other strict-validation failures must continue to fail CI.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


KNOWN_WARNING = (
    "bin: claude.ai refuses a plugin with files in its bin/ folder, though "
    "Claude Code loads it. To publish there, move the files to another folder "
    "and run them by path."
)
ANSI = re.compile(r"\x1b\[[0-9;]*m")
WARNING_BLOCK = re.compile(r"Found (\d+) warnings?:\s*(.*?)\s*Provides:", re.S)


def only_known_warning(output: str) -> bool:
    clean = ANSI.sub("", output)
    match = WARNING_BLOCK.search(clean)
    if not match or int(match.group(1)) != 1:
        return False
    lines = [
        line.strip().lstrip("❯>⚠‼ ").strip()
        for line in match.group(2).splitlines()
        if line.strip()
    ]
    return (
        lines == [KNOWN_WARNING]
        and "Validation failed (--strict treats warnings as errors)" in clean
        and not re.search(r"Found \d+ errors?:", clean)
    )


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check-plugin-validation.py <validator-log>", file=sys.stderr)
        return 2
    output = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    if only_known_warning(output):
        print("Accepted the known claude.ai directory bin/ warning; no other warnings or errors.")
        return 0
    print("Strict plugin validation failed for a new reason; inspect the log above.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
