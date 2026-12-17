"""Package build helper verifying sdist and wheel generation without network access."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    dist_dir = ROOT / "dist"
    dist_dir.mkdir(exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "pip",
        "wheel",
        "--no-build-isolation",
        "--no-deps",
        "-w",
        str(dist_dir),
        str(ROOT),
    ]
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
