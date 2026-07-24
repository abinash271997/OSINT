#!/usr/bin/env python3
"""DEPRECATED — use scripts/01_feed_reliability.py instead.

Kept as a pointer so older notes still resolve.
"""

from __future__ import annotations

import runpy
from pathlib import Path

print(
    "prototype_osr_fat.py is deprecated; running scripts/01_feed_reliability.py …\n"
)
runpy.run_path(str(Path(__file__).resolve().parent / "scripts" / "01_feed_reliability.py"))
